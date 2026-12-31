# Datei-Version: 1.00 (2026-12-30) - test_timeline_picture_slots.py
# Name: test_timeline_picture_slots.py
# Path: test_timeline_picture_slots.py
# Version: 1.00
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-30 Spalteneinfügen, gemeinsames Verschieben und festes Fotosymbol prüfen.
import unittest  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock  # v1.00
from nicegui import Client,ui  # v1.00
from _web.timeline_pictures import insert_picture,move_picture,picture_columns  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from _web.timeline_editor import Pattern,Step  # v1.00
from test_timeline_pictures import PictureTests  # v1.00

class PictureSlotTests(PictureTests):  # v1.00
    def values(self):  # v1.00
        return list(picture_columns(self.page,self.ws).values())  # v1.00

    def test_move_following_uses_saved_columns(self):  # v1.00
        pictures=self.fill()  # v1.00
        self.ws.persistent_controls_dict['timeline_picture_columns']={str(pictures[i].Name):c for i,c in enumerate([8,2,4])}  # v1.00
        self.assertTrue(move_picture(self.page,self.ws,pictures[2],1,following=True))  # v1.00
        self.assertEqual(self.values(),[9,2,5])  # v1.00

    def test_adjacent_group_can_move_when_single_is_blocked(self):  # v1.00
        pictures=self.fill()  # v1.00
        self.assertTrue(move_picture(self.page,self.ws,pictures[1],1))  # v1.00
        self.assertFalse(move_picture(self.page,self.ws,pictures[1],1))  # v1.00
        self.assertTrue(move_picture(self.page,self.ws,pictures[1],1,following=True))  # v1.00
        self.assertEqual(self.values(),[2,6,7])  # v1.00
        self.assertFalse(move_picture(self.page,self.ws,pictures[0],-1,following=True))  # v1.00
        self.assertEqual(self.values(),[2,6,7])  # v1.00

    def test_insert_at_free_and_occupied_column(self):  # v1.00
        self.fill();asset=Path(__file__).parent/'images_btn/Buttons_TL.png'  # v1.00
        self.assertFalse(insert_picture(self.page,self.ws,str(asset),column=4))  # v1.00
        self.assertEqual(self.values(),[2,4,6])  # v1.00
        self.assertTrue(insert_picture(self.page,self.ws,str(asset),column=4,shift_following=True))  # v1.00
        self.assertEqual(self.values(),[2,5,7,4])  # v1.00
        self.assertTrue(insert_picture(self.page,self.ws,str(asset),column=1))  # v1.00
        self.assertEqual(self.values(),[2,5,7,4,1])  # v1.00
        saved=picture_columns(self.page,self.ws)  # v1.00
        self.ws.shapelist[:]=[];self.page.restore_pictures(self.ws)  # v1.00
        self.assertEqual(picture_columns(self.page,self.ws),saved)  # v1.00

    def test_failed_or_invalid_insert_keeps_positions(self):  # v1.00
        pictures=self.fill()  # v1.00
        with self.assertRaises((OSError,ValueError)):  # v1.00
            insert_picture(self.page,self.ws,'missing.png',column=4,shift_following=True)  # v1.00
        for column in [0,-1,True,'3']:  # v1.00
            self.assertFalse(insert_picture(self.page,self.ws,'missing.png',column=column))  # v1.00
        self.assertEqual(self.values(),[2,4,6])  # v1.00
        self.assertEqual(self.page.pictures_of(self.ws),pictures)  # v1.00

class PictureSlotUiTests(unittest.TestCase):  # v1.00
    def test_new_messages_are_translated(self):  # v1.00
        from _web.web_i18n import catalog_rows  # v1.00
        rows={r[0]:r for r in catalog_rows()}  # v1.00
        for key in ['Bild hier einfügen und nachfolgende verschieben','Dieses und alle nachfolgenden Bilder nach rechts','Die gewählte Bildposition ist nicht mehr verfügbar. Bitte erneut versuchen.']:  # v1.00
            self.assertTrue(all(rows[key][i] for i in range(7)))  # v1.00

    def test_fixed_icon_and_column_context_menus(self):  # v1.00
        client=Client(ui.page('/picture-slots-test'))  # v1.00
        try:  # v1.00
            view=TimelineView.__new__(TimelineView)  # v1.00
            view.ws=SimpleNamespace(persistent_controls_dict={})  # v1.00
            view.page=SimpleNamespace(pictures_of=Mock(return_value=[]))  # v1.00
            view.shapes_payload=Mock(return_value=[])  # v1.00
            with client:view.show_pictures(Pattern(channels=3,steps=[Step() for _ in range(4)]))  # v1.00
            icon=next(e for e in client.elements.values() if 'mll-timeline-add-picture' in e.classes)  # v1.00
            self.assertEqual(icon._style['left'],'157.0px')  # v1.00
            self.assertTrue(any(isinstance(e,ui.label) and e.text=='Bild einfügen' for e in icon.descendants()))  # v1.00
            slots=[e for e in client.elements.values() if 'timeline-picture-slot' in e.classes]  # v1.00
            self.assertEqual([e._style['left'] for e in slots],['312px','378px','444px','510px'])  # v1.00
            menu=next(e for e in slots[2].descendants() if isinstance(e,ui.context_menu))  # v1.00
            view.edit_picture=Mock()  # v1.00
            with client:view.populate_picture_slot_menu(menu,3,view.ws)  # v1.00
            item=next(e for e in menu.descendants() if isinstance(e,ui.menu_item))  # v1.00
            handler=next(e.handler for e in item._event_listeners.values() if e.type=='click')  # v1.00
            with client:handler(None)  # v1.00
            view.edit_picture.assert_called_once_with(column=3,shift_following=False,sheet=view.ws)  # v1.00
        finally:client.delete()  # v1.00
