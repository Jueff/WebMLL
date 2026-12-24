# Datei-Version: 1.01 (2026-12-24) - test_goto_act_workbook.py
# Name: test_goto_act_workbook.py
# Path: test_goto_act_workbook.py
# Version: 1.01
# Last Update: 2026-12-24
# Author: Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00 2026-12-17 Harold Linke: Goto Mode mit einem Startpunkt muss das aktive Arbeitsbuch zurücksetzen (Übertragen aus dem Timeline Editor).
import unittest  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import patch, Mock  # v1.00

class GotoActWorkbookTests(unittest.TestCase):  # v1.00
    def run_case(self, start_points):  # v1.00
        import pattgen.M13_Goto_Act as M13  # v1.00
        act = Mock()  # v1.00
        with patch.object(M13.pattgen.M06_Goto_Graph, 'Goto_Mode_is_Active', return_value=True), \
             patch.object(M13.pattgen.M06_Goto_Graph, 'Draw_All_Arrows'), \
             patch.object(M13.pattgen.M06_Goto_Graph, 'Goto_Start_Points', start_points), \
             patch.object(M13.X02, 'ActiveWorkbook', SimpleNamespace(Name='ProgGenerator'), create=True), \
             patch.object(M13.PG, 'ThisWorkbook', SimpleNamespace(Activate=Mock()), create=True), \
             patch.object(M13.X02, 'activate_workbook', act):  # v1.00
            res = M13.Get_Additional_Goto_Activation_Macro('', 1, 0)  # v1.00
        return res, act  # v1.00

    def test_one_start_point_restores_prog_generator(self):  # v1.00
        res, act = self.run_case(1)  # v1.00
        self.assertTrue(res[0])  # v1.00
        act.assert_called_once_with('ProgGenerator')  # v1.00

if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
