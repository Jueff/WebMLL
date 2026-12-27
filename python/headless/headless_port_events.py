# Datei-Version: 1.00 (2026-12-27) - headless_port_events.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_port_events.py
# Path:           headless/headless_port_events.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu (Issue 334): Meldungen des Betriebssystems beim An- und Abstecken serieller Geräte (Windows, Linux, macOS), ohne Abfragen in Zeitabständen
# ----------------------------------------------------------------------------------------------
"""Das Betriebssystem meldet, wenn ein serielles Gerät an- oder abgesteckt wird.

  start(callback)   callback() läuft nach jeder Meldung in einem eigenen Thread; mehrere Meldungen kurz hintereinander können zu einem Aufruf zusammenfallen

  Windows   CM_Register_Notification (cfgmgr32) für die Schnittstelle GUID_DEVINTERFACE_COMPORT
  Linux     Netlink-Socket mit den uevents des Kernels (SUBSYSTEM=tty), ohne besondere Rechte
  macOS     IOKit: IOServiceAddMatchingNotification für IOSerialBSDClient in einer eigenen CFRunLoop

Alles mit der Standardbibliothek (ctypes, socket). Lässt sich die Meldung nicht einrichten, steht eine Warnung im Protokoll und start liefert False."""
import atexit
import ctypes
import logging
import socket
import sys
import threading

logger = logging.getLogger(__name__)

_changed = threading.Event()
_lock = threading.Lock()
_state = {"started": False, "callback": None}
_keep = []  # Rückruffunktionen und Handles, die das Betriebssystem benutzt: nie freigeben


def notify():
    """Eine Meldung ist da (ruft jeder Zweig auf, auch die Tests)"""
    _changed.set()


def _dispatch():
    while True:
        _changed.wait()                                       # schläft bis zur nächsten Meldung
        _changed.clear()
        try:
            _state["callback"]()
        except Exception:                                     # noqa: BLE001
            logger.debug("Meldung 'serielles Gerät geändert' nicht verarbeitet", exc_info=True)


def start(callback) -> bool:
    """Einmal je Programmlauf einrichten; weitere Aufrufe ändern nichts. True, wenn die Meldungen kommen."""
    with _lock:
        if _state["started"]:
            return True
        _state["callback"] = callback
        try:
            if sys.platform == "win32":
                _start_windows()
            elif sys.platform == "darwin":
                _start_macos()
            else:
                _start_linux()
        except Exception:                                     # noqa: BLE001
            logger.warning("Das An- und Abstecken serieller Geräte wird nicht gemeldet", exc_info=True)
            return False
        threading.Thread(target=_dispatch, name="port-events", daemon=True).start()
        _state["started"] = True
        return True


# ------------------------------------------------------------------ Windows
def _start_windows():
    from ctypes import wintypes

    class GUID(ctypes.Structure):
        _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

    class Target(ctypes.Union):                               # die größte Variante (InstanceId) bestimmt die Größe
        _fields_ = [("ClassGuid", GUID), ("hTarget", wintypes.HANDLE), ("InstanceId", ctypes.c_wchar * 200)]

    class CM_NOTIFY_FILTER(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("Flags", wintypes.DWORD), ("FilterType", ctypes.c_int), ("Reserved", wintypes.DWORD), ("u", Target)]

    callback_type = ctypes.WINFUNCTYPE(wintypes.DWORD, wintypes.HANDLE, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)

    def on_event(handle, context, action, data, size):
        if action in (0, 1):                                  # Schnittstelle angekommen oder entfernt
            notify()                                          # nur merken: im Rückruf nichts abfragen
        return 0

    flt = CM_NOTIFY_FILTER()
    flt.cbSize = ctypes.sizeof(flt)
    flt.FilterType = 0                                        # CM_NOTIFY_FILTER_TYPE_DEVICEINTERFACE
    flt.u.ClassGuid = GUID(0x86E0D1E0, 0x8089, 0x11D0, (ctypes.c_ubyte * 8)(0x9C, 0xE4, 0x08, 0x00, 0x3E, 0x30, 0x1F, 0x73))  # GUID_DEVINTERFACE_COMPORT
    cfg = ctypes.WinDLL("cfgmgr32")
    cfg.CM_Register_Notification.argtypes = [ctypes.POINTER(CM_NOTIFY_FILTER), ctypes.c_void_p, callback_type, ctypes.POINTER(ctypes.c_void_p)]
    cfg.CM_Register_Notification.restype = wintypes.DWORD
    cfg.CM_Unregister_Notification.argtypes = [ctypes.c_void_p]
    func = callback_type(on_event)
    handle = ctypes.c_void_p()
    result = cfg.CM_Register_Notification(ctypes.byref(flt), None, func, ctypes.byref(handle))
    if result != 0:
        raise OSError("CM_Register_Notification: CONFIGRET %d" % result)
    _keep.extend((func, handle))
    atexit.register(cfg.CM_Unregister_Notification, handle)   # keine Rückrufe in ein endendes Python


# ------------------------------------------------------------------ Linux
def is_tty_uevent(data: bytes) -> bool:
    """uevent des Kernels: 'remove@/devices/...' und Felder KEY=VALUE, durch Nullbytes getrennt"""
    fields = data.split(b"\0")
    return b"SUBSYSTEM=tty" in fields and (b"ACTION=add" in fields or b"ACTION=remove" in fields)


def _start_linux():
    sock = socket.socket(socket.AF_NETLINK, socket.SOCK_DGRAM, 15)  # 15: NETLINK_KOBJECT_UEVENT
    sock.bind((0, 1))                                               # Gruppe 1: Meldungen des Kernels

    def listen():
        while True:
            try:
                data = sock.recv(16384)                             # blockiert bis zur nächsten Meldung
            except OSError as ex:
                if getattr(ex, "errno", None) == 105:               # ENOBUFS: Meldungen verloren, also nachsehen
                    notify()
                    continue
                logger.warning("Meldungen über serielle Geräte beendet: %s", ex)
                return
            if is_tty_uevent(data):
                notify()

    threading.Thread(target=listen, name="port-events-linux", daemon=True).start()


# ------------------------------------------------------------------ macOS
def _start_macos():
    iokit = ctypes.CDLL("/System/Library/Frameworks/IOKit.framework/IOKit")
    cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    callback_type = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_uint32)
    iokit.IOServiceMatching.argtypes, iokit.IOServiceMatching.restype = [ctypes.c_char_p], ctypes.c_void_p
    iokit.IONotificationPortCreate.argtypes, iokit.IONotificationPortCreate.restype = [ctypes.c_uint32], ctypes.c_void_p
    iokit.IONotificationPortGetRunLoopSource.argtypes, iokit.IONotificationPortGetRunLoopSource.restype = [ctypes.c_void_p], ctypes.c_void_p
    iokit.IOServiceAddMatchingNotification.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, callback_type, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    iokit.IOServiceAddMatchingNotification.restype = ctypes.c_int
    iokit.IOIteratorNext.argtypes, iokit.IOIteratorNext.restype = [ctypes.c_uint32], ctypes.c_uint32
    iokit.IOObjectRelease.argtypes = [ctypes.c_uint32]
    cf.CFRunLoopGetCurrent.restype = ctypes.c_void_p
    cf.CFRunLoopAddSource.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    default_mode = ctypes.c_void_p.in_dll(cf, "kCFRunLoopDefaultMode")

    def drain(iterator):                                      # erst ein leerer Iterator meldet wieder
        found = False
        while True:
            item = iokit.IOIteratorNext(iterator)
            if not item:
                return found
            iokit.IOObjectRelease(item)
            found = True

    def on_event(refcon, iterator):
        if drain(iterator):
            notify()

    func = callback_type(on_event)
    ready = threading.Event()
    errors = []

    def listen():
        try:
            port = iokit.IONotificationPortCreate(0)          # 0: kIOMainPortDefault
            cf.CFRunLoopAddSource(cf.CFRunLoopGetCurrent(), iokit.IONotificationPortGetRunLoopSource(port), default_mode)
            for kind in (b"IOServiceFirstMatch", b"IOServiceTerminate"):
                iterator = ctypes.c_uint32()
                matching = iokit.IOServiceMatching(b"IOSerialBSDClient")   # jeder Aufruf verbraucht sein Verzeichnis
                result = iokit.IOServiceAddMatchingNotification(port, kind, matching, func, None, ctypes.byref(iterator))
                if result != 0:
                    raise OSError("IOServiceAddMatchingNotification: %d" % result)
                drain(iterator.value)                         # schon vorhandene Geräte: keine Meldung
            _keep.extend((func, port))
        except Exception as ex:                               # noqa: BLE001
            errors.append(ex)
            return
        finally:
            ready.set()
        cf.CFRunLoopRun()                                     # schläft bis zur nächsten Meldung

    threading.Thread(target=listen, name="port-events-macos", daemon=True).start()
    ready.wait(5)
    if errors:
        raise errors[0]
