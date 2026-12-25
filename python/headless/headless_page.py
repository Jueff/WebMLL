# Datei-Version: 1.00 (2026-12-24) - headless_page.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_page.py
# Path:           headless/headless_page.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu (Issue 241, Schritt B): gemeinsame Basis der Seiten Programm Generator und Pattern Generator. Die Methoden standen bisher in den Tk-Seiten Prog_GeneratorPage und Pattern_GeneratorPage
# ----------------------------------------------------------------------------------------------
"""Gemeinsame Basis der Seiten Programm Generator (headless_proggen.py) und Pattern Generator (headless_pattgen.py).

Zugriff auf die Einstellungen ueber den Controller. Die uebersetzten Excel-Module rufen diese Methoden ueber dialog_parent auf."""
from __future__ import annotations


class GeneratorPageBase:
    """Seite mit self.controller (HeadlessAppController)"""

    def getConfigData(self, key):
        return self.controller.getConfigData(key)

    def readConfigData(self):
        self.controller.readConfigData()

    def setConfigData(self,key, value):
        self.controller.setConfigData(key, value)

    def setParamData(self,key, value):
        self.controller.setParamData(key, value)

    def get_param_config_dict(self, paramkey):
        paramconfig_dict = self.controller.MacroParamDef.data.get(paramkey,{})
        return paramconfig_dict

    def update(self):
        """Die Oberflaeche im Browser aktualisiert sich selbst"""

    def after(self, ms, func=None, *args):
        return self.controller.after(ms, func, *args)
