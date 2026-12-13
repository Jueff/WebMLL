# Datei-Version: 1.00 (2026-12-13) - test_simulator_inputs.py
# Tests fuer M39 1.29: Kanalzaehlung (_sim_inputs), Loslassen (ReleaseOnSimulator), Startwerte (_apply_start_values).
# SetInput wird aufgezeichnet, das Blatt nachgebildet. Kein Excel und kein Simulatorfenster noetig.
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M39_Simulator as M39
import proggen.M25_Columns as M25
import proggen.M02_Public as M02
import proggen.M30_Tools as M30

TYPE_BITS = {0: 0, 1: 16384, 2: 32768}


def key(address, typ):
    return address + TYPE_BITS[typ]


class SimTestBase(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.mapping = {}
        self.visible = True
        patches = [
            mock.patch.object(M39, "SetInput", side_effect=lambda ch, v: self.calls.append((ch, v))),
            mock.patch.object(M39, "IsLEDWindowVisible", side_effect=lambda: self.visible),
            mock.patch.object(M39.M28, "Get_String_Config_Var", return_value="0"),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        setattr(M39, "__AddressMapping", self.mapping)
        self.addCleanup(setattr, M39, "__AddressMapping", None)


class TestSimInputs(SimTestBase):
    def test_channels_count_like_send_to_simulator(self):
        # Adresse 5 mit einem Eingang, Adresse 7 mit zwei Eingaengen (Typ 0)
        self.mapping.update({key(5, 0): 1, key(7, 0): 2})
        self.assertEqual(M39._sim_inputs(), [(5, 0, 0), (7, 0, 1), (8, 0, 2)])

    def test_pair_type_uses_two_channels(self):
        # Taster-Paar (Typ 1 und 2) belegt je zwei Kanaele und zaehlt die Adresse weiter
        self.mapping.update({key(10, 1): 2})
        self.assertEqual(M39._sim_inputs(), [(10, 1, 0), (10, 2, 1)])

    def test_empty_mapping(self):
        self.assertEqual(M39._sim_inputs(), [])


class TestRelease(SimTestBase):
    def test_release_sets_channel_to_zero(self):
        self.mapping.update({key(5, 0): 1, key(7, 0): 2})
        self.assertTrue(M39.ReleaseOnSimulator(8))
        self.assertEqual(self.calls, [(2, 0)])

    def test_release_unknown_address(self):
        self.mapping.update({key(5, 0): 1})
        self.assertFalse(M39.ReleaseOnSimulator(9))
        self.assertEqual(self.calls, [])

    def test_release_without_window_does_nothing(self):
        self.mapping.update({key(5, 0): 1})
        self.visible = False
        self.assertFalse(M39.ReleaseOnSimulator(5))
        self.assertEqual(self.calls, [])


class FakeSheet:
    def __init__(self, shapes, cells):
        self.Shapes = shapes
        self._cells = cells

    def cell(self, row, col):
        return self._cells.get((row, col), "")


def shape(name, row):
    return types.SimpleNamespace(OnAction="DCCSend", Name=name, TopLeftCell_Row=row)


class TestStartValues(SimTestBase):
    def run_with_sheet(self, shapes, cells):
        sheet = FakeSheet(shapes, cells)
        with mock.patch.object(M39.P01, "ActiveSheet", sheet), \
             mock.patch.object(M39.P01, "Cells", side_effect=lambda r, c: sheet.cell(r, c)), \
             mock.patch.object(M39.M25, "Make_sure_that_Col_Variables_match"), \
             mock.patch.object(M39.M25, "Start_V_Col", 6), \
             mock.patch.object(M39.M30, "LastUsedRow", return_value=4), \
             mock.patch.object(M39.M02, "FirstDat_Row", 3):
            M39._apply_start_values()

    def test_start_value_one_sets_input_on(self):
        self.mapping.update({key(5, 0): 1})
        self.run_with_sheet([shape("B   5-00-x", 3)], {(3, 6): "1"})
        self.assertEqual(self.calls, [(0, 1)])

    def test_start_value_zero_sets_input_off(self):
        self.mapping.update({key(5, 0): 1})
        self.run_with_sheet([shape("B   5-00-x", 3)], {(3, 6): "0"})
        self.assertEqual(self.calls, [(0, 0)])

    def test_row_without_start_value_is_skipped(self):
        self.mapping.update({key(5, 0): 1})
        self.run_with_sheet([shape("B   5-00-x", 3)], {})
        self.assertEqual(self.calls, [])

    def test_trigger_buttons_are_not_set(self):
        self.mapping.update({key(5, 0): 1})
        self.run_with_sheet([shape("S   5-01-x", 3)], {(3, 6): "1"})
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
