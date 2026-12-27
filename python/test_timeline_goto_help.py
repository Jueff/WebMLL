# Datei-Version: 1.00 (2026-12-26) - test_timeline_goto_help.py
# Name: test_timeline_goto_help.py
# Path: test_timeline_goto_help.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Echte Goto-Auswahl mit Erklärungen, übersetzten Beschriftungen und unveränderten Schlüsseln prüfen.
import unittest  # v1.00
import json,re  # v1.00
from unittest.mock import Mock  # v1.00
from nicegui import ui,Client  # v1.00
from _web.timeline_editor import TimelineEditor,GOTOS,GOTO_HELP,GotoActivation  # v1.00
from _web.web_i18n import use_language,tr  # v1.00

class GotoHelpTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    @staticmethod  # v1.00
    def descriptions(field):  # v1.00
        template=field.slots['option'].template  # v1.00
        return json.loads(re.search(r'{{ (\[.*\])\[props.opt.value\] }}',template,re.S)[1])  # v1.00

    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/goto-help-test'))  # v1.00
        self.editor=TimelineEditor.__new__(TimelineEditor)  # v1.00
        self.editor.changed=lambda callback:callback  # v1.00
        self.editor.set_goto=Mock()  # v1.00

    async def asyncTearDown(self):  # v1.00
        self.client.delete()  # v1.00

    async def test_descriptions_are_localized_without_changing_keys(self):  # v1.00
        for language in range(7):  # v1.00
            with use_language(language),self.client:  # v1.00
                field=self.editor.goto_selector('Taster')  # v1.00
                self.assertEqual(list(field.options),list(GOTOS))  # v1.00
                self.assertEqual(field.value,'Taster')  # v1.00
                self.assertEqual(field._props[field.VALUE_PROP]['label'],tr('Taster'))  # v1.00
                self.assertNotIn('description',field._props[field.VALUE_PROP])  # v1.00
                descriptions=self.descriptions(field)  # v1.00
                field.update()  # v1.00: Ein normales NiceGUI-Update darf die Erklärungen nicht verlieren.
                self.assertEqual(self.descriptions(field),descriptions)  # v1.00
                for option,description,(key,mode) in zip(field._props['options'],descriptions,GOTOS.items()):  # v1.00
                    self.assertEqual(option['label'],tr('Keine Startpunkte' if mode==GotoActivation.NONE else key))  # v1.00
                    self.assertEqual(description,tr(GOTO_HELP[key]))  # v1.00
                    if language and mode!=GotoActivation.NONE:self.assertNotEqual(description,GOTO_HELP[key])  # v1.00

    async def test_selection_emits_original_key_in_other_languages(self):  # v1.00
        with use_language(1),self.client:  # v1.00
            field=self.editor.goto_selector('ohne (nur eine Sequenz)')  # v1.00
            for key in list(GOTOS)[1:]:  # v1.00
                field.set_value(key)  # v1.00
                self.editor.set_goto.assert_called_with(key)  # v1.00
                self.assertEqual(field.value,key)  # v1.00
                self.assertEqual(field._props[field.VALUE_PROP]['label'],tr(key))  # v1.00

    async def test_no_activation_has_name_and_explanation(self):  # v1.00
        with use_language(0),self.client:field=self.editor.goto_selector('ohne (nur eine Sequenz)')  # v1.00
        options=field._props['options']  # v1.00
        self.assertEqual(len(options),10)  # v1.00
        self.assertEqual(options[0]['label'],'Keine Startpunkte')  # v1.00
        self.assertEqual(self.descriptions(field)[0],'Führt die gesamte Timeline als einen Ablauf aus.')  # v1.00
        self.assertEqual(sum(bool(description) for description in self.descriptions(field)),10)  # v1.00


    async def test_names_are_explicitly_bold_and_explanations_normal(self):  # v1.00
        with use_language(0),self.client:field=self.editor.goto_selector('Zähler')  # v1.00
        template=field.slots['option'].template  # v1.00
        self.assertIn('<strong style="font-weight:700!important;text-transform:none!important">{{ props.opt.label }}</strong>',template)  # v1.00
        self.assertIn('<q-item-label style="font-weight:400!important">',template)  # v1.00
        self.assertEqual(field.options['Zähler'],'Zähler')  # v1.00
