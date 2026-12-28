# Datei-Version: 1.02 (2026-12-28) - test_timeline_pictures.py
# Name: test_timeline_pictures.py
# Path: test_timeline_pictures.py
# Version: 1.02
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.02'
#   1.01 2026-12-11 moosbewohner: Spaltenverschiebung, Grenzen, Ersatz und Wiederherstellung prüfen.
#   1.00 2026-12-04 moosbewohner: Einfügen, Ersetzen, Löschen, Persistenz und Sprachen geprüft.
import unittest  # v1.00
from pathlib import Path  # v1.00
import test_timeline_v37 as base  # v1.00
from _web.timeline_pictures import insert_picture, delete_picture  # v1.00

class PictureTests(unittest.TestCase):  # v1.00
    setUpClass=classmethod(base.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(base.WorkbookTests.tearDownClass.__func__)  # v1.00
    def setUp(self):  # v1.00
        base.WorkbookTests.setUp(self)  # v1.00
        self.ws=self.page.first_sheet()  # v1.00

    def fill(self):  # v1.00
        self.page.remove_pictures(self.ws)  # v1.00
        asset=Path(__file__).parent/'images_btn/Buttons_TL.png'  # v1.00
        for _ in range(3):insert_picture(self.page,self.ws,str(asset))  # v1.00
        return self.page.pictures_of(self.ws)  # v1.00

    def test_append_order_and_first_column(self):  # v1.00
        from _web.web_timeline import picture_layout  # v1.00
        pictures=self.fill()  # v1.00
        self.assertTrue(all(a.Left<b.Left for a,b in zip(pictures,pictures[1:])))  # v1.00
        payload=[{'kind':'pic','url':str(i),'x':s.Left,'w':s.Width,'h':s.Height} for i,s in enumerate(pictures)]  # v1.00
        shown=picture_layout(payload)  # v1.00
        self.assertEqual(shown[0]['x']+shown[0]['w']/2,312+66*1.5)  # v1.00
        self.assertTrue(all(a['x']+a['w']+24<=b['x'] for a,b in zip(shown,shown[1:])))  # v1.00

    def test_replace_middle_preserves_slot_and_other_images(self):  # v1.00
        before=self.fill();left=before[1].Left  # v1.00
        insert_picture(self.page,self.ws,str(Path(__file__).parent/'images_btn/Btn_New_Table.png'),replace=before[1])  # v1.00
        after=self.page.pictures_of(self.ws)  # v1.00
        self.assertEqual(len(after),3)  # v1.00
        self.assertIs(after[0],before[0]);self.assertIs(after[2],before[2])  # v1.00
        self.assertEqual(after[1].Left,left)  # v1.00
        self.assertNotEqual(after[1].Name,before[1].Name)  # v1.00
        self.assertEqual(len(self.ws.persistent_controls_dict['pcf_pictures']),3)  # v1.00

    def test_delete_only_one_instance_and_restore(self):  # v1.00
        pictures=self.fill();path=Path(pictures[1].Name)  # v1.00
        self.assertTrue(delete_picture(self.page,self.ws,pictures[1]))  # v1.00
        remaining=self.page.pictures_of(self.ws)  # v1.00
        self.assertEqual(len(remaining),2);self.assertIs(remaining[0],pictures[0]);self.assertIs(remaining[1],pictures[2])  # v1.00
        self.assertTrue(path.exists())  # v1.00
        self.ws.shapelist[:]=[s for s in self.ws.shapelist if not any(s is p for p in remaining)]  # v1.00
        self.page.restore_pictures(self.ws)  # v1.00
        self.assertEqual(len(self.page.pictures_of(self.ws)),2)  # v1.00

    def test_failed_replace_keeps_original(self):  # v1.00
        pictures=self.fill()  # v1.00
        with self.assertRaises((OSError,ValueError)):  # v1.00
            insert_picture(self.page,self.ws,'missing.png',replace=pictures[1])  # v1.00
        self.assertEqual(self.page.pictures_of(self.ws),pictures)  # v1.00

    def test_stale_target_is_ignored(self):  # v1.00
        pictures=self.fill();delete_picture(self.page,self.ws,pictures[1])  # v1.00
        self.assertFalse(delete_picture(self.page,self.ws,pictures[1]))  # v1.00
        self.assertFalse(insert_picture(self.page,self.ws,'missing.png',replace=pictures[1]))  # v1.00
        self.assertEqual(len(self.page.pictures_of(self.ws)),2)  # v1.00

    def test_move_picture_by_one_column_and_keep_other_positions(self):  # v1.01
        from _web.timeline_pictures import move_picture,picture_columns  # v1.01
        from _web.web_timeline import picture_layout  # v1.01
        pictures=self.fill();names=[str(s.Name) for s in pictures]  # v1.01
        self.assertEqual(list(picture_columns(self.page,self.ws).values()),[2,4,6])  # v1.01
        self.assertTrue(move_picture(self.page,self.ws,pictures[1],-1))  # v1.01
        columns=picture_columns(self.page,self.ws);self.assertEqual([columns[n] for n in names],[2,3,6])  # v1.01
        self.assertFalse(move_picture(self.page,self.ws,pictures[1],-1))  # v1.01
        self.assertTrue(move_picture(self.page,self.ws,pictures[0],-1));self.assertFalse(move_picture(self.page,self.ws,pictures[0],-1))  # v1.01
        payload=[{'kind':'pic','url':n,'x':s.Left,'w':s.Width,'h':s.Height} for n,s in zip(names,pictures)]  # v1.01
        shown=picture_layout(payload,columns=picture_columns(self.page,self.ws))  # v1.01
        self.assertEqual([p['x'] for p in shown],[312,312+2*66,312+5*66])  # v1.01
        self.ws.shapelist[:]=[s for s in self.ws.shapelist if not any(s is pic for pic in pictures)]  # v1.01
        self.page.restore_pictures(self.ws)  # v1.01
        self.assertEqual(picture_columns(self.page,self.ws),self.ws.persistent_controls_dict['timeline_picture_columns'])  # v1.01

    def test_replace_moved_picture_keeps_column_and_new_picture_appends(self):  # v1.01
        from _web.timeline_pictures import move_picture,picture_columns  # v1.01
        pictures=self.fill();self.assertTrue(move_picture(self.page,self.ws,pictures[1],1))  # v1.01
        insert_picture(self.page,self.ws,str(Path(__file__).parent/'images_btn/Btn_New_Table.png'),replace=pictures[1])  # v1.01
        replacement=self.page.pictures_of(self.ws)[1]  # v1.01
        self.assertEqual(picture_columns(self.page,self.ws)[str(replacement.Name)],5)  # v1.01
        insert_picture(self.page,self.ws,str(Path(__file__).parent/'images_btn/Buttons_TL.png'))  # v1.01
        added=self.page.pictures_of(self.ws)[-1];self.assertEqual(picture_columns(self.page,self.ws)[str(added.Name)],8)  # v1.01
        self.assertTrue(delete_picture(self.page,self.ws,replacement))  # v1.01
        self.assertNotIn(str(replacement.Name),self.ws.persistent_controls_dict['timeline_picture_columns'])  # v1.01

    def test_translations(self):  # v1.00
        import csv  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        # rows={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00  # v1.02 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.02
        rows={r[0]:r for r in catalog_rows()}  # v1.02
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                for key in ['Bild ersetzen','Bild löschen','Dieses Bild löschen?','Bilder']:  # v1.00
                    self.assertTrue(rows[key][language]);self.assertEqual(tr(key),rows[key][language])  # v1.00
