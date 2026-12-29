# Datei-Version: 1.01 (2026-12-28) - M24_Mouse_Insert_Pos.py
# ----------------------------------------------------------------------------------------------
# Name:           M24_Mouse_Insert_Pos.py
# Path:           proggen/M24_Mouse_Insert_Pos.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Issue 460: nicht benutzte Funktionen gelöscht, es bleiben die Tastenwerte für den Import. Zeilen mit '# v1.01'
#   1.00  2026-12-24  Version 6.65 (Issue 241, Schritt C): Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
#
#         Write header
#
# * Version: 4.02
# * Author: Harold Linke
# * Date: January 7, 2021
# * Copyright: Harold Linke 2021
# *
# *
# * MobaLedCheckColors on Github: https://github.com/haroldlinke/MobaLedCheckColors
# *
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

#------------------------------------------------------------------------------
# CHANGELOG:
# 2020-12-23 v4.01 HL: - Inital Version converted by VB2PY based on MLL V3.1.0
# 2021-01-07 v4.02 HL: - Else:, ByRef check done, first PoC release


from vb2py.vbfunctions import *
from vb2py.vbdebug import *
from vb2py.vbconstants import *

import proggen.M02_Public as M02
import proggen.M02_global_variables as M02GV
import proggen.M03_Dialog as M03
import proggen.M06_Write_Header as M06
import proggen.M06_Write_Header_LED2Var as M06LED
import proggen.M06_Write_Header_Sound as M06Sound
import proggen.M06_Write_Header_SW as M06SW
import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M09_Language as M09
import proggen.M09_Select_Macro as M09SM
import proggen.M10_Par_Description as M10
import proggen.M20_PageEvents_a_Functions as M20
import proggen.M25_Columns as M25
import proggen.M27_Sheet_Icons as M27
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
import proggen.M31_Sound as M31
import proggen.M37_Inst_Libraries as M37
import proggen.M60_CheckColors as M60
import proggen.M70_Exp_Libraries as M70
import proggen.M80_Create_Multiplexer as M80


import mlpyproggen.Prog_Generator as PG

import ExcelAPI.XLA_Application as P01

from ExcelAPI.XLC_Excel_Consts import *

from vb2py.vbfunctions import *
from vb2py.vbdebug import *

from vb2py.vbfunctions import *
from vb2py.vbdebug import *

""" Example from
  - http://www.herber.de/forum/archiv/1124to1128/1126102_GetKeyState_Taste_abfragen.html
    http://www.herber.de/bbs/user/66853.xls
  - https://stackoverflow.com/questions/47271141/vba-get-cursor-position-as-cell-address
 https://stackoverflow.com/questions/20269844/api-timers-in-vba-how-to-make-safe
# VB2PY (CheckDirective) VB directive took path 1 on VBA7 And Win64
 Use LongLong and LongPtr
# VB2PY (CheckDirective) VB directive took path 1 on VBA7
 Create custom variable that holds two integers
 https://docs.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
--------------------------------
---------------------------------------
----------------------------------------------------
-------------------------------------------------------
--------------------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------
"""

#*HL __hTimer = LongPtr()
VK_SHIFT = 0x10
VK_CONTROL = 0x11
# VB2PY (UntranslatedCode) Option Explicit
# VB2PY (UntranslatedCode) Private Declare PtrSafe Function SetTimer Lib "user32" (ByVal hwnd As LongPtr, ByVal nIDEvent As LongPtr, ByVal uElapse As LongLong, ByVal lpTimerFunc As LongPtr) As LongLong
# VB2PY (UntranslatedCode) Private Declare PtrSafe Function KillTimer Lib "user32" (ByVal hwnd As LongPtr, ByVal nIDEvent As LongPtr) As LongLong
# VB2PY (UntranslatedCode) Public Declare PtrSafe Function GetAsyncKeyState Lib "user32" (ByVal vKey As Long) As Integer
# VB2PY (UntranslatedCode) Private Declare PtrSafe Function GetCursorPos Lib "user32" (lpPoint As POINTAPI) As Long
# VB2PY (UntranslatedCode) Private Declare PtrSafe Function SetCursorPos Lib "user32" (ByVal X As Long, ByVal Y As Long) As Long

