# Datei-Version: 1.00 (2026-12-06) - test_timeline_host.py
# Name: test_timeline_host.py
# Path: test_timeline_host.py
# Version: 1.00
# Last Update: 2026-12-06
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-06 moosbewohner: Neue Host-Anbindung und Original-Demo prüfen.
import unittest  # v1.00
from unittest.mock import patch  # v1.00
from types import SimpleNamespace  # v1.00

class TimelineHostTests(unittest.TestCase):  # v1.00
    def test_studio_passes_shared_workbook_and_download_callback(self):  # v1.00
        from _web import web_timeline2,web_timeline  # v1.00
        ctrl,page,scale,download=object(),object(),lambda:1.0,object()  # v1.00
        with patch.object(web_timeline,'build',return_value='view') as build:  # v1.00
            self.assertEqual(web_timeline2.build(None,ctrl=ctrl,page=page,grid_scale=scale,offer_download=download),'view')  # v1.00
            build.assert_called_once_with(ctrl,page,scale,download)  # v1.00

    def test_original_direct_demo_remains_available(self):  # v1.00
        from _web import web_timeline2  # v1.00
        element=SimpleNamespace(props=lambda value:element,classes=lambda value:element,style=lambda value:element)  # v1.00
        ui=SimpleNamespace(element=lambda tag:element)  # v1.00
        web_timeline2.build(ui)  # v1.00
        self.assertEqual(web_timeline2.PAGE_URL,'/timeline2')  # v1.00
