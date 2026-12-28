# Datei-Version: 1.00 (2026-12-26) - web_busy.py
# Name: web_busy.py
# Path: _web/web_busy.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Gemeinsame, clientbezogene Bitte-warten-Anzeige mit verschachtelbaren Vorgängen und sicherem Aufräumen.
import asyncio  # v1.00
from contextlib import asynccontextmanager  # v1.00
from functools import wraps  # v1.00
import inspect  # v1.00
from types import SimpleNamespace  # v1.00
from nicegui import ui,Client,background_tasks  # v1.00
from _web.web_i18n import tr  # v1.00
from _web import web_dialogs  # v1.00

@asynccontextmanager  # v1.00
async def busy(owner):  # v1.00
    client=getattr(owner,'client',None) or getattr(getattr(owner,'root',None),'client',None)  # v1.00
    if not isinstance(client,Client):  # v1.00
        yield  # v1.00: Dieselben Dienste bleiben ohne Browser verwendbar; keinen fremden Client erzeugen.
        return  # v1.00
    state=getattr(client,'_mll_busy_state',None)  # v1.00
    if not isinstance(state,SimpleNamespace):  # v1.00
        state=SimpleNamespace(depth=0,notice=None,watch=None)  # v1.00
        client._mll_busy_state=state  # v1.00
    if state.depth==0:  # v1.00
        with client:state.notice=ui.notification(tr('Bitte warten …'),spinner=True,timeout=None,close_button=False,position='center')  # v1.00
        async def watch():  # v1.00
            while True:  # v1.00
                await asyncio.sleep(0.05)  # v1.00
                asking=web_dialogs.dialogs_waiting()>0  # v1.00
                if asking and state.notice is not None:  # v1.00
                    state.notice.dismiss()  # v1.00
                    state.notice=None  # v1.00
                elif not asking and state.notice is None:  # v1.00
                    with client:state.notice=ui.notification(tr('Bitte warten …'),spinner=True,timeout=None,close_button=False,position='center')  # v1.00
        state.watch=background_tasks.create(watch(),name='Editor-Ladeanzeige')  # v1.00
    state.depth+=1  # v1.00
    try:  # v1.00
        await asyncio.sleep(0.03)  # v1.00: Websocket und Browser dürfen die Anzeige vor synchronem UI-Aufbau zeichnen.
        yield  # v1.00
        await asyncio.sleep(0)  # v1.00: Bereits geplante Tabellen-/Ergebnisaktualisierungen noch ausführen.
    finally:  # v1.00
        state.depth-=1  # v1.00
        if state.depth==0:  # v1.00
            state.watch.cancel()  # v1.00
            state.watch=None  # v1.00
            notice,state.notice=state.notice,None  # v1.00
            if notice is not None:  # v1.00
                try:notice.dismiss()  # v1.00
                except RuntimeError:pass  # v1.00: Der Client kann während des Vorgangs geschlossen worden sein.

def busy_action(owner,callback):  # v1.00
    @wraps(callback)  # v1.00
    async def perform(*args,**kwargs):  # v1.00
        async with busy(owner):  # v1.00
            result=callback(*args,**kwargs)  # v1.00
            return await result if inspect.isawaitable(result) else result  # v1.00
    return perform  # v1.00
