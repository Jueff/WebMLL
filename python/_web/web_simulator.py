# Datei-Version: 1.02 (2026-12-13) - web_simulator.py
# ----------------------------------------------------------------------------------------------
# Name:           web_simulator.py
# Path:           _web/web_simulator.py
# Version:        1.02
# Last Update:    2026-12-13
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-13  Karte mit Touch- und Stiftbedienung: Pointer-Events statt Maus-Ereignisse, touch-action none (iPad, iPhone verschieben die Karte)
#   1.01  2026-12-13  Simulator: Extensions, Cache, Compiler-Anbindung (Pull Request, siehe Beschreibung)
#   1.00  2026-11-15  Neu: Anzeige des LED-Simulators im Browser (Linux; unter Windows zeichnet die DLL ein eigenes Fenster)
# ----------------------------------------------------------------------------------------------
"""LED-Simulator im Browser.

Die Simulation selbst liegt in libMobaLedLibWrapper.so (simulator_linux/, ohne Fenster). Dieses Modul zeichnet die LED-Farben in ein schwebendes
Feld der Seite: Ein Zeitgeber (alle 100 ms) holt ueber M39_Simulator.sim_frame() die Farben und schickt sie an ein Canvas. Das Feld erscheint,
wenn der Simulator geoeffnet ist (Simulator-Option 1 bis 3 oder Zum Arduino schicken), und verschwindet, wenn er geschlossen wird.
Aufruf in build_page: web_simulator.attach()."""
import json
import logging
import os
import platform

from nicegui import ui

# v1.01: Testansicht zum Pruefen der Karte ohne Simulator-Fenster (nur mit Umgebungsvariable MLL_SIM_TESTVIEW=1)
TEST_VIEW = os.environ.get("MLL_SIM_TESTVIEW") == "1"


def _test_frame(count, t):  # v1.01: Testmuster, drei Kanaele je LED
    out = []
    for i in range(count):
        out += [(i * 7 + t) % 256, (i * 3 + 2 * t) % 256, (255 - i * 5 + t) % 256]
    return out

logger = logging.getLogger(__name__)

JS = """
<script>
window.mllSimDraw = function (id, d) {
  var c = document.getElementById(id); if (!c) return;
  var size = d.size, sp = 2, b = 8;
  var w = d.x * (size + sp) + b * 2, h = d.y * (size + sp) + b * 2;
  if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  if (!c.dataset.dbl) {  // v1.02: Doppelklick schaltet zwischen RGB-Led (kombiniert) und drei Einzel-Leds R/G/B
    c.dataset.dbl = '1';
    c.addEventListener('dblclick', function () { c.dataset.single = c.dataset.single === '1' ? '0' : '1'; });
  }
  var g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
  function cc(v) { return v === 0 ? 0 : Math.round(80 + v * 175 / 255); }
  for (var y = 0; y < d.y; y++) {
    for (var x = 0; x < d.x; x++) {
      var xx = (d.snake && (y % 2 === 1)) ? d.x - x - 1 : x;
      var idx = d.offset + y * d.x + xx; if (idx * 3 + 2 >= d.rgb.length) continue;
      var px = b + x * (size + sp) + size / 2, py = b + y * (size + sp) + size / 2;
      if (c.dataset.single === '1') {  // drei Einzel-Leds: R, G, B nebeneinander
        for (var k = 0; k < 3; k++) {  // auf einem Kreis, je 120 Grad: R oben, G unten rechts, B unten links
          var ang = (-90 + k * 120) * Math.PI / 180, rc = size / 4;
          var sx = px + rc * Math.cos(ang), sy = py + rc * Math.sin(ang), v = cc(d.rgb[idx * 3 + k]);
          g.beginPath(); g.arc(sx, sy, size / 6, 0, 6.2832);
          g.fillStyle = 'rgb(' + (k === 0 ? v : 0) + ',' + (k === 1 ? v : 0) + ',' + (k === 2 ? v : 0) + ')';
          g.fill(); g.strokeStyle = '#404040'; g.lineWidth = 1; g.stroke();
        }
      } else {
        g.beginPath(); g.arc(px, py, size / 2, 0, 6.2832);
        g.fillStyle = 'rgb(' + cc(d.rgb[idx * 3]) + ',' + cc(d.rgb[idx * 3 + 1]) + ',' + cc(d.rgb[idx * 3 + 2]) + ')';
        g.fill(); g.strokeStyle = '#404040'; g.lineWidth = 1; g.stroke();
      }
      if (d.numbers) { g.fillStyle = '#a0a0a0'; g.font = '9px sans-serif'; g.fillText(String(idx), px - size / 2 + 2, py + size / 2 - 2); }
    }
  }
};
window.mllSimMakeDraggable = function (id) {
  const el = document.getElementById(id);
  if (!el || el.dataset.drag === "1") return;
  el.dataset.drag = "1";
  const handle = el.querySelector(".mll-sim-handle") || el;
  handle.style.cursor = "move";
  let geo = null, down = false, sx = 0, sy = 0, ox = 0, oy = 0, applying = false;
  function applyGeo() {
    if (!geo) return;
    applying = true;
    el.style.width = "auto";  // v1.02: die Breite folgt dem Inhalt (Pixelgroesse); eine festgehaltene Breite lief bei groesseren Pixeln aus dem Hintergrund
    el.style.left = geo.left + "px";
    el.style.top = geo.top + "px";
    el.style.right = "auto";
    el.style.bottom = "auto";
    applying = false;
  }
  // NiceGUI setzt den Stil der Karte neu (zum Beispiel bei einer Checkbox): dann die gemerkte Lage sofort wieder anlegen
  new MutationObserver(function () {
    if (applying || !geo) return;
    if (el.style.right !== "auto" || el.style.bottom !== "auto" || el.style.left !== geo.left + "px") applyGeo();
  }).observe(el, { attributes: true, attributeFilter: ["style"] });
  function save() { try { localStorage.setItem("mllSimPos", JSON.stringify(geo)); } catch (err) { } }
  // gespeicherte Lage nach dem ersten Zeichnen anwenden (dann hat die Karte ihre Breite), im sichtbaren Bereich halten
  setTimeout(function () {
    try {
      const p = JSON.parse(localStorage.getItem("mllSimPos") || "null");
      if (p && isFinite(p.left) && isFinite(p.top)) {
        geo = { width: el.offsetWidth,
                left: Math.min(Math.max(0, p.left), window.innerWidth - 40),
                top: Math.min(Math.max(0, p.top), window.innerHeight - 40) };
        applyGeo();
      }
    } catch (err) { }
  }, 300);
  // v1.02: Pointer-Events statt Maus-Ereignisse, damit auch Finger (iPad, iPhone) die Karte ziehen; touch-action verhindert das Scrollen der Seite
  handle.style.touchAction = "none";
  handle.addEventListener("pointerdown", function (e) {
    if (e.target.closest("button,input,label") || e.button > 0) return;
    const r = el.getBoundingClientRect();
    down = true; sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
    geo = { width: r.width, left: r.left, top: r.top };
    applyGeo();
    try { handle.setPointerCapture(e.pointerId); } catch (err) { }
    e.preventDefault();
  });
  handle.addEventListener("pointermove", function (e) {
    if (!down) return;
    geo.left = ox + e.clientX - sx;
    geo.top = oy + e.clientY - sy;
    applyGeo();
  });
  function endDrag() { if (down) save(); down = false; }
  handle.addEventListener("pointerup", endDrag);
  handle.addEventListener("pointercancel", endDrag);
};
</script>
"""


def attach():
    """Schwebendes Simulatorfeld in die Seite einbauen. Die Karte zeigt sich nur, wenn die Anzeige im Browser aktiv ist (Linux oder Windows mit eigener Bibliothek)."""
    import proggen.M39_Simulator as M39  # v1.01: unter Windows immer eingebaut; Extensions sind beim Start noch nicht bekannt
    ui.add_head_html(JS)
    state = {"numbers": False, "snake": False}
    canvas_id = "mll-sim-canvas"
    with ui.card().classes("p-2").props("id=mll-sim-card").style("position:fixed; right:12px; bottom:12px; z-index:2000; display:none; background:#111; color:#ddd") as card:
        with ui.row().classes("items-center justify-between no-wrap w-full mll-sim-handle"):
            ui.label("LED Simulator").classes("text-sm")
            ui.button(icon="close", on_click=lambda: M39.CloseSimulator()).props("flat dense round size=sm color=white")
        ui.html('<canvas id="%s" style="max-width:90vw"></canvas>' % canvas_id)
        with ui.context_menu().props("dark"):  # v1.01: Anzeigeoptionen im Rechtsklick-Menue der Karte
            ui.checkbox("LED-Nummern", on_change=lambda e: state.update(numbers=bool(e.value))).props("dense dark").classes("text-xs").style("white-space:nowrap")  # v1.01
            ui.checkbox("S-Verdrahtung", on_change=lambda e: state.update(snake=bool(e.value))).props("dense dark").classes("text-xs").style("white-space:nowrap")  # v1.01
    shown = {"v": False}

    test_t = {"n": 0}  # v1.01

    tick_n = {"n": 0}  # v1.01
    last_rgb = {"v": None}  # v1.01 letzte gezeichnete LED-Farben
    def tick():
        tick_n["n"] += 1  # v1.01
        if tick_n["n"] % 5 == 0:  # v1.01: Blattpruefung nur alle 5 Takte (100 ms)
            try:  # v1.01: Blattwechsel schliesst den Simulator (auch bei der Anzeige der fertigen DLL)
                M39.CloseIfSheetChanged()
            except BaseException:                                  # noqa: BLE001
                pass
        if not TEST_VIEW and not M39.browser_view():  # v1.01: Windows ohne eigene Bibliothek: Fenster der DLL, keine Karte im Browser
            return
        if TEST_VIEW:  # v1.01: Testansicht
            visible = True
        else:
            try:
                visible = M39.MobaLedLibWrapper is not None and bool(M39.IsLEDWindowVisible())
            except BaseException:                              # noqa: BLE001
                visible = False
        if visible != shown["v"]:
            shown["v"] = visible
            last_rgb["v"] = None  # v1.01 nach dem Oeffnen neu zeichnen
            card.style("display:block" if visible else "display:none")
            if visible:  # v1.01: Karte verschiebbar machen (einmal)
                ui.run_javascript("window.mllSimMakeDraggable('mll-sim-card')")
        if not visible:
            return
        if TEST_VIEW:  # v1.01
            test_t["n"] += 1
            rgb = _test_frame(64, test_t["n"])
        else:
            rgb = M39.sim_frame()
        if rgb is None:
            return
        if rgb == last_rgb["v"]:  # v1.01 nur bei geaenderten LEDs neu zeichnen
            return
        last_rgb["v"] = rgb  # v1.01
        p = M39.sim_params
        data = {"x": p.get("x", 8), "y": p.get("y", 8), "size": p.get("size", 24), "offset": p.get("offset", 0),
                "rgb": rgb, "numbers": state["numbers"], "snake": state["snake"]}
        ui.run_javascript("window.mllSimDraw(%s, %s)" % (json.dumps(canvas_id), json.dumps(data)))

    ui.timer(0.02, tick)  # v1.01: 20 ms wie der Takt der LichtMaschine
