# Datei-Version: 1.00 (2026-12-17) - test_multiplexer_original.py
# Name: test_multiplexer_original.py
# Path: test_multiplexer_original.py
# Version: 1.00
# Last Update: 2026-12-17
# Author: moosbewohner
# Licence: GPL V3
# History of Change:
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import patch  # v1.00


class MultiplexerOriginalTests(unittest.TestCase):  # v1.00
    @classmethod  # v1.00
    def setUpClass(cls):  # v1.00
        cls.directory = tempfile.TemporaryDirectory(prefix='mll-multiplexer-test-',ignore_cleanup_errors=True)  # v1.00
        cls.environment = patch.dict(os.environ, MLL_DATA_DIR=cls.directory.name, MLL_HEADLESS='1')  # v1.00
        cls.environment.start()  # v1.00
        import no_tk  # v1.00
        no_tk.install(force=True)  # v1.00
        import webmobaledlib  # v1.00
        if webmobaledlib.ctrl is None:  # v1.00
            webmobaledlib.start_backend()  # v1.00
        from headless import headless_multiplexer  # v1.00
        import proggen.M80_Create_Multiplexer  # v1.00
        cls.mux = headless_multiplexer  # v1.00
        cls.generator = proggen.M80_Create_Multiplexer  # v1.00

    @classmethod  # v1.00
    def tearDownClass(cls):  # v1.00
        cls.environment.stop()  # v1.00
        cls.directory.cleanup()  # v1.00

    def test_parallel_real_header(self):  # v1.00
        from multiplexer_parallel import Layout, example  # v1.00
        import ExcelAPI.XLA_Application as app  # v1.00
        import proggen.M25_Columns as col  # v1.00
        import proggen.M06_Write_Header as header  # v1.00
        import proggen.M09_Select_Macro as select  # v1.00
        from _web import web_multiplexer as web  # v1.00
        plan = Layout(example())  # v1.00
        section = self.mux.transfer_layout(plan)  # v1.00
        saved = self.mux.read_ini()  # v1.00
        self.assertIn('Multiplexer_Test',saved)  # v1.00
        self.assertEqual(Layout.load(saved,section).summary(),'G1 (1–3)  ·  G2 (4–9)  ·  G3 (10–19)')  # v1.00
        macro = plan.macro(2)  # v1.00
        row = 3  # v1.00
        old = app.Application.EnableEvents  # v1.00
        app.Application.EnableEvents = False  # v1.00
        try:  # v1.00
            app.CellDict[row,col.Descrip_Col] = section[len('Multiplexer_'):]  # v1.00
            def cell(r,c):  # v1.00
                return SimpleNamespace(Value=section[len('Multiplexer_'):] if c==col.Descrip_Col else 'SwitchB7')  # v1.00
            with patch.object(web,'show_parameters',return_value=(macro,'SwitchB7')),patch.object(self.generator,'Cells',side_effect=cell):  # v1.00
                result=select.__dict__['__Proc_General']('LedCnt_Mux','Multiplexer(#LED,#InCh,#LocInCh,Brightness,Groups,#Options,RndMinTime,RndMaxTime,#CtrMode,ControlNr,LedCnt_Mux)','',3,2,0)  # v1.00
            self.assertTrue(result.startswith('19$Multiplexer('),result)  # v1.00
            self.assertEqual(self.mux.local_count(result),12)  # v1.00
            app.CellDict[row,col.Config__Col] = result.split('$')[1]  # v1.00
            app.CellDict[row,col.LocInCh_Col] = 12  # v1.00
            app.CellDict[row,col.LEDs____Col] = 19  # v1.00
            header.LocInChNr = 5  # v1.00
            text=header.Generate_Config_Line(7,0,'SwitchB7',row,col.Config__Col,0)  # v1.00
            self.assertEqual(header.LocInChNr,17)  # v1.00
            self.assertEqual(text.count('RandMux('),3)  # v1.00
            for i,(led,n,start,mode,ms) in enumerate([(7,9,0,'RF_SEQ',3000),(10,18,4,'0',5000),(16,30,8,'RF_SEQ',7000)]):  # v1.00
                self.assertIn(f'RandMux(LOC_INCH5+{start}, LOC_INCH5+{start+3}, SwitchB7, {mode}, {ms} ms, {ms} ms)',text)  # v1.00
                self.assertIn(f'XPatternT1({led},',text)  # v1.00
                for k in range(1,4):  # v1.00
                    self.assertIn(f',LOC_INCH5+{start+k},{n},0,{255-35*i},',text)  # v1.00
            self.assertNotIn('MLL_PLAYLISTS',text)  # v1.00
            app.CellDict[row,col.LocInCh_Col] = 4  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                header.Generate_Config_Line(7,0,'SI_1',row,col.Config__Col,0)  # v1.00
        finally:  # v1.00
            app.Application.EnableEvents=old  # v1.00

    def test_parallel_timing(self):  # v1.00
        from multiplexer_parallel import Layout, Player, example  # v1.00
        import random  # v1.00
        plan=Layout(example())  # v1.00
        players=[Player(row,random.Random(1)) for row in plan.rows]  # v1.00
        self.assertEqual([x.frame(0,False)[0] for x in players],['Timeline A','Timeline D','Timeline G'])  # v1.00
        self.assertEqual([x.frame(3000,False)[0] for x in players],['Timeline B','Timeline D','Timeline G'])  # v1.00
        self.assertEqual([x.frame(5000,False)[0] for x in players],['Timeline B','Timeline E','Timeline G'])  # v1.00
        self.assertEqual([x.frame(7000,False)[0] for x in players],['Timeline C','Timeline E','Timeline H'])  # v1.00

    def test_parallel_partial_masks_and_repeats(self):  # v1.00
        from multiplexer_parallel import Layout, example  # v1.00
        groups=example()  # v1.00
        groups[0].repeats=2  # v1.00
        groups[1].options[1].selected=False  # v1.00
        plan=Layout(groups)  # v1.00
        self.assertEqual((plan.count,plan.inputs),(22,11))  # v1.00
        code='\n'.join(plan.commands(0,'LOC_INCH0','SI_1'))  # v1.00
        self.assertEqual(code.count('RandMux('),3)  # v1.00
        self.assertIn('RandMux(LOC_INCH0+4, LOC_INCH0+6, SI_1',code)  # v1.00
        self.assertIn('XPatternT1(12,',code)  # v1.00
        self.assertIn('XPatternT1(3,',code)  # v1.00
        groups[1].options[0].selected=False  # v1.00
        groups[1].options[2].selected=False  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            Layout(groups)  # v1.00

    def test_parallel_snapshot(self):  # v1.00
        from multiplexer_parallel import Layout, example  # v1.00
        groups=example()  # v1.00
        one=self.mux.transfer_layout(Layout(groups))  # v1.00
        groups[0].brightness=17  # v1.00
        two=self.mux.transfer_layout(Layout(groups))  # v1.00
        self.assertNotEqual(one,two)  # v1.00
        saved=self.mux.read_ini()  # v1.00
        self.assertEqual(Layout.load(saved,one).groups[0].brightness,255)  # v1.00
        self.assertEqual(Layout.load(saved,two).groups[0].brightness,17)  # v1.00
        saved.set(one,'Number_Of_LEDs','20')  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            Layout.load(saved,one)  # v1.00
    def test_infer_led_type(self):  # v1.00
        for key, channels, expected in [('', 4, 'Single LEDs'), ('LED_Type=', 12, 'RGB LEDs')]:  # v1.00
            data = f'[Multiplexer_Test]\nNumber_Of_LEDs=4\n{key}\nOption 2 Pattern=PatternT1(LED,4,InCh,{channels},0,128,0,PM_NORMAL,100,1,0,0)'  # v1.00
            parser = self.mux.read_ini(data)  # v1.00
            self.assertEqual(self.mux.validate_selection(parser, 'Multiplexer_Test', 2), (4, expected))  # v1.00
            other = self.mux.read_ini(data.replace(key+'\nOption', 'LED_Type=Single LEDs\nOption'))  # v1.00
            self.assertEqual(other.get('Multiplexer_Test', 'LED_Type'), 'Single LEDs')  # v1.00

    def setUp(self):  # v1.00
        self.parser = self.mux.read_ini('[Multiplexer_Test]\nDescription=Lichtmuster\nNumber_Of_LEDs=4\nLED_Type=RGB LEDs\nEnable_DCC_Button=1\nControlNr=123\n')  # v1.00
        for i in range(1,9):  # v1.00
            self.parser.set('Multiplexer_Test',f'Option {i} Name',f'Muster {i}')  # v1.00
            family = 'APatternT1' if i == 2 else 'PatternT1'  # v1.00
            self.parser.set('Multiplexer_Test',f'Option {i} Pattern',f'{family}(#LED,4,#InCh,12,0,255,0,PM_NORMAL,500 ms,{i},0,0)')  # v1.00
        self.mux.save_ini(self.parser)  # v1.00
        import proggen.M06_Write_Header_SW as sw  # v1.00
        for name,value in [('DstVar_List',' '),('DstVar_Source',{}),('MultiSet_DstVar_List',' ')]:  # v1.00
            mock=patch.object(sw,name,value)  # v1.00
            mock.start()  # v1.00
            self.addCleanup(mock.stop)  # v1.00
        self.generator.MltPlxr=0  # v1.00

    def generate(self,mask=5,repeats=1):  # v1.00
        with patch.object(self.generator,'Cells',return_value=SimpleNamespace(Value='Test')):  # v1.00
            return self.generator.Get_Multiplexer_Group(f'Multiplexer(7, [Multiplexer], 50, 128, {repeats}, {mask}, 3 Sek, 30 Sek, CF_ROTATE|CF_SKIP0, 123, 4)','Test',3)  # v1.00

    def test_empty_description_does_not_close_unopened_comment(self):  # v1.00
        add = self.generator.__dict__['__Add_Description']  # v1.00
        for command in ('  /* Option 1 - Ring */ ', '  PatternT1(0,1,SI_1,1,0,255,0,PM_NORMAL,500,0)'):  # v1.00
            with self.subTest(command=command):  # v1.00
                self.assertEqual(add(command, '', False), command + self.generator.vbCr)  # v1.00

    def test_generated_comments_with_empty_and_nonempty_description(self):  # v1.00
        import re  # v1.00
        for description in ('', 'Lichtmuster'):  # v1.00
            self.parser.set('Multiplexer_Test', 'Description', description)  # v1.00
            self.mux.save_ini(self.parser)  # v1.00
            for mask in (1, 5, 255):  # v1.00
                with self.subTest(description=description, mask=mask):  # v1.00
                    text = self.generate(mask, 2)  # v1.00
                    code = re.sub(r'/\*.*?\*/|//[^\r\n]*', '', text, flags=re.S)  # v1.00
                    self.assertNotIn('*/', code)  # v1.00
                    self.assertNotIn('/*', code)  # v1.00
                    self.assertIn('XPatternT1(', code)  # v1.00

    def test_selected_patterns_and_immediate_sequence(self):  # v1.00
        for mask in (1,5,129,255):  # v1.00
            with self.subTest(mask=mask):  # v1.00
                self.generator.MltPlxr=0  # v1.00
                output=self.generate(mask,2)  # v1.00
                lines=[line.split('/*',1)[0].strip() for line in output.splitlines()]  # v1.00
                commands=[line for line in lines if line and not line.startswith('//')]  # v1.00
                expected=[f'RandMux(50+0, 50+{mask.bit_count()}, SI_1, RF_SEQ, 3 Sek, 30 Sek)']  # v1.00
                for led in (7,11):  # v1.00
                    expected.append(f'XPatternT1({led},4, 50+0,12,0,128,0,PM_NORMAL,1 sec,0,0,0)')  # v1.00
                    position=1  # v1.00
                    for i in range(1,9):  # v1.00
                        if mask & (1 << (i-1)):  # v1.00
                            family='APatternT1' if i == 2 else 'PatternT1'  # v1.00
                            expected.append(f'{family}({led},4, 50+{position},12,0,128,0,PM_NORMAL,500 ms,{i},0,0)')  # v1.00
                            position+=1  # v1.00
                self.assertEqual(commands,expected)  # v1.00

    def test_immediate_random_with_enable(self):  # v1.00
        with patch.object(self.generator,'Cells',return_value=SimpleNamespace(Value='Test')):  # v1.00
            for mask in range(1,256):  # v1.00
                output=self.generator.Get_Multiplexer_Group(f'Multiplexer(7, SwitchB7, 50, 128, 2, {mask}, 7 Sek, 11 Sek, CF_RANDOM|CF_SKIP0, 123, 4)','Test',3)  # v1.00
                self.assertIn(f'RandMux(50+0, 50+{mask.bit_count()}, SwitchB7, 0, 7 Sek, 11 Sek)',output)  # v1.00
                self.assertEqual(output.count('RandMux('),1)  # v1.00
                self.assertNotIn('Counter(',output)  # v1.00
                self.assertNotIn('Random(',output)  # v1.00
    def test_bitmask_all_eight_slots(self):  # v1.00
        for mask in range(256):  # v1.00
            self.assertEqual(self.generator.__dict__['__Count_Ones'](mask),bin(mask).count('1'))  # v1.00

    def test_ansi_utf8_and_long_pattern_not_truncated(self):  # v1.00
        data='[Multiplexer_Test]\nDescription=Grün ß\nOption 1 Pattern='+('1,'*3000)  # v1.00
        for encoding in ('cp1252','utf-8-sig'):  # v1.00
            parser=self.mux.read_ini(data.encode(encoding))  # v1.00
            self.assertEqual(parser.get('Multiplexer_Test','Description'),'Grün ß')  # v1.00
            self.assertEqual(len(parser.get('Multiplexer_Test','Option 1 Pattern')),6000)  # v1.00
        self.mux.write_value('Multiplexer_Test','Description','Neu')  # v1.00
        self.assertEqual(self.mux.read_value('Multiplexer_Test','Description'),'Neu')  # v1.00
        self.assertTrue(self.mux.ini_path().with_suffix('.ini.bak').exists())  # v1.00

    def test_missing_selected_pattern_and_goto_rejected(self):  # v1.00
        self.parser.remove_option('Multiplexer_Test','Option 8 Pattern')  # v1.00
        self.mux.validate_selection(self.parser,'Multiplexer_Test',1)  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            self.mux.validate_selection(self.parser,'Multiplexer_Test',128)  # v1.00
        self.parser.set('Multiplexer_Test','Option 1 Pattern','XPatternT1(#LED,4,SI_LocalVar,12,0,255,0,PM_NORMAL,1 Sek,0)')  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            self.mux.validate_selection(self.parser,'Multiplexer_Test',1)  # v1.00

    def test_original_led_count_and_channel_suffix(self):  # v1.00
        import proggen.M25_Columns as columns  # v1.00
        macro=self.mux.result(self.parser,'Multiplexer_Test',5,128,2,3000,30000,True,2)  # v1.00
        def cell(row,col):  # v1.00
            return SimpleNamespace(Value='Test' if col==columns.Descrip_Col else '[Multiplexer]')  # v1.00
        with patch.object(self.generator,'Cells',side_effect=cell):  # v1.00
            value,leds=self.generator.Special_Multiplexer_Ext(macro,'')  # v1.00
        self.assertEqual(leds,'8')  # v1.00
        self.assertTrue(value.endswith('4)$2'))  # v1.00
        self.assertEqual(value.count('$'),1)  # v1.00

    def test_single_led_channel_count(self):  # v1.00
        self.parser.set('Multiplexer_Test','LED_Type','Single LEDs')  # v1.00
        self.parser.set('Multiplexer_Test','Number_Of_LEDs','12')  # v1.00
        self.mux.save_ini(self.parser)  # v1.00
        import proggen.M25_Columns as columns  # v1.00
        with patch.object(self.generator,'Cells',side_effect=lambda row,col:SimpleNamespace(Value='Test' if col==columns.Descrip_Col else '[Multiplexer]')):  # v1.00
            _,leds=self.generator.Special_Multiplexer_Ext(self.mux.result(self.parser,'Multiplexer_Test',1,128,2,3000,30000,False,0),'')  # v1.00
        self.assertEqual(leds,'C1-24')  # v1.00

    def test_full_macro_parameter_chain(self):  # v1.00
        import proggen.M09_Select_Macro as select  # v1.00
        from _web import web_multiplexer as web  # v1.00
        import proggen.M25_Columns as columns  # v1.00
        macro=self.mux.result(self.parser,'Multiplexer_Test',5,128,2,3000,30000,False,2)  # v1.00
        with patch.object(web,'show_parameters',return_value=(macro,'[Multiplexer]')), patch.object(self.generator,'Cells',side_effect=lambda row,col:SimpleNamespace(Value='Test' if col==columns.Descrip_Col else '[Multiplexer]')):  # v1.00
            result=select.__dict__['__Proc_General']('LedCnt_Mux','Multiplexer(#LED,#InCh,#LocInCh,Brightness,Groups,#Options,RndMinTime,RndMaxTime,#CtrMode,ControlNr,LedCnt_Mux)','',3,2,0)  # v1.00
        self.assertTrue(result.startswith('8$Multiplexer('))  # v1.00
        self.assertTrue(result.endswith('4)$2'))  # v1.00

    def test_original_time_conversion(self):  # v1.00
        import pattgen.M30_Tools as tools  # v1.00
        self.assertEqual(tools.Convert_TimeStr_to_ms('3 Sek'),3000)  # v1.00
        self.assertEqual(tools.Convert_TimeStr_to_ms('0,5 Min'),30000)  # v1.00
        self.assertEqual(tools.Convert_TimeStr_to_ms('1 Min + 2 Sec + 200 ms'),62200)  # v1.00
        self.assertLess(tools.Convert_TimeStr_to_ms('kaputt'),0)  # v1.00

    def test_existing_m06_header_path_expands_multiplexer(self):  # v1.00
        import ExcelAPI.XLA_Application as app  # v1.00
        import proggen.M25_Columns as columns  # v1.00
        import proggen.M06_Write_Header as header  # v1.00
        row=3  # v1.00
        old_events=app.Application.EnableEvents  # v1.00
        app.Application.EnableEvents=False  # v1.00
        try:  # v1.00
            app.CellDict[row,columns.Descrip_Col]='Test'  # v1.00
            app.CellDict[row,columns.Config__Col]=self.mux.result(self.parser,'Multiplexer_Test',5,128,1,3000,30000,False,0).split('$')[0]  # v1.00
            app.CellDict[row,columns.LocInCh_Col]=3  # v1.00
            app.CellDict[row,columns.LEDs____Col]=4  # v1.00
            header.LocInChNr=0  # v1.00
            text=header.Generate_Config_Line(7,0,'SI_1',row,columns.Config__Col,0)  # v1.00
            self.assertIn('RandMux(LOC_INCH0+0, LOC_INCH0+2, SI_1, RF_SEQ,',text)  # v1.00
            self.assertIn('LOC_INCH0+2',text)  # v1.00
            self.assertIn('PatternT1(7,4',text)  # v1.00
            self.assertNotIn('Multiplexer(', '\n'.join(line for line in text.splitlines() if not line.strip().startswith('//')))  # v1.00
            self.assertEqual(header.LocInChNr,3)  # v1.00
        finally:  # v1.00
            app.Application.EnableEvents=old_events  # v1.00

    def test_header_initialization_resets_multiplexer_counter(self):  # v1.00
        import proggen.M06_Write_Header as header  # v1.00
        self.generator.MltPlxr=12  # v1.00
        header.Init_HeaderFile_Generation()  # v1.00
        self.assertEqual(self.generator.MltPlxr,0)  # v1.00

    def test_editor_transfer_preserves_other_groups_and_replaces_matching_group(self):  # v1.00
        incoming=self.mux.read_ini('[Multiplexer_Macro]\nVersion=v1.00\n[Multiplexer_Neu]\nNumber_Of_LEDs=4\nLED_Type=RGB LEDs\nDescription=Aus dem Editor\nPreview_Selected=1\nPreview_Brightness=77\nPreview_Repeats=2\nPreview_MinTime=2000\nPreview_MaxTime=9000\nPreview_Mode=zufällig\nOption 1 Pattern=PatternT1(#LED,4,#InCh,12,0,255,0,PM_NORMAL,500 ms,1,0,0)\n')  # v1.00
        import io  # v1.00
        stream=io.StringIO()  # v1.00
        incoming.write(stream)  # v1.00
        self.assertEqual(self.mux.transfer_ini(stream.getvalue()),['Multiplexer_Neu'])  # v1.00
        saved=self.mux.read_ini()  # v1.00
        self.assertEqual(set(self.mux.groups(saved)),{'Multiplexer_Test','Multiplexer_Neu'})  # v1.00
        self.assertEqual(saved.getint('Multiplexer_Macro','Number_Of_Multiplexers'),2)  # v1.00
        self.assertEqual(saved.get('Multiplexer_Test','Option 1 Pattern'),self.parser.get('Multiplexer_Test','Option 1 Pattern'))  # v1.00
        self.mux.transfer_ini(stream.getvalue())  # v1.00
        self.assertEqual(len(self.mux.groups()),2)  # v1.00
        defaults=self.mux.editor_defaults(saved,'Multiplexer_Neu')  # v1.00
        self.assertEqual(defaults,{'mask':1,'brightness':77,'repeats':2,'minimum':'2000 ms','maximum':'9000 ms','random':True})  # v1.00

    def test_bad_editor_transfer_leaves_existing_file_unchanged(self):  # v1.00
        before=self.mux.ini_path().read_bytes()  # v1.00
        with self.assertRaises(ValueError):  # v1.00
            self.mux.transfer_ini('[Multiplexer_Fehler]\nNumber_Of_LEDs=4\nLED_Type=RGB LEDs\nOption 1 Pattern=kaputt\n')  # v1.00
        self.assertEqual(self.mux.ini_path().read_bytes(),before)  # v1.00

    def test_legacy_ini_keeps_original_dialog_defaults(self):  # v1.00
        defaults=self.mux.editor_defaults(self.parser,'Multiplexer_Test')  # v1.00
        self.assertEqual(defaults['mask'],255)  # v1.00
        self.assertEqual(defaults['brightness'],128)  # v1.00
        self.assertEqual(defaults['repeats'],1)  # v1.00
        self.assertFalse(defaults['random'])  # v1.00

    def test_cancel_does_not_change_address(self):  # v1.00
        from _web import web_multiplexer as web  # v1.00
        with patch.object(web.wd,'bridge_usable',return_value=True),patch.object(web.wd,'call_in_loop',return_value=None):  # v1.00
            self.assertEqual(web.show_parameters('','Test','123',0),('','123'))  # v1.00

    def test_macro_dispatch_uses_dedicated_dialog(self):  # v1.00
        import proggen.M09_Select_Macro as select  # v1.00
        from _web import web_multiplexer as web  # v1.00
        macro=self.mux.result(self.parser,'Multiplexer_Test',1,128,1,3000,30000,False,0)  # v1.00
        with patch.object(web,'show_parameters',return_value=(macro,'[Multiplexer]')) as dialog:  # v1.00
            result=select.__dict__['__Proc_General_With_Other_Par']('Multiplexer(#LED,#InCh,#LocInCh,128,1,1,3 Sek,30 Sek,CF_ROTATE,123,4)','',3,True,0,0)  # v1.00
        self.assertEqual(result,macro)  # v1.00
        self.assertEqual(select.Userform_Res_Address,'[Multiplexer]')  # v1.00
        dialog.assert_called_once()  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
