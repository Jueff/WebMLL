# Datei-Version: 1.00 (2026-12-30) - headless_certs.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_certs.py
# Path:           headless/headless_certs.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Issue 498: Download von PlatformIO hinter einem Proxy, der den HTTPS-Verkehr prüft
# ----------------------------------------------------------------------------------------------
"""PlatformIO lädt Plattformen und Werkzeuge mit der Python-Bibliothek requests. Sie kennt nur die Zertifikate aus certifi, nicht die von Windows.
Prüft ein Virenscanner oder ein Firmennetz den HTTPS-Verkehr mit einem eigenen Zertifikat, scheitert der Download mit HTTPClientError.

    download_failed(ausgabe)          True, wenn PlatformIO etwas nicht herunterladen konnte
    use_windows_store(ausgabe)        nach einem solchen Fehler unter Windows: ab jetzt auch die Zertifikate von Windows benutzen. True: noch einmal versuchen

Die Prüfung der Zertifikate bleibt immer an. Hat der Anwender selbst eine Datei eingestellt, ändert sich nichts."""
import logging
import os
import re
import ssl

from headless import headless_pio, headless_process, headless_tempdir

logger = logging.getLogger(__name__)
DOWNLOAD_RE = re.compile(r"\bHTTPClientError\b|CERTIFICATE_VERIFY_FAILED|You are not connected to the Internet", re.I)
USER_KEYS = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE")
KEY = USER_KEYS[0]
SERVER_AUTH = "1.3.6.1.5.5.7.3.1"


def download_failed(output):
    return bool(DOWNLOAD_RE.search(str(output or "")))


def _certifi_file():
    """Zertifikate, die PlatformIO bisher benutzt, oder None"""
    python = headless_pio.python_of(headless_pio.find() or "pio")
    if python is not None:
        for path in (python.parent.parent / "Lib" / "site-packages" / "certifi" / "cacert.pem", python.parent / "Lib" / "site-packages" / "certifi" / "cacert.pem"):
            if path.is_file():
                return str(path)
    try:
        import certifi
        return certifi.where()
    except ImportError:
        return None


def _windows_roots():
    """Stammzertifikate von Windows, die für Server gelten, als PEM"""
    return [ssl.DER_cert_to_PEM_cert(data) for data, kind, trust in ssl.enum_certificates("ROOT")
            if kind == "x509_asn" and (trust is True or SERVER_AUTH in trust)]


def _write_bundle():
    parts = []
    known = _certifi_file()
    if known:
        with open(known, encoding="utf-8") as fp:
            parts.append(fp.read().rstrip("\n") + "\n")
    parts.extend(_windows_roots())
    path = os.path.join(headless_tempdir.new_folder("mll_certs_"), "cacert.pem")
    with open(path, "w", encoding="utf-8", newline="\n") as fp:
        fp.write("".join(parts))
    return path


def use_windows_store(output):
    if os.name != "nt" or not download_failed(output) or KEY in headless_process.EXTRA_ENV or any(os.environ.get(key) for key in USER_KEYS):
        return False
    try:
        headless_process.EXTRA_ENV[KEY] = _write_bundle()
    except Exception:                                      # noqa: BLE001  (dann bleibt es bei der Fehlermeldung)
        logger.warning("Zertifikate von Windows nicht lesbar", exc_info=True)
        return False
    logger.info("PlatformIO: Download gescheitert, zweiter Versuch mit den Zertifikaten von Windows")
    return True
