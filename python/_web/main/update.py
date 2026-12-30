# Datei-Version: 1.07 (2026-12-30) - update.py
# ----------------------------------------------------------------------------------------------
# Name:           update.py
# Path:           _web/main/update.py
# Version:        1.07
# Last Update:    2026-12-30
# Author:         Harold Linke, Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.07  2026-12-30  Issue 537: scheitert der Neustart nach dem Update, kommen die Knöpfe zurück. Zeilen mit '# v1.07'
#   1.06  2026-12-30  Issue 531 (2.5): Update anwenden fragt, wenn noch ein Vorgang läuft. Zeilen mit '# v1.06'
#   1.05  2026-12-30  Update Testversion nimmt auch Änderungs-ZIPs an: Texte, Name der eigenen Quelle. Zeilen mit '# v1.05'
#   1.04  2026-12-28  Issues 423 und 445: Neustart fragt nach, wenn noch ein Vorgang läuft. Zeilen mit '# v1.04'
#   1.03  2026-12-28  Issue 449: Hinweis zum gescheiterten Neustart in der eingestellten Sprache. Zeilen mit '# v1.03'
#   1.02  2026-12-27  Issue 356: Temp-Ordner der drei Logdateien ueber headless_tempdir, er wird beim Beenden geloescht. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.75 (Issue 234): update_lib_version (Version der MobaLedLib in der Kopfzeile) aus build_page() uebernommen
#   1.00  2026-12-25  Neu (Version 6.69, Issue 234): aus build_page() in webmobaledlib.py verschoben, Ablauf unveraendert
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich Update: neueste Version oder Testversion laden und einspielen, Programm neu starten, Protokoll anzeigen.

Zeilen mit '# vX.YY' nennen die Version von webmobaledlib.py, aus der sie stammen."""
import asyncio
import json  # v1.03
import logging
import os
import shutil
import tempfile
import time

from nicegui import run, ui

from _web import web_dialogs
from _web.main.quit import safe_shutdown
from _web.web_start import spawn_restart
try:
    from _web.web_i18n import tr
except Exception:                                      # noqa: BLE001  ohne die Datei laeuft die Oberflaeche deutsch weiter
    def tr(text, **values):
        return text.format(**values) if values else text

logger = logging.getLogger("webmobaledlib")

# v5.69: Abfrage mit Zeitlimit (Firefox: haengende Abfrage nach dem Ende des Servers), Hinweisfenster nach 90 s, falls der Neustart nicht klappt
RESTART_JS = ("(function(){var t0=Date.now(),down=false,v0=null,shown=false;"
              "function note(){if(shown){return;}shown=true;var d=document.createElement('div');"
              "d.style.cssText='position:fixed;left:0;top:0;right:0;bottom:0;z-index:99999;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center';"
              "var b=document.createElement('div');b.style.cssText='background:#fff;color:#000;padding:24px;max-width:520px;border-radius:6px;font-family:sans-serif;font-size:16px';"
              # "b.innerHTML='<p><b>Der automatische Neustart hat nicht geklappt.</b></p><p>Das Update ist installiert. Bitte MobaLedLib Studio von Hand beenden und neu starten. Danach diese Seite neu laden.</p>';"  # v1.03 (entfallen)
              # "var r=document.createElement('button');r.textContent='Seite neu laden';r.style.marginRight='12px';r.onclick=function(){location.reload();};"  # v1.03 (entfallen)
              # "var c=document.createElement('button');c.textContent='Schliessen';c.onclick=function(){d.remove();shown=false;t0=Date.now();};"  # v1.03 (entfallen)
              "var h=document.createElement('p');h.style.fontWeight='bold';h.textContent=__TITLE__;b.appendChild(h);"  # v1.03
              "var x=document.createElement('p');x.textContent=__TEXT__;b.appendChild(x);"  # v1.03
              "var r=document.createElement('button');r.textContent=__RELOAD__;r.style.marginRight='12px';r.onclick=function(){location.reload();};"  # v1.03
              "var c=document.createElement('button');c.textContent=__CLOSE__;c.onclick=function(){d.remove();shown=false;t0=Date.now();};"  # v1.03
              "b.appendChild(r);b.appendChild(c);d.appendChild(b);document.body.appendChild(d);}"
              "function poll(){var ac=new AbortController();var to=setTimeout(function(){ac.abort();},3000);"
              "fetch('/mll-version',{cache:'no-store',signal:ac.signal}).then(function(r){return r.text();})"
              ".then(function(x){clearTimeout(to);if(v0===null){v0=x;}if(down||x!==v0){location.reload();}})"
              ".catch(function(){clearTimeout(to);down=true;});"
              "if(Date.now()-t0>90000){note();}}"
              "setInterval(poll,2000);})();")  # v5.69


def restart_js():  # v1.03
    """RESTART_JS mit den Texten in der eingestellten Sprache"""  # v1.03
    result = RESTART_JS  # v1.03
    for name, text in (("__TITLE__", tr("Der automatische Neustart hat nicht geklappt.")),  # v1.03
                       ("__TEXT__", tr("Das Update ist installiert. Bitte MobaLedLib Studio von Hand beenden und neu starten. Danach diese Seite neu laden.")),  # v1.03
                       ("__RELOAD__", tr("Seite neu laden")), ("__CLOSE__", tr("Schließen"))):  # v1.03
        result = result.replace(name, json.dumps(text))  # v1.03
    return result  # v1.03


class Update:
    """Update, Neustart und Protokoll der Hauptseite eines Browserfensters. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    async def show_logfile(self):
        """Protokoll anzeigen: die letzten Zeilen der aktuellen Datei (reichen sie nicht, auch der Rest der vorigen, gedrehten Datei),
        mit Pfad und Groesse, zum Ende gescrollt. Aktualisieren liest neu, Herunterladen bietet die ganze Datei an."""
        LOG_INFO = self.page.log_info
        LOGFILE = LOG_INFO["file"]                                         # Datei im Datenordner (None bei --logfile stdout)
        max_lines = 1500

        def tail(path, n):
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    return fh.read().splitlines()[-n:]
            except OSError:
                return []

        def read_log():
            if not LOGFILE:
                return "Es wird keine Protokolldatei geschrieben (Start mit --logfile stdout).", ""
            lines = tail(LOGFILE, max_lines)
            if len(lines) < max_lines and os.path.exists(LOGFILE + ".1"):       # Datei gerade gedreht: Rest der vorigen Datei davor
                lines = tail(LOGFILE + ".1", max_lines - len(lines)) + lines
            size = os.path.getsize(LOGFILE) / 1024 if os.path.exists(LOGFILE) else 0
            head = tr('Datei: {LOGFILE}   ({size:.0f} KB, Stufe {stufe}). Angezeigt: die letzten {anzahl} Zeilen.', LOGFILE=LOGFILE, size=size, stufe=LOG_INFO['level'], anzahl=len(lines))  # v2.20
            return head, "\n".join(lines) if lines else "Die Protokolldatei ist leer oder nicht lesbar."

        with ui.dialog() as dlg, ui.card().classes("w-[1300px] max-w-full"):
            ui.label("Protokoll (letzte Zeilen)").classes("text-h6")
            info_label = ui.label("").classes("text-caption text-grey-8").style("word-break: break-all")
            area = ui.scroll_area().classes("w-full").style("height: 68vh; border: 1px solid #c8c8c8")
            with area:
                log_label = ui.label("").style("white-space: pre-wrap; word-break: break-word; font-family: monospace; "
                                               "font-size: 12px; line-height: 1.35; padding: 6px")

            def to_end():
                try:
                    area.scroll_to(percent=1.0)
                except Exception:                                   # noqa: BLE001  (aeltere NiceGUI-Version ohne scroll_to)
                    logger.debug("Protokoll nicht ans Ende gescrollt", exc_info=True)

            def refresh():
                head, body = read_log()
                info_label.set_text(head)
                log_label.set_text(body)
                ui.timer(0.3, to_end, once=True)                          # ans Ende: dort steht das Neueste

            def download():
                if LOGFILE and os.path.exists(LOGFILE):
                    self.page.offer_download(LOGFILE, os.path.basename(LOGFILE))
                else:
                    ui.notify("Es gibt keine Protokolldatei.", type="warning")

            def download_last3():  # v3.88: die letzten 3 Protokolldateien (.log, .log.1, .log.2) in einer ZIP, der Anwender muss sie nicht suchen
                import zipfile  # v1.02
                from headless import headless_tempdir  # v1.02
                files = [f for f in (LOGFILE, LOGFILE + ".1", LOGFILE + ".2") if LOGFILE and os.path.exists(f)]  # v3.88
                if not files:  # v3.88
                    ui.notify("Es gibt keine Protokolldatei.", type="warning")  # v3.88
                    return  # v3.88
                zip_path = os.path.join(headless_tempdir.new_folder("mll_log_"), "webmobaledlib_logs_%s.zip" % time.strftime("%Y-%m-%d_%H%M%S"))  # v1.02
                with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:  # v3.88
                    for f in files:  # v3.88
                        zf.write(f, os.path.basename(f))  # v3.88
                self.page.offer_download(zip_path, os.path.basename(zip_path))  # v3.88

            with ui.row().classes("justify-between items-center w-full"):
                with ui.row().classes("gap-2"):
                    ui.button("Aktualisieren", on_click=refresh).props("outline no-caps")
                    ui.button("Ganze Datei herunterladen", on_click=download).props("outline no-caps")
                    ui.button(tr("Die letzten 3 Logdateien herunterladen"), on_click=download_last3).props("outline no-caps")  # v3.88
                ui.button("Schließen", on_click=dlg.close).classes("mll-default mll-cancel")
        refresh()
        dlg.open()

    async def restart_program(self):
        """Sichern, beenden und neu starten. Dienst auf dem Pi: systemd startet das Programm von selbst neu (Restart=always). Sonst startet
        ein neuer Prozess, der auf das Ende dieses wartet. Der offene Browserreiter laedt sich neu, sobald das Programm wieder antwortet."""
        logger.info("Neustart: Sitzung wird gesichert (Prozess %s)", os.getpid())  # v5.69
        # if not self.page.quit.close_session(True):  # v6.68  # v1.04 (entfallen)
        if not await self.page.quit.may_interrupt():  # v1.04
            ui.notify("Das Programm wird nicht neu gestartet. Die Änderung gilt erst nach dem nächsten Start.", type="warning")  # v1.04
            return False  # v1.04: es läuft noch ein Vorgang, der Anwender wartet
        if not await self.page.quit.close_session(True):  # v6.68  # v1.04
            logger.error("Neustart abgebrochen: das Speichern der Sitzung ist fehlgeschlagen")  # v5.69
            ui.notify("Das Speichern ist fehlgeschlagen: kein Neustart. Bitte das Programm von Hand beenden und neu starten.", type="negative")
            # return  # v1.07 (entfallen)
            return False  # v1.07
        service = bool(os.environ.get("INVOCATION_ID"))
        if not service and not spawn_restart():
            ui.notify("Der Neustart ist fehlgeschlagen. Bitte das Programm von Hand starten.", type="negative", timeout=0, close_button="OK")
            # return  # v1.07 (entfallen)
            return False  # v1.07
        logger.info("Programm wird fuer das Update neu gestartet%s", " (Dienst: durch systemd)" if service else "")
        try:  # v5.69
            # ui.run_javascript(RESTART_JS)  # v1.03 (entfallen)
            ui.run_javascript(restart_js())  # v1.03
            logger.info("Neustart: Skript zum Neuladen der Seite gesendet")  # v5.69
        except Exception:                                  # noqa: BLE001  # v5.69
            logger.exception("Neustart: das Skript zum Neuladen der Seite konnte nicht gesendet werden")  # v5.69
        await asyncio.sleep(1.0)
        logger.info("Neustart: dieses Programm wird jetzt beendet (Prozess %s)", os.getpid())  # v5.69
        safe_shutdown(self.page.ctrl)  # v3.24  # v6.68

    async def run_update(self, test):  # v2.59
        """Hilfe -> Update webMobaLedLib: laedt das neueste Release, vergleicht jede Datei und ersetzt nur, was sich geaendert hat.
        test=True (Hilfe -> Update Testversion): nach Rueckfrage das NEUESTE Release auf GitHub, Pre-Release oder normal (wu.newest_release)."""
        from _web import web_update as wu
        shared = {"done": 0, "total": 0, "text": ""}
        work = {"tmp": None, "release": None, "plan": None, "source": None}  # v2.59
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[860px] max-w-full"):
            ui.label(tr("Update Testversion MobaLedLib Studio") if test else "Update MobaLedLib Studio").classes("text-h6")  # v2.59  # v5.09
            ui.label(tr('Installiert: Version {VERSION}', VERSION=self.page.version)).classes("text-caption text-grey-8")  # v2.16
            status = ui.label("").style("white-space: pre-line")
            bar = ui.linear_progress(value=0, show_value=False).classes("w-full")
            listing = ui.scroll_area().classes("w-full").style("height: 0")
            note = ui.label("").classes("text-caption text-grey-8").style("white-space: pre-line; word-break: break-word")
            buttons = ui.row().classes("justify-end w-full gap-2")

            def tick():                                       # Fortschritt aus dem Hintergrund-Thread
                if shared["total"]:
                    bar.set_value(min(1.0, shared["done"] / shared["total"]))
                if shared["text"]:
                    note.set_text(shared["text"])

            ui.timer(0.3, tick)

        def set_buttons(*items):
            buttons.clear()
            with buttons:
                for label, handler, props, classes in items:
                    btn = ui.button(label, on_click=handler).props(props)
                    if classes:
                        btn.classes(classes)

        def close_update():
            if work["tmp"]:
                shutil.rmtree(work["tmp"], ignore_errors=True)
            try:
                dlg.close()
                web_dialogs.safe_delete(dlg)
            except Exception:                                  # noqa: BLE001
                logger.debug("Update-Dialog nicht geschlossen", exc_info=True)

        def finish(message, *, error=False):
            bar.props(remove="indeterminate")
            bar.set_value(0)
            status.set_text(message)
            status.style("color: #c62828" if error else "")
            set_buttons(("Schließen", close_update, "color=primary", "mll-default mll-cancel"))

        async def do_apply(allow_downgrade=False, allow_many_delete=False):  # v2.65
            if not await self.page.quit.may_interrupt():  # v1.06
                return  # v1.06
            release, plan = work["release"], work["plan"]
            set_buttons()
            status.set_text("Die Tabellen werden gesichert und die Dateien ersetzt ...")
            shared.update(done=0, total=plan.count, text="")

            def progress(done, total, relpath):
                shared.update(done=done, total=total, text=relpath)

            try:
                await run.io_bound(self.page.saving.save_now)                    # Tabellen sichern, bevor etwas veraendert wird  # v6.68
                result = await run.io_bound(wu.apply, self.page.here, release, plan, progress, allow_downgrade, allow_many_delete)  # v2.65
            except wu.UpdateError as ex:
                finish(str(ex), error=True)
                return
            except Exception as ex:                              # noqa: BLE001
                logger.exception("Update fehlgeschlagen")
                finish(tr('Das Update ist fehlgeschlagen: {ex}', ex=ex), error=True)  # v2.20
                return
            lines = [tr('Fertig: {geschrieben} Dateien geschrieben, {geloescht} gelöscht.', geschrieben=len(result.written), geloescht=len(result.deleted))]  # v2.20
            if result.backup:
                lines.append(tr('Gesichert (zum Zurückholen): {sicherung}', sicherung=result.backup))  # v2.20
            if plan.requirements_changed:
                status.set_text("Die Python-Pakete werden aktualisiert (das kann einige Minuten dauern) ...")
                shared.update(done=0, total=0, text="")
                bar.props("indeterminate")
                ok, out = await run.io_bound(wu.pip_install, self.page.here)
                bar.props(remove="indeterminate")
                lines.append("Python-Pakete aktualisiert." if ok else tr('ACHTUNG: Die Python-Pakete konnten nicht aktualisiert werden:\n') + out)  # v2.20
            if result.failed:
                lines.append(tr('Nicht ersetzt (meist von einem anderen Programm gesperrt):\n') + "\n".join(f"  {p}: {m}" for p, m in result.failed[:15]))  # v2.20
            if plan.pi_changed and os.environ.get("INVOCATION_ID"):
                lines.append("Dateien im Ordner pi haben sich geändert. Bitte auf dem Raspberry Pi einmal ausführen:\n"
                             "  sudo bash ~/mobaledlib/python/pi/install_pi.sh --no-check")
            lines.append("\nDas Programm muss neu gestartet werden, damit die neue Version läuft.")
            bar.set_value(1.0)
            status.set_text("\n".join(lines))
            note.set_text("")
            set_buttons(("Später", close_update, "flat", "mll-cancel"), ("Neu starten", do_restart, "color=primary", "mll-default"))

        async def do_apply_downgrade():  # v2.07
            await do_apply(True, work["plan"].many_deletes)     # der Anwender hat die ältere Version ausdrücklich bestätigt (und, wenn der Plan viele Dateien löscht, auch das: die Anzeige nennt es)  # v2.65

        async def do_apply_many_delete():  # v2.65
            await do_apply(False, True)                        # der Anwender hat ausdrücklich bestätigt, dass so viele Dateien gelöscht werden sollen  # v2.65

        async def do_restart():
            set_buttons()
            status.set_text("Das Programm wird neu gestartet. Diese Seite lädt sich selbst neu, sobald es wieder läuft (kann bis zu einer Minute dauern) ...")
            bar.props("indeterminate")
            # await self.restart_program()  # v1.04 (entfallen)
            if await self.restart_program() is False:  # v1.04
                status.set_text(tr("Das Programm muss neu gestartet werden, damit die neue Version läuft."))  # v1.04
                bar.props(remove="indeterminate")  # v1.04
                set_buttons(("Später", close_update, "flat", "mll-cancel"), ("Neu starten", do_restart, "color=primary", "mll-default"))  # v1.04

        async def choose_release(releases, github_error=""):  # v3.04
            """Hilfe -> Update Testversion: Auswahl der Version aus den Releases auf GitHub, eines eigenen Links zu einer ZIP-Datei oder einer ZIP-Datei auf diesem Rechner (v3.95).
            Rueckgabe: der gewaehlte Eintrag (bei eigener Quelle mit custom=True) oder None (Abbrechen)."""  # v3.04
            choices = wu.release_choices(releases, self.page.version) if releases else []  # v3.04
            bar.props(remove="indeterminate")  # v3.04
            bar.set_value(0)  # v3.04
            text = tr("Welche Version soll geladen werden?\nDie neueste Version ist vorgewählt. Eine ältere Version ist ein Rücksprung; dazu werden Sie vor dem Ersetzen noch einmal gefragt.")  # v3.95
            if github_error:  # v3.95
                text = tr("GitHub ist nicht erreichbar: {fehler}", fehler=github_error) + "\n" + tr("Sie können einen eigenen Link oder eine ZIP-Datei auf diesem Rechner angeben.")  # v3.95
            status.set_text(text)  # v3.95
            listing.clear()  # v3.04
            listing.style("height: 215px")  # v3.95
            options = {str(i): ch["label"] for i, ch in enumerate(choices)}  # v3.95
            options["url"] = tr("Eigener Link zu einer ZIP-Datei …")  # v3.95
            options["file"] = tr("ZIP-Datei auf diesem Rechner auswählen …")  # v3.95
            decision = asyncio.get_running_loop().create_future()  # v3.04
            with listing:  # v3.04
                picker = ui.select(options, value="0" if choices else "url", label=tr("Version")).props("outlined dense").classes("w-full")  # v3.95
                url_input = ui.input(label=tr("Adresse der ZIP-Datei (https://…)")).props("outlined dense clearable").classes("w-full")  # v3.95
                url_input.bind_visibility_from(picker, "value", backward=lambda v: v == "url")  # v3.95

                async def on_zip(e):  # v3.95
                    try:  # v3.95
                        name, data = await web_dialogs._read_upload(e)  # v3.95
                        data = bytes(data) if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8")  # v3.95
                        await run.io_bound(wu.save_upload, data, zip_path_of_update())  # v3.95
                    except wu.UpdateError as ex:  # v3.95
                        ui.notify(str(ex), type="negative")  # v3.95
                        return  # v3.95
                    if not decision.done():  # v3.95
                        decision.set_result({"custom": True, "file": True, "tag": name, "name": name, "prerelease": False, "date": "", "url": ""})  # v3.95
                upload = ui.upload(on_upload=on_zip, auto_upload=True, max_files=1, label=tr("ZIP-Datei hierher ziehen oder zum Auswählen klicken")).classes("w-full").props('accept=".zip"')  # v3.95
                upload.bind_visibility_from(picker, "value", backward=lambda v: v == "file")  # v3.95
                # ui.label(tr("Eine eigene Quelle wird wie webmobaledlib.zip behandelt und muss dasselbe Format und denselben Inhalt haben (Ordner python, Prüfliste). Installieren Sie nur ZIP-Dateien aus Quellen, denen Sie vertrauen.")).classes("text-caption text-grey-8")  # v3.95  # v1.05 (entfallen)
                ui.label(tr("Möglich sind ein vollständiges Release (webmobaledlib.zip) oder eine Änderungs-ZIP, die zur installierten Version passt (Aenderungen_seit_Stand_…zip). Installieren Sie nur ZIP-Dateien aus Quellen, denen Sie vertrauen.")).classes("text-caption text-grey-8")  # v1.05

            def load_selected():  # v3.95
                if decision.done():  # v3.95
                    return  # v3.95
                if picker.value == "file":  # v3.95
                    ui.notify(tr("Bitte die ZIP-Datei oben auswählen."), type="warning")  # v3.95
                elif picker.value == "url":  # v3.95
                    try:  # v3.95
                        url = wu.check_custom_url(url_input.value)  # v3.95
                    except wu.UpdateError as ex:  # v3.95
                        ui.notify(str(ex), type="negative")  # v3.95
                        return  # v3.95
                    decision.set_result({"custom": True, "file": False, "tag": url, "name": url, "prerelease": False, "date": "", "url": url})  # v3.95
                else:  # v3.95
                    decision.set_result(choices[int(picker.value)]["entry"])  # v3.95

            set_buttons((tr("Abbrechen"), lambda: decision.done() or decision.set_result(None), "flat", "mll-cancel"),  # v3.04
                        (tr("Version laden"), load_selected, "color=primary", "mll-default"))  # v3.95
            chosen = await decision  # v3.04
            listing.clear()  # v3.04
            listing.style("height: 0")  # v3.04
            set_buttons()  # v3.04
            bar.props("indeterminate")  # v3.04
            return chosen  # v3.04

        def zip_path_of_update():  # v3.95
            """Ort der ZIP-Datei im Arbeitsordner des Updates (Download oder ausgewaehlte Datei)"""  # v3.95
            if not work["tmp"]:  # v3.95
                work["tmp"] = tempfile.mkdtemp(prefix="mll_update_")  # v3.95
            return os.path.join(work["tmp"], "webmobaledlib.zip")  # v3.95

        async def check():
            set_buttons()
            bar.props("indeterminate")
            status.set_text("Suche nach der neuesten Version ...")
            try:
                reason = wu.blocked_reason(self.page.here)
                if reason:
                    finish(reason, error=True)
                    return
                zip_path = zip_path_of_update()  # v3.95: legt den Arbeitsordner an; eine ausgewaehlte ZIP-Datei wird dort abgelegt

                def download_progress(done, total):
                    shared.update(done=done, total=total, text=f"Geladen: {done // 1024} KB" + (tr(' von {kb} KB', kb=total // 1024) if total else ""))  # v2.20

                if test:  # v2.59
                    status.set_text(tr("Suche nach den Testversionen ..."))  # v3.04
                    releases, github_error = [], ""  # v3.95
                    try:  # v3.95
                        releases = await run.io_bound(wu.available_releases)                      # die letzten Releases auf GitHub (Pre-Release oder normal)  # v3.04
                    except wu.UpdateError as ex:  # v3.95: ohne GitHub bleiben eigener Link und ZIP-Datei vom Rechner
                        github_error = str(ex)  # v3.95
                    work["source"] = await choose_release(releases, github_error)           # der Tester sucht die Version aus (die neueste ist vorgewaehlt) oder gibt eine eigene Quelle an  # v3.95
                    if work["source"] is None:                                              # Abbrechen  # v3.04
                        close_update()  # v3.04
                        return  # v3.04
                    url = work["source"]["url"]  # v2.59
                else:  # v2.59
                    url = wu.update_url()  # v2.59
                if not (work["source"] and work["source"].get("file")):  # v3.95: eine ausgewaehlte ZIP-Datei liegt schon im Arbeitsordner
                    await run.io_bound(wu.download, url, zip_path, download_progress)  # v2.59
                shared.update(done=0, total=0, text="")
                status.set_text("Die Dateien werden mit dem installierten Stand verglichen ...")
                # work["release"], work["plan"] = await run.io_bound(wu.prepare, zip_path, self.page.here, self.page.version)  # v1.05 (entfallen)
                custom_name = work["source"]["tag"] if work["source"] and work["source"].get("custom") else ""  # v1.05
                work["release"], work["plan"] = await run.io_bound(wu.prepare, zip_path, self.page.here, self.page.version, custom_name)  # v1.05
            except wu.UpdateError as ex:
                finish(str(ex), error=True)
                return
            except Exception as ex:                              # noqa: BLE001
                logger.exception("Update: Pruefung fehlgeschlagen")
                finish(tr('Die Prüfung ist fehlgeschlagen: {ex}', ex=ex), error=True)  # v2.20
                return
            plan = work["plan"]
            bar.props(remove="indeterminate")
            bar.set_value(0)
            if plan.empty:
                finish(tr('Sie haben bereits die aktuelle Version ({neue_version}). Es ist keine Datei zu ersetzen.', neue_version=plan.version_new))  # v2.20
                return
            head = (tr('Neue Version: {neue_version}   (installiert: {VERSION})\n{neu} neue und {geaendert} geänderte Dateien werden geschrieben, {anzahl} Dateien werden gelöscht, {same} Dateien sind unverändert und werden nicht angefasst.', neue_version=plan.version_new, VERSION=self.page.version, neu=len(plan.new), geaendert=len(plan.changed), anzahl=len(plan.delete), same=plan.same))  # v2.20
            if plan.downgrade:  # v2.07
                head = (tr('ACHTUNG: Dieses ZIP hat eine ÄLTERE Version als die installierte!\n') + head +  # v2.20
                        tr('\nEin Rücksprung auf eine ältere Version ist nur sinnvoll, wenn Sie ihn wollen (zum Beispiel nach einem Fehler in der neuen Version). Wurde versehentlich ein altes ZIP bereitgestellt: Abbrechen.'))  # v2.20
            if work["source"]:  # v2.59
                src = work["source"]  # v2.59
                if src.get("custom"):  # v3.95
                    head = tr("Eigene Quelle: {quelle}", quelle=src["tag"]) + "\n" + head  # v3.95
                else:  # v3.95
                    head = tr('Testversion: {tag} ({art}, veröffentlicht am {datum})', tag=src["tag"] or src["name"], art=tr("Pre-Release") if src["prerelease"] else tr("Release"), datum=src["date"]) + "\n" + head  # v2.59
            status.set_text(head)
            status.style("color: #c62828; font-weight: 600" if (plan.downgrade or plan.many_deletes) else "")  # v2.65
            listing.style("height: 260px; border: 1px solid #c8c8c8")
            with listing:
                ui.label("\n".join(wu.describe(plan))).style("white-space: pre; font-family: monospace; font-size: 12px; padding: 6px")
            notes = []
            if plan.local_modified:
                notes.append(tr('Von Ihnen veränderte Dateien werden ersetzt (die alte Fassung wird vorher gesichert): ') + ", ".join(plan.local_modified[:6]))  # v2.20
            if plan.first_update:
                notes.append("Erstes Update dieser Installation: Dateien, die im neuen Release fehlen, werden diesmal nicht gelöscht.")
            if plan.ignored:
                notes.append(tr('Persönliche Dateien im ZIP werden ignoriert: ') + ", ".join(plan.ignored))  # v2.20
            notes.append("Vor dem Ersetzen werden die Tabellen gesichert. Konfiguration, Passwort und Protokolle bleiben unverändert.")
            # if work["source"] and work["source"].get("custom"):  # v3.95  # v1.05 (entfallen)
            if work["release"].patch_base:  # v1.05
                notes.append(tr("Das ist eine Änderungs-ZIP: Sie enthält nur die Dateien, die sich seit Version {basis} geändert haben. Sie passt zur installierten Version.", basis=work["release"].patch_base))  # v1.05
            elif work["source"] and work["source"].get("custom"):  # v3.95  # v1.05
                notes.append(tr("Die ZIP-Datei stammt aus einer Quelle, die Sie angegeben haben. Sie wird wie webmobaledlib.zip behandelt. Die Prüfliste und die Prüfsummen werden geprüft."))  # v3.95
            elif work["source"]:  # v2.59
                notes.append(tr('Das ist eine Testversion und kann Fehler enthalten. Das normale Update (Hilfe → Update MobaLedLib Studio …) lädt nur das letzte fertige Release.'))  # v2.59  # v5.09
            if plan.many_deletes:                              # mehr als 20 Dateien werden gelöscht: nachfragen statt abbrechen (zum Beispiel viele nicht mehr benutzte Symbole)  # v2.65
                notes.insert(0, tr("Achtung: Das Update löscht {anzahl} Dateien (mehr als {grenze}). Das ist richtig, wenn sie in der neuen Version nicht mehr gebraucht werden (zum Beispiel nicht mehr benutzte Symbole). Sie werden vorher im Datenordner gesichert. Zum Beispiel: ", anzahl=len(plan.delete), grenze=wu.MAX_DELETE) + ", ".join(plan.delete[:6]) + (" ..." if len(plan.delete) > 6 else ""))  # v2.65
            note.set_text("\n".join(notes))
            if plan.downgrade:  # v2.07
                set_buttons(("Abbrechen", close_update, "color=primary", "mll-default mll-cancel"), (tr('Trotzdem auf Version {neue_version} zurückgehen', neue_version=plan.version_new), do_apply_downgrade, "outline color=negative", ""))  # v2.20
            else:  # v2.07
                if plan.many_deletes:                          # die Rückfrage: Abbrechen ist die Vorgabe, das Löschen verlangt einen eigenen Knopf  # v2.65
                    set_buttons(("Abbrechen", close_update, "color=primary", "mll-default mll-cancel"), (tr("Ja, {anzahl} Dateien löschen und aktualisieren", anzahl=len(plan.delete)), do_apply_many_delete, "outline color=negative", ""))  # v2.65
                else:  # v2.65
                    set_buttons(("Abbrechen", close_update, "flat", "mll-cancel"), ("Aktualisieren", do_apply, "color=primary", "mll-default"))  # v2.65

        def ask_test():  # v2.59
            status.set_text(tr("Wollen Sie wirklich eine Testversion installieren?\n\nEine Testversion (eine Version von GitHub, die Sie gleich auswählen, auch ein Pre-Release) ist nicht fertig geprüft und kann Fehler enthalten. Vor dem Ersetzen werden die Tabellen gesichert, und bei einem Abbruch geht das Programm selbst zurück."))  # v2.59
            set_buttons((tr("Abbrechen"), close_update, "color=primary", "mll-default mll-cancel"), (tr("Testversion suchen"), check, "flat", ""))  # v2.59

        dlg.open()
        if test:  # v2.59
            ask_test()                                          # erst fragen, dann suchen  # v2.59
        else:  # v2.59
            await check()  # v2.59

    async def update_program(self):  # v2.59
        """Hilfe -> Update webMobaLedLib (das letzte fertige Release)"""  # v2.59
        await self.run_update(False)  # v2.59

    async def update_test_program(self):  # v2.59
        """Hilfe -> Update Testversion: das neueste Release, auch ein Pre-Release, nach Rueckfrage"""  # v2.59
        await self.run_update(True)  # v2.59

    def update_lib_version(self):  # v2.01
        try:  # v2.01
            import proggen.M37_Inst_Libraries as M37_ver  # v2.01
            ver = str(M37_ver.Get_Lib_Version("MobaLedLib")).strip()  # v2.01
        except Exception:                                  # noqa: BLE001  # v2.01
            ver = ""  # v2.01
        text = ("Ver." + ver) if ver else ""  # v2.01
        try:  # v3.78: mit PlatformIO ist die Version der Bibliothek im Arduino Ordner nicht massgebend (PlatformIO nimmt die eigene Kopie) -> ausblenden
            import proggen.M28_Diverse as M28_pio  # v3.78
            if M28_pio.Is_PlatformIO():  # v3.78
                text = ""  # v3.78
        except Exception:                                  # noqa: BLE001  # v3.78
            logger.debug("Is_PlatformIO nicht ermittelbar", exc_info=True)  # v3.78
        if self.page.lib_version_label.text != text:  # v2.01
            self.page.lib_version_label.set_text(text)  # v2.01
        self.page.lib_version_label.set_visibility(bool(text))  # v3.78
