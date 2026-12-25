# Datei-Version: 1.04 (2026-12-24) - headless_start.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_start.py
# Path:           headless/headless_start.py
# Version:        1.04
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-24  Version 6.66 (Issue 241, Schritt D): kein Ersatz für tkinter (no_tk) mehr
# ----------------------------------------------------------------------------------------------
"""Startet den Programmgenerator ohne Tk und zeigt die geladenen Blaetter an.

Ablage: Diese Datei liegt im Ordner headless des Projektordners (neben pyMobaLedLib.py). Ausserdem muessen die angepassten Dateien
  ExcelAPI/XLA_Application.py, ExcelAPI/headless_sheet.py und mlpyproggen/Prog_Generator.py an ihrem Platz liegen.
Start aus dem Projektordner:  set MLL_HEADLESS=1   (Linux/Mac: export MLL_HEADLESS=1)   dann   python headless/headless_start.py
"""
import logging
import os
import sys

os.environ["MLL_HEADLESS"] = "1"
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # Projektordner (ueber dem Ordner headless)
if here not in sys.path:
    sys.path.insert(0, here)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

from headless.headless_app_controller import HeadlessAppController     # noqa: E402

import userdata                                                                        # noqa: E402  (Datenordner)

ARGS = {"loaddatafile": "True", "logfilename": userdata.log_file()}   # wie COMMAND_LINE_ARG_DICT
ctrl = HeadlessAppController(mainfile_dir=here, command_line_args=ARGS)
ctrl.on_status.append(lambda text, fg: print("STATUS:", text))
ctrl.create_excel_application()

from headless.headless_proggen import HeadlessProgGeneratorPage         # noqa: E402

page = HeadlessProgGeneratorPage(ctrl)
wb = page.workbook
print("\nWorkbook:", wb.Name)
for ws in wb.sheets:
    sh = ws.tksheet
    print(f"  {ws.Name:22s} {sh.get_total_rows():6d} Zeilen x {sh.get_total_columns():3d} Spalten  ({type(sh).__name__})")

dcc = wb.sheets[0]
print("\nBlatt", dcc.Name, "- erste 5 Zeilen (bis Spalte 8):")
for row in dcc.tksheet.get_data(0, 0, 5, 8):
    print("  ", row)
