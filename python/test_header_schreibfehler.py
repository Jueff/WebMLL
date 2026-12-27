# Datei-Version: 1.00 (2026-12-27) - test_header_schreibfehler.py
"""Issue 382: Schreibfehler beim Erzeugen von LEDs_AutoProg.h (Meldung, Rueckgabe False, alte Datei bleibt, kein Hochladen).

Aufruf: python -m pytest test_header_schreibfehler.py"""
import os
import tempfile
import unittest
from unittest import mock

import proggen.M06_Write_Header as M06
from vb2py.vbfunctions import VBFiles


class HeaderWriteTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.header = os.path.join(self.folder, "LEDs_AutoProg.h")
        with open(self.header, "wb") as fh:
            fh.write(b"alte Fassung\r\n")
        fakes = {name: mock.MagicMock() for name in ("P01", "M02", "M08", "M09", "M20", "M25", "M30", "M38", "M42", "M06SW", "M06LED", "M06Sound", "M28", "M37", "M39", "M80", "PG")}
        fakes["M02"].LED_CHANNELS = 0
        fakes["M02"].Ino_Dir_LED = ""
        fakes["M02"].Include_FileName = "LEDs_AutoProg.h"
        fakes["M02"].Prog_Version = "1"
        fakes["M08"].Block_ESP32S3_USB.return_value = False
        fakes["M08"].GetWorkbookPath.return_value = self.folder
        fakes["M30"].Get_Current_Platform_Int.return_value = 1000
        fakes["M30"].FileNameExt.return_value = "LEDs_AutoProg.h"
        fakes["M30"].AddSpaceToLen.side_effect = lambda text, length: text
        fakes["M25"].Page_ID = "DCC"
        fakes["M42"].Decide.return_value = False
        fakes["M37"].Get_Lib_Version.return_value = "1.0"
        fakes["M28"].Get_String_Config_Var.return_value = ""
        fakes["M28"].Get_Bool_Config_Var.return_value = False
        fakes["PG"].ThisWorkbook.Name = "webMLL"
        fakes["PG"].global_controller.ARDUINOTest = False
        fakes["P01"].Date_str.return_value = "heute"
        fakes["P01"].Time_str.return_value = "jetzt"
        fakes["P01"].val.side_effect = float
        fakes["P01"].Cells.return_value.Value = ""
        fakes["M06SW"].Alias_Names_List = ""
        fakes["M09"].Get_Language_Str.side_effect = lambda text: text
        fakes["M06SW"].Create_Loc_InCh_Defines.return_value = ("", 1)
        fakes["M06SW"].Write_Switches_Header_File_Part_A.return_value = (True, 1)
        fakes["M06SW"].Store_Status_Enabled = False
        fakes["M06SW"].USE_ATTiny_CAN_GBM = False
        fakes["Write_Identify_Defines"] = mock.MagicMock()
        fakes["DelTailingEmptyLines"] = lambda text: text
        fakes["Time"] = ""
        values = dict(ConfigTxt="// config\n", Channel=1, NumLeds=0, ErrorText="", Ext_AddrTxt="", Store_ValuesTxt="", InChTxt="", Start_Values="",
                      DayAndNightTimer="", Status_LED_Extra=0, LocInChNr=0, MINLEDs=20)
        patcher = mock.patch.multiple(M06, create=True, **fakes, **values)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.fakes = fakes
        self.channels = VBFiles.getOpenChannels()

    def content(self):
        with open(self.header, "rb") as fh:
            return fh.read()

    def test_success_replaces_file(self):
        self.assertTrue(M06.Write_Header_File_and_Upload_to_Arduino())
        data = self.content()
        self.assertIn(b"#ifndef __LEDS_AUTOPROG_H__\r\n", data)
        self.assertTrue(data.endswith(b"#endif // __LEDS_AUTOPROG_H__\r\n"))
        self.assertNotIn(b"\r\r", data)
        self.assertEqual(os.listdir(self.folder), ["LEDs_AutoProg.h"])
        self.assertEqual(VBFiles.getOpenChannels(), self.channels)
        self.fakes["M08"].Compile_and_Upload_LED_Prog_to_Arduino.assert_called_once()

    def check_write_error(self, failing):
        with failing:
            self.assertIs(M06.Write_Header_File_and_Upload_to_Arduino(), False)
        message = self.fakes["P01"].MsgBox.call_args.args[0]
        self.assertIn("Fehler beim schreiben der Datei", message)
        self.assertIn("LEDs_AutoProg.h", message)
        self.assertIn("Datentraeger voll", message)
        self.assertEqual(self.content(), b"alte Fassung\r\n")
        self.assertEqual(os.listdir(self.folder), ["LEDs_AutoProg.h"])
        self.assertEqual(VBFiles.getOpenChannels(), self.channels)
        self.fakes["M08"].Compile_and_Upload_LED_Prog_to_Arduino.assert_not_called()

    def test_error_while_writing(self):
        real_open = open

        def full_disk(*args, **kwargs):
            fh = real_open(*args, **kwargs)
            fh.write = mock.MagicMock(side_effect=OSError(28, "Datentraeger voll"))
            return fh

        self.check_write_error(mock.patch("builtins.open", full_disk))

    def test_error_while_replacing(self):
        self.check_write_error(mock.patch("os.replace", side_effect=OSError(13, "Datentraeger voll")))


if __name__ == "__main__":
    unittest.main()
