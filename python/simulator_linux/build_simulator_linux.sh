#!/usr/bin/env bash
# Datei-Version: 1.02 (2026-12-13) - build_simulator_linux.sh
# Aufruf von Hand: bash simulator_linux/build_simulator_linux.sh
# Baut den Simulator wie webMLL (Cache nach Hash, Extensions aus Konfiguration) - die eigentliche Arbeit macht build_simulator.py.
# Ohne Extensions: Eine leere sim_extensions.cpp wird erzeugt.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIBSRC="${1:-$HERE/../libraries/MobaLedLib/src}"
OUT="${2:-$HERE/../Configuration/linux_$(uname -m)}"
EMPTY="$(mktemp -d)"
printf '// leer: keine Extensions\n' > "$EMPTY/sim_extensions.cpp"
python3 - "$HERE" "$LIBSRC" "$OUT" "$EMPTY" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import build_simulator as BS
here, libsrc, out, empty = sys.argv[1:5]
print(BS.build(libsrc, here + "/Arduino-stub", here + "/wrapper_linux.cpp", empty + "/sim_extensions.cpp", [], out))
PY
rm -rf "$EMPTY"
