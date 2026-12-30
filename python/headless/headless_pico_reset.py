# Datei-Version: 1.01 (2026-12-29) - headless_pico_reset.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_pico_reset.py
# Path:           headless/headless_pico_reset.py
# Version:        1.01
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-29  Reset über headless_pico.flash_uf2 (picotool, sonst Kopieren auf das Laufwerk RPI-RP2). Zeilen mit '# v1.01'
#   1.00  2026-12-26  Neu: Neustart des Pico (RP2040) ohne passende Firmware und ohne Treiber über eine reset.uf2, die nur im RAM läuft
# ----------------------------------------------------------------------------------------------
"""Neustart eines Pico (RP2040), dessen Firmware den Befehl ~MLLRESET nicht kennt.

Der Pico wird mit 1200 Baud in den Bootmodus versetzt (Laufwerk RPI-RP2). Dort wird die reset.uf2 geschrieben (headless_pico.flash_uf2: picotool, sonst Kopieren auf das Laufwerk). Ihre Zieladresse liegt im RAM: das Boot-ROM löscht und beschreibt dann den
Flash nicht, sondern startet das Programm im RAM. Es löst nur den Watchdog aus, danach startet die Firmware im Flash wie nach dem Einstecken.

Die reset.uf2 entsteht hier aus RESET_CODE, es gibt keine eigene Datei im Projekt. Zum Ansehen oder für den Test von Hand: python headless_pico_reset.py build reset.uf2"""
import logging
import os
import struct
import sys
import tempfile
import time

_PROJEKT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Ordner python (Aufruf als Datei)
if _PROJEKT not in sys.path:
    sys.path.insert(0, _PROJEKT)

from headless import headless_pico  # noqa: E402

logger = logging.getLogger(__name__)

RAM_START = 0x20000000        # Zieladresse und Startadresse
FAMILY_RP2040 = 0xE48BFF56
PAYLOAD = 256                 # das Boot-ROM nimmt nur Blöcke mit 256 Byte Nutzdaten

# Thumb-Code (Cortex-M0+), lageunabhängig, wie rp2040.reboot() bzw. watchdog_reboot(0, 0, ...) im Pico SDK
RESET_CODE = struct.pack(
    "<10H3I",
    0x4804,        # ldr  r0, =0x40058000   WATCHDOG
    0x2100,        # movs r1, #0
    0x61C1,        # str  r1, [r0, #0x1c]   SCRATCH4 = 0: normaler Start aus dem Flash
    0x4A04,        # ldr  r2, =0x40010000   PSM
    0x4904,        # ldr  r1, =0x0001fffc
    0x6091,        # str  r1, [r2, #8]      WDSEL: alles zurücksetzen außer den Oszillatoren
    0x2101,        # movs r1, #1
    0x07C9,        # lsls r1, r1, #31
    0x6001,        # str  r1, [r0, #0]      CTRL.TRIGGER: Watchdog sofort auslösen
    0xE7FE,        # b    .
    0x40058000, 0x40010000, 0x0001FFFC)


def build_uf2() -> bytes:
    """Die reset.uf2: ein einziger Block (512 Byte) mit Zieladresse im RAM"""
    head = struct.pack("<8I", 0x0A324655, 0x9E5D5157, 0x00002000, RAM_START, PAYLOAD, 0, 1, FAMILY_RP2040)
    return head + RESET_CODE.ljust(476, b"\0") + struct.pack("<I", 0x0AB16F30)


def reset_over_drive(port: str, wait_s: float = 20.0) -> None:  # v1.01
    """Startet den Pico am Anschluss port neu; der Anschluss darf nicht offen sein. Die reset.uf2 schreibt headless_pico.flash_uf2 (picotool, sonst Laufwerk). RuntimeError mit einer Meldung für den Anwender, wenn es nicht gelingt.
    Ist schon ein Pico im Bootmodus, wird abgebrochen: picotool könnte sonst den falschen Pico ansprechen."""  # v1.01
    if headless_pico.find_boot_drives():  # v1.01
        raise RuntimeError("Es ist schon ein Pico im Bootmodus (Laufwerk RPI-RP2). Bitte diesen zuerst neu einstecken und dann noch einmal versuchen.")  # v1.01
    with tempfile.TemporaryDirectory(prefix="mll_pico_reset_") as folder:  # v1.01
        path = os.path.join(folder, "reset.uf2")  # v1.01
        with open(path, "wb") as f:  # v1.01
            f.write(build_uf2())  # v1.01
        headless_pico.flash_uf2(path, serial_port=port, wait_s=wait_s)  # v1.01
    logger.info("Pico %s: reset.uf2 geschrieben, der Pico startet neu", port)  # v1.01


def main(argv=None) -> int:
    """python headless_pico_reset.py build reset.uf2 | reset COM5"""
    import argparse
    parser = argparse.ArgumentParser(prog="headless_pico_reset")
    parser.add_argument("command", choices=["build", "reset"])
    parser.add_argument("target", help="build: Name der Datei, reset: serieller Anschluss")
    args = parser.parse_args(argv)
    if args.command == "build":
        with open(args.target, "wb") as f:
            f.write(build_uf2())
        return 0
    start = time.monotonic()
    try:
        reset_over_drive(args.target)
    except RuntimeError as ex:
        print("Fehler: " + str(ex), flush=True)
        return 1
    print("Reset gesendet nach %.1f s" % (time.monotonic() - start), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
