#!/usr/bin/env bash
# Datei-Version: 1.01 (2026-12-30) - install_pico_udev.sh, gilt für Version 7.26
# 1.01: Issue 538: Arch und Manjaro: die Gruppe fuer serielle Anschluesse heisst dort uucp statt dialout
# Linux: gibt dem angemeldeten Benutzer Zugriff auf den Raspberry Pi Pico (RP2040, RP2350) im BOOTSEL-Modus und als serielle Schnittstelle.
# Ohne diese Regel meldet PlatformIO beim Hochladen: "picotool was unable to connect. Maybe try 'sudo' or check your permissions."
# Aufruf (einmalig):   sudo bash install/install_pico_udev.sh [Benutzername]
# Das Programm ruft das Skript auch selbst auf (Optionen, Entwicklungsumgebung, "USB-Zugriff fuer den Pico einrichten"); dann fragt pkexec nach dem Passwort.
# Zum Pruefen ohne Administratorrechte: MLL_UDEV_DIR=/Pfad/zu/einem/Ordner bash install/install_pico_udev.sh  (schreibt nur die Regel, aendert keine Gruppen, laedt udev nicht neu)
set -e
TEST_DIR="${MLL_UDEV_DIR:-}"
RULE_DIR="${TEST_DIR:-/etc/udev/rules.d}"
RULE="$RULE_DIR/99-mobaledlib-pico.rules"

if [ -z "$TEST_DIR" ] && [ "$(id -u)" != "0" ]; then
  echo "Bitte mit Administratorrechten ausfuehren:  sudo bash $0"
  exit 1
fi

# Benutzer, der den Pico benutzen soll: Parameter, sonst der Benutzer, der sudo oder pkexec aufgerufen hat
TARGET="${1:-${SUDO_USER:-}}"
if [ -z "$TARGET" ] && [ -n "${PKEXEC_UID:-}" ]; then
  TARGET="$(getent passwd "$PKEXEC_UID" | cut -d: -f1)"
fi

# Gruppe fuer serielle Anschluesse: dialout (Debian, Ubuntu, Fedora), sonst uucp (Arch, Manjaro)
SERIAL_GROUP=""
for g in dialout uucp; do
  if getent group "$g" > /dev/null; then SERIAL_GROUP="$g"; break; fi
done
[ -z "$SERIAL_GROUP" ] && echo "HINWEIS: weder die Gruppe dialout noch uucp gefunden, der serielle Anschluss gilt nur fuer den angemeldeten Benutzer."
SERIAL_RULE="${SERIAL_GROUP:+, GROUP=\"$SERIAL_GROUP\"}"

mkdir -p "$RULE_DIR"
cat > "$RULE" << RULES
# webMobaLedLib: Zugriff auf den Raspberry Pi Pico (RP2040, RP2350) fuer den angemeldeten Benutzer
# BOOTSEL-Modus (picotool, PlatformIO) und serielle Schnittstelle (ttyACM)
SUBSYSTEM=="usb", ATTRS{idVendor}=="2e8a", MODE="0660", TAG+="uaccess", GROUP="plugdev"
KERNEL=="ttyACM[0-9]*", SUBSYSTEM=="tty", ATTRS{idVendor}=="2e8a", MODE="0660", TAG+="uaccess"$SERIAL_RULE
RULES
chmod 644 "$RULE"
echo "Regel geschrieben: $RULE"

if [ -z "$TEST_DIR" ]; then
  if [ -n "$TARGET" ] && id "$TARGET" > /dev/null 2>&1; then
    getent group plugdev > /dev/null || groupadd plugdev
    usermod -a -G "plugdev${SERIAL_GROUP:+,$SERIAL_GROUP}" "$TARGET"
    echo "Benutzer $TARGET ist jetzt in den Gruppen plugdev${SERIAL_GROUP:+ und $SERIAL_GROUP} (gilt nach dem naechsten An- und Abmelden)."
  fi
  udevadm control --reload-rules
  udevadm trigger
  echo "Fertig. Bitte den Pico neu anstecken (BOOTSEL-Taste gedrueckt halten) und das Hochladen wiederholen."
fi
