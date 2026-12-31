# Datei-Version: 1.00 (2026-12-31) - app_install.py
# ----------------------------------------------------------------------------------------------
# Name:           app_install.py
# Path:           _web/main/app_install.py
# Version:        1.00
# Last Update:    2026-12-31
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-31  Neu (Version 7.28): Knopf und Menüeintrag "Als App installieren"
# ----------------------------------------------------------------------------------------------
"""Hauptseite, Bereich App: Knopf in der Kopfzeile und Eintrag im Menü Hilfe, mit denen der Anwender MobaLedLib Studio als App seines Browsers installiert.

Chrome und Edge zeigen dabei ihr eigenes Installationsfenster. Bietet der Browser das nicht oder noch nicht an, erscheint eine kurze Anleitung für diesen Browser.
Der Knopf steht nur dort, wo eine Installation möglich ist, und verschwindet in der App und nach der Installation (mll_js/app_install.js). Der Menüeintrag bleibt."""
import logging
import os

from nicegui import ui

from _web import web_app_install, web_toolbar
from _web.web_i18n import tr

logger = logging.getLogger("webmobaledlib")


class AppInstall:
    """Als App installieren. page: MainPage dieses Fensters."""

    def __init__(self, page):
        self.page = page

    def button(self):
        """Knopf für die Kopfzeile"""
        btn = ui.button(tr("Als App installieren"), icon="install_desktop", on_click=self.start).props("dense outline no-caps").classes("mll-app-btn")
        btn.tooltip(tr("MobaLedLib Studio als App einrichten: eigenes Fenster und eigenes Symbol auf diesem Rechner"))
        btn.on("mousedown", js_handler=web_toolbar.NO_FOCUS_JS)
        ui.on("mll_app_installed", self.installed)

    async def start(self):
        """Installationsfenster des Browsers öffnen, sonst die Anleitung"""
        if not await self.ask_browser():
            self.show_guide()

    async def ask_browser(self) -> bool:
        try:
            self.info = await self.page.client.run_javascript("return await window.mllAppInstall()", timeout=5)
        except TimeoutError:
            logger.warning("Als App installieren: der Browser antwortet nicht")
            self.info = {}
        return bool(self.info.get("prompt"))

    def show_guide(self):
        info = self.info
        waiting = info.get("secure") and not info.get("app") and not info.get("installed") and info.get("kind") in ("chrome", "edge")
        with self.page.client, ui.dialog() as dlg, ui.card().style("max-width:36em"):
            ui.label(tr("MobaLedLib Studio als App installieren")).classes("text-h6")
            ui.label(tr("Die App zeigt MobaLedLib Studio in einem eigenen Fenster und hat ein eigenes Symbol."))
            if waiting:
                ui.label(tr("Der Browser bietet die Installation erst nach etwa 30 Sekunden an. Dann erscheint hier der Knopf „Installieren“. Gleich geht es so:")).classes("mll-app-wait")
            for text in web_app_install.steps(info):
                ui.label(text)

            async def again():
                if await self.ask_browser():
                    dlg.close()

            def edge():
                try:
                    os.startfile("microsoft-edge:" + web_app_install.address())      # noqa: S606  fester Befehl, nur Windows
                    dlg.close()
                except OSError:
                    logger.warning("Edge nicht geöffnet", exc_info=True)
                    ui.notify(tr("Edge lässt sich nicht öffnen."), type="warning")

            def hide():
                self.page.client.run_javascript("window.mllAppHideButton()")
                dlg.close()

            with ui.row().classes("w-full justify-end"):
                if info.get("secure") and not info.get("app") and info.get("kind") not in ("ios", "android"):      # sonst gibt es keinen Knopf
                    ui.button(tr("Knopf ausblenden"), on_click=hide).props("flat no-caps").tooltip(tr("Im Menü „Hilfe“ bleibt die Funktion erreichbar."))
                ui.button(tr("Schließen"), on_click=dlg.close).props("flat no-caps")
                if web_app_install.edge_possible(info):
                    ui.button(tr("In Edge öffnen"), on_click=edge).props("no-caps color=primary")
                if waiting:
                    ui.button(tr("Installieren"), on_click=again).props("no-caps color=primary").classes("mll-app-ready")
        dlg.on("hide", dlg.delete)
        dlg.open()

    def installed(self, event):
        """Meldung des Browsers: Die App ist installiert"""
        logger.info("MobaLedLib Studio wurde als App installiert")
        text = tr("MobaLedLib Studio ist als App installiert.")
        if event.args == "localhost" and web_app_install.SERVER["port"] == web_app_install.APP_PORT:      # nur diese App findet web_start.find_browser_app
            text += " " + tr("Beim nächsten Start öffnet das Programm sie von selbst.")
        with self.page.client:
            ui.notify(text, type="positive", timeout=10000)
