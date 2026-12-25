# Datei-Version: 1.00 (2026-12-24) - D00_Forms.py
# ----------------------------------------------------------------------------------------------
# Name:           D00_Forms.py
# Path:           pattgen/D00_Forms.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Version 6.65 (Issue 241, Schritt C): init_UserForms legt die Fenster aus _web/forms/ an
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         Write header
#
# * Version: 1.21
# * Author: Harold Linke
# * Date: January 1st, 2020
# * Copyright: Harold Linke 2020
# *
# *
# * MobaLedCheckColors on Github: https://github.com/haroldlinke/MobaLedCheckColors
# *
# *
# * History of Change
# * V1.00 10.03.2020 - Harold Linke - first release
# *  
# * https://github.com/Hardi-St/MobaLedLib
# *
# * MobaLedCheckColors is free software: you can redistribute it and/or modify
# * it under the terms of the GNU General Public License as published by
# * the Free Software Foundation, either version 3 of the License, or
# * (at your option) any later version.
# *
# * MobaLedCheckColors is distributed in the hope that it will be useful,
# * but WITHOUT ANY WARRANTY; without even the implied warranty of
# * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# * GNU General Public License for more details.
# *
# * You should have received a copy of the GNU General Public License
# * along with this program.  if not, see <http://www.gnu.org/licenses/>.
# *
# *
# ***************************************************************************
import logging

import mlpyproggen.Pattern_Generator as PG
import _web.forms.pattern_select
import _web.forms.status_msg

logger = logging.getLogger(__name__)


class MissingForm:
    """Fenster des Excel-Programms, das es im MobaLedLib Studio nicht gibt: Aufrufe werden protokolliert und liefern None."""

    def __init__(self, name):
        self._name = name

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)

        def _call(*args, **kwargs):
            logger.info("Timeline Editor: Fenster %s.%s%r gibt es im Web nicht", self._name, name, args)
        return _call


#***************************
#* UserForms
#***************************

StatusMsg_UserForm = None
Select_from_Sheet_Form = None
Select_GotoNr_Form = MissingForm("Select_GotoNr_Form")
MainMenu_Form = MissingForm("MainMenu_Form")
Examples_UserForm = MissingForm("Examples_UserForm")

def init_UserForms():
    global StatusMsg_UserForm, Select_from_Sheet_Form

    StatusMsg_UserForm = _web.forms.status_msg.CStatusMsg_UserForm(PG.global_controller)
    Select_from_Sheet_Form = _web.forms.pattern_select.CSelect_from_Sheet_Form()
