// Datei-Version: 1.01 (2026-12-31) - cell_ranges.js
// Path: _web/cell_ranges.js
// Author: moosbewohner; Licence: LGPL V2.1
// History: 1.01 (2026-12-31, Harold Linke) Programm Generator: eine einzelne Zelle läuft weiter über die Befehle der Tabelle (Feldfarben, Strg+Umschalt+V,
//               markierte Zeilen); zu große Bereiche werden gemeldet statt in ein einzelnes Feld eingefügt; Ziehen in einem Feld markiert weiter Text;
//               am Rand der Tabelle wird auch mit AG Grid 35 (NiceGUI 4) weitergeblättert.
//               Zeilen mit '// v1.01'
//          1.00 Zellbereiche, Zwischenablage und Ausfüllreihen; Texteingaben bleiben bearbeitbar.
(() => {
  if (window.mllCellRanges) return;
  window.mllCellRanges = true;

  const rootSelector = '.mll-grid-wrap, .mll-timeline-range';
  const styles = document.createElement('style');
  styles.textContent = `
    .mll-range-selected { outline: 1px solid #1976d2; outline-offset: -1px; }
    .mll-range-preview { outline: 1px dashed #1976d2; outline-offset: -2px; }
    .mll-range-copied { outline: 2px dashed #1976d2; outline-offset: -2px; }
    [data-mll-cell].mll-range-selected::after,
    [data-mll-cell].mll-range-preview::after,
    [data-mll-cell].mll-range-copied::after {
      content: ''; position: absolute; inset: 0; z-index: 8;
      outline: inherit; outline-offset: inherit; pointer-events: none;
    }
    .mll-range-handle {
      position: fixed; width: 10px; height: 10px; padding: 0; border: 1px solid white;
      background: #1976d2; border-radius: 0; z-index: 5900; cursor: crosshair;
      touch-action: none;
    }
    body.mll-range-drag, body.mll-range-drag * { user-select: none !important; }
  `;
  document.head.append(styles);

  const handle = document.createElement('button');
  handle.type = 'button';
  handle.className = 'mll-range-handle';
  handle.title = '__MLL_RANGE_FILL_LABEL__'; // v1.00
  handle.setAttribute('aria-label', handle.title);
  handle.tabIndex = -1;
  handle.hidden = true;

  let selection = null;
  let copied = null;
  let drag = null;
  let marked = [];
  let paintFrame = 0;
  let scrollFrame = 0;
  let pointer = null;
  let ignoreClick = false;
  const mime = 'application/x-mll-cell-range';
  const limit = 50000;
  const mod = (value, size) => ((value % size) + size) % size;
  const rect = (a, b) => ({
    top: Math.min(a.r, b.r), bottom: Math.max(a.r, b.r),
    left: Math.min(a.c, b.c), right: Math.max(a.c, b.c),
  });
  const inside = (box, {r, c}) =>
    r >= box.top && r <= box.bottom && c >= box.left && c <= box.right;
  const selected = (ranges, point) => ranges.some(box => inside(box, point));
  const bounds = ranges => ({
    top: Math.min(...ranges.map(box => box.top)), bottom: Math.max(...ranges.map(box => box.bottom)),
    left: Math.min(...ranges.map(box => box.left)), right: Math.max(...ranges.map(box => box.right)),
  });
  const area = box => (box.bottom - box.top + 1) * (box.right - box.left + 1);
  // Eine einzelne Zelle im Programm Generator: dafür sind die Befehle der Tabelle zuständig (cell_keydown.js). // v1.01
  const single = current => current.sheet !== null && area(bounds(current.ranges)) === 1; // v1.01
  const tooBig = current => current.root.dispatchEvent(new CustomEvent('mll-range-write', { // v1.01
    detail: {sheet: current.sheet, op: 'too_big'}, // v1.01
  })); // v1.01

  function table(root, includeCells = true) {
    if (!root?.isConnected || !root.getClientRects().length) return null;
    const timeline = root.classList.contains('mll-timeline-range');
    if (timeline) {
      const cells = includeCells ? [...root.querySelectorAll('[data-mll-cell]')] : [];
      const positions = new Map(cells.map(cell => [cell.dataset.mllCell, cell]));
      return {
        cells, sheet: null,
        point(cell) {
          const [r, c] = cell.dataset.mllCell.split(':').map(Number);
          return {r, c};
        },
        read(r, c) {
          const input = positions.get(`${r}:${c}`)?.querySelector('input');
          return input ? input.value : null;
        },
        target(r, c, value) {
          return positions.has(`${r}:${c}`) ? [r, c, value] : null;
        },
        scroll: root,
        horizontal: root.querySelector('.timelinebox'),
      };
    }
    const grid = root.querySelector('.mll-proggen-grid');
    const api = grid && getElement(grid)?.api;
    if (!api || api.isDestroyed?.()) return null;
    const cols = (api.getAllDisplayedColumns?.() || []).map(col => col.getColId())
      .filter(id => /^c\d+$/.test(id));
    const colPositions = new Map(cols.map((id, i) => [id, i]));
    const cells = includeCells ? [...grid.querySelectorAll('.ag-cell[col-id][role="gridcell"]')] : [];
    return {
      cells, sheet: root.dataset.mllSheet,
      point(cell) {
        const row = cell.closest('.ag-row[row-index]');
        const c = colPositions.get(cell.getAttribute('col-id'));
        if (!row || row.classList.contains('ag-row-pinned') || c === undefined) return null;
        const r = Number(row.getAttribute('row-index'));
        return api.getDisplayedRowAtIndex(r)?.data ? {r, c} : null;
      },
      read(r, c) {
        const data = api.getDisplayedRowAtIndex(r)?.data;
        return data && cols[c] ? String(data[cols[c]] ?? '') : null;
      },
      target(r, c, value) {
        const data = api.getDisplayedRowAtIndex(r)?.data;
        return data && cols[c] && !data._ro ? [data._r, Number(cols[c].slice(1)), value] : null;
      },
      scroll: grid.querySelector('.ag-grid-viewport, .ag-body-viewport'), // v1.01: AG Grid 35 (NiceGUI 4), sonst AG Grid 34
      grid, // v1.01
      horizontal: grid.querySelector('.ag-center-cols-viewport'),
    };
  }

  // Sichtbarer Bereich der Zellen, im Programm Generator ohne Kopfzeile und angeheftete Zeilen. // v1.01
  function visible(view, root) { // v1.01
    const box = (view.scroll || root).getBoundingClientRect(); // v1.01
    const area = view.grid && view.scroll ? window.mllRowDragArea({vp: view.scroll, grid: view.grid}) : box; // v1.01
    return {left: box.left, right: box.right, top: area.top, bottom: area.bottom}; // v1.01
  } // v1.01

  function cellAt(target, root = target?.closest(rootSelector)) {
    if (!root || !target) return null;
    const cell = target.closest('[data-mll-cell], .ag-cell[col-id]');
    const view = cell && root.contains(cell) && table(root, false);
    const point = view && view.point(cell);
    return point ? {root, sheet: view.sheet, point} : null;
  }

  function same(a, b) {
    return a && b && a.root === b.root && a.sheet === b.sheet;
  }

  function paint() {
    paintFrame = 0;
    for (const cell of marked) {
      cell.classList.remove('mll-range-selected', 'mll-range-preview', 'mll-range-copied');
    }
    marked = [];
    handle.hidden = true;
    const roots = new Set([selection?.root, copied?.root].filter(Boolean));
    for (const root of roots) {
      const view = table(root);
      if (!view) continue;
      const current = same(selection, {root, sheet: view.sheet}) ? selection : null;
      const source = same(copied, {root, sheet: view.sheet}) ? copied : null;
      const last = current?.ranges.at(-1);
      const preview = drag?.fill && current ? drag.preview : null;
      for (const cell of view.cells) {
        const point = view.point(cell);
        if (!point) continue;
        const inRange = current && selected(current.ranges, point);
        const inCopy = source && selected(source.ranges, point);
        const inPreview = preview && inside(preview, point) && !inRange;
        if (!inRange && !inCopy && !inPreview) continue;
        cell.classList.toggle('mll-range-selected', Boolean(inRange));
        cell.classList.toggle('mll-range-copied', Boolean(inCopy));
        cell.classList.toggle('mll-range-preview', Boolean(inPreview));
        marked.push(cell);
        if (current?.ranges.length !== 1 || point.r !== last.bottom || point.c !== last.right) continue;
        if (!view.target(point.r, point.c, '') || cell.closest('.ag-cell-inline-editing')) continue;
        const box = cell.getBoundingClientRect();
        const edge = visible(view, root); // v1.01
        const horizontal = view.horizontal?.getBoundingClientRect();
        if (box.right < (horizontal?.left ?? edge.left) || box.right > (horizontal?.right ?? edge.right) + 1 ||
            box.bottom < edge.top || box.bottom > edge.bottom + 1) continue;
        if (!handle.isConnected) document.body.append(handle);
        handle.style.left = `${box.right - 10}px`;
        handle.style.top = `${box.bottom - 10}px`;
        handle.hidden = false;
      }
    }
  }

  function schedulePaint() {
    if (!paintFrame) paintFrame = requestAnimationFrame(paint);
  }

  function moveDrag(x, y) {
    if (!drag || !selection) return;
    const hit = cellAt(document.elementFromPoint(x, y), selection.root);
    if (!same(hit, selection)) return;
    if (drag.fill) {
      const src = selection.ranges[0];
      drag.preview = {
        top: Math.min(src.top, hit.point.r), bottom: Math.max(src.bottom, hit.point.r),
        left: Math.min(src.left, hit.point.c), right: Math.max(src.right, hit.point.c),
      };
    } else {
      const start = selection.anchor; // v1.01
      if (!drag.moved && (hit.point.r !== start.r || hit.point.c !== start.c)) { // v1.01: im selben Feld bleibt es beim Markieren von Text
        drag.moved = true;
        window.getSelection()?.removeAllRanges();
      }
      if (!drag.moved && !drag.extend) return;
      selection.ranges[selection.ranges.length - 1] = rect(selection.anchor, hit.point);
      if (drag.moved) document.body.classList.add('mll-range-drag');
    }
    schedulePaint();
  }

  function autoScroll() {
    scrollFrame = 0;
    if (!drag || !pointer || (!drag.fill && !drag.moved)) return;
    const view = table(selection.root, false);
    if (!view?.scroll) return;
    const edge = visible(view, selection.root); // v1.01
    const [x, y] = pointer;
    const delta = (p, min, max) => p < min + 22 ? -18 : p > max - 22 ? 18 : 0;
    if (x >= edge.left - 32 && x <= edge.right + 32 &&
        y >= edge.top - 32 && y <= edge.bottom + 32) {
      const horizontal = view.horizontal || view.scroll;
      const sx = horizontal.scrollLeft;
      const sy = view.scroll.scrollTop;
      horizontal.scrollLeft += delta(x, edge.left, edge.right);
      view.scroll.scrollTop += delta(y, edge.top, edge.bottom);
      if (sx !== horizontal.scrollLeft || sy !== view.scroll.scrollTop) {
        moveDrag(Math.min(edge.right - 2, Math.max(edge.left + 2, x)),
                 Math.min(edge.bottom - 2, Math.max(edge.top + 2, y)));
      }
    }
    scrollFrame = requestAnimationFrame(autoScroll);
  }

  function write(current, view, items, op) {
    if (!items.length || items.length > limit || !same(current, {root: current.root, sheet: view.sheet})) return;
    current.root.dispatchEvent(new CustomEvent('mll-range-write', {
      detail: {sheet: view.sheet, items, op},
    }));
  }

  function numberSeries(values) {
    if (values.length < 2) return null;
    const tokens = values.map(value => String(value ?? '').trim().match(
      /^([+-]?\d+)(?:([.,])(\d{1,8}))?(\s*(?:ms|sec|sek|min))?$/i
    ));
    const unit = token => (token?.[4] ?? '').trim().toLowerCase();
    if (tokens.some(token => !token || unit(token) !== unit(tokens[0]))) return null;
    const decimals = Math.max(...tokens.map(token => (token[3] ?? '').length));
    const scale = 10 ** decimals;
    const numbers = tokens.map(token => Math.round(Number(
      token[1] + (token[3] ? '.' + token[3] : '')
    ) * scale));
    if (!numbers.every(Number.isSafeInteger)) return null;
    const step = numbers[1] - numbers[0];
    if (!Number.isSafeInteger(step) ||
        numbers.some((number, index) => number !== numbers[0] + index * step)) return null;
    const separator = tokens.find(token => token[2])?.[2] ?? '.';
    return offset => {
      const value = numbers[0] + step * offset;
      if (!Number.isSafeInteger(value)) return null;
      return (value / scale).toFixed(decimals).replace('.', separator) + (tokens[0][4] ?? '');
    };
  }

  function fill(current, preview, extendSeries) {
    const view = table(current.root);
    const source = current.ranges[0];
    if (!view || !preview) return; // v1.01
    if (area(preview) > limit) { tooBig(current); return; } // v1.01
    const rows = source.bottom - source.top + 1;
    const cols = source.right - source.left + 1;
    const vertical = preview.top < source.top || preview.bottom > source.bottom;
    const horizontal = preview.left < source.left || preview.right > source.right;
    const seriesByLine = new Map();
    if (extendSeries && vertical !== horizontal) {
      const lines = vertical ? cols : rows;
      const length = vertical ? rows : cols;
      for (let line = 0; line < lines; line++) {
        const values = Array.from({length}, (_, index) => view.read(
          source.top + (vertical ? index : line), source.left + (vertical ? line : index)
        ));
        seriesByLine.set(line, numberSeries(values));
      }
    }
    const items = [];
    for (let r = preview.top; r <= preview.bottom; r++) {
      for (let c = preview.left; c <= preview.right; c++) {
        if (inside(source, {r, c})) continue;
        const series = seriesByLine.get(vertical ? c - source.left : r - source.top);
        const value = series?.(vertical ? r - source.top : c - source.left) ??
          view.read(source.top + mod(r - source.top, rows), source.left + mod(c - source.left, cols));
        const target = value === null ? null : view.target(r, c, value);
        if (target) items.push(target);
      }
    }
    write(current, view, items, 'fill');
  }

  document.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    ignoreClick = false;
    if (event.target === handle && selection) {
      event.preventDefault();
      event.stopPropagation();
      drag = {fill: true, id: event.pointerId};
      document.body.classList.add('mll-range-drag');
      return;
    }
    const hit = cellAt(event.target);
    if (!hit || event.target.closest('button, a, .ag-cell-inline-editing')) {
      selection = null;
      schedulePaint();
      return;
    }
    const extend = event.shiftKey && same(selection, hit);
    const additive = (event.metaKey || event.ctrlKey) && same(selection, hit);
    if (extend) {
      selection.ranges[selection.ranges.length - 1] = rect(selection.anchor, hit.point);
    } else {
      selection = {...hit, anchor: hit.point, ranges: [
        ...(additive ? selection.ranges : []), rect(hit.point, hit.point),
      ]};
    }
    if (extend || additive) event.preventDefault();
    drag = {id: event.pointerId, x: event.clientX, y: event.clientY, extend};
    schedulePaint();
  }, true);

  document.addEventListener('pointermove', event => {
    if (drag?.id !== event.pointerId) return;
    pointer = [event.clientX, event.clientY];
    moveDrag(...pointer);
    if (drag.fill || drag.moved) {
      event.preventDefault();
      if (!scrollFrame) scrollFrame = requestAnimationFrame(autoScroll);
    }
  }, {capture: true, passive: false});

  function endDrag(event) {
    if (drag?.id !== event.pointerId) return;
    document.body.classList.remove('mll-range-drag');
    ignoreClick = Boolean(drag.fill || drag.moved);
    if (event.type === 'pointerup' && drag.fill) fill(selection, drag.preview, !event.shiftKey);
    drag = null;
    pointer = null;
    schedulePaint();
  }
  document.addEventListener('pointerup', endDrag, true);
  document.addEventListener('pointercancel', () => { // v1.00
    drag = null; pointer = null; // Abbruch darf keine Werte schreiben. // v1.00
    document.body.classList.remove('mll-range-drag');
    schedulePaint();
  }, true);
  document.addEventListener('click', event => {
    if (!ignoreClick) return;
    ignoreClick = false;
    event.preventDefault();
    event.stopPropagation();
  }, true);

  function clipboardSelection(target) {
    const hit = cellAt(target);
    if (!hit || target.closest('.ag-cell-inline-editing, .ag-popup-editor')) return null;
    if (!same(selection, hit) ||
        (selection.ranges.length === 1 && area(selection.ranges[0]) === 1 &&
          !selected(selection.ranges, hit.point))) {
      selection = {...hit, anchor: hit.point, ranges: [rect(hit.point, hit.point)]};
      schedulePaint();
    }
    return selection;
  }

  document.addEventListener('focusin', event => {
    if (drag) return;
    const hit = cellAt(event.target);
    if (!hit) {
      schedulePaint();
    } else if (!same(selection, hit) || !selected(selection.ranges, hit.point)) {
      selection = {...hit, anchor: hit.point, ranges: [rect(hit.point, hit.point)]};
      schedulePaint();
    }
  });

  // Keep the browser's undo for text being typed into an input.
  const textEdits = new WeakSet();
  document.addEventListener('input', event => {
    if (event.target.closest('.mll-timeline-range [data-mll-cell]')) textEdits.add(event.target);
  }, true);
  document.addEventListener('focusout', event => textEdits.delete(event.target), true);

  // The Studio-wide shortcut listens on document. Route selected cells before it runs.
  window.addEventListener('keydown', event => {
    if (!(event.metaKey || event.ctrlKey) || event.altKey || event.isComposing) return;
    const key = event.key.toLowerCase();
    if (key !== 'z' && (key !== 'y' || event.shiftKey)) return;
    const target = event.target;
    if (textEdits.has(target) || target.closest?.('.ag-cell-inline-editing, .ag-popup-editor')) return;
    const hit = target.closest && cellAt(target);
    const current = hit || (target === document.body ? selection : null);
    const view = current && table(current.root, false);
    if (!view || !same(current, {root: current.root, sheet: view.sheet})) return;
    const dialog = document.querySelector('.q-dialog');
    if (dialog && !dialog.contains(current.root)) return;

    event.preventDefault();
    event.stopPropagation();
    if (event.repeat) return;
    current.root.dispatchEvent(new CustomEvent('mll-range-write', {
      detail: {sheet: view.sheet, op: key === 'y' || event.shiftKey ? 'redo' : 'undo'},
    }));
  }, true);

  function clearSelection(current, view, op) {
    const box = bounds(current.ranges);
    if (area(box) > limit) { tooBig(current); return; } // v1.01
    const items = [];
    for (let r = box.top; r <= box.bottom; r++) {
      for (let c = box.left; c <= box.right; c++) {
        if (!selected(current.ranges, {r, c})) continue;
        const target = view.target(r, c, '');
        if (target) items.push(target);
      }
    }
    write(current, view, items, op);
  }

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && event.target.closest(rootSelector)) {
      copied = null;
      selection = null;
      drag = null;
      pointer = null;
      document.body.classList.remove('mll-range-drag');
      schedulePaint();
    }
    if (['Delete', 'Backspace'].includes(event.key) &&
        !event.metaKey && !event.ctrlKey && !event.altKey) {
      const current = clipboardSelection(event.target);
      const view = current && table(current.root);
      const editingText = event.target.matches('input, textarea');
      if (current && single(current)) return; // v1.01
      const oneCell = current && area(bounds(current.ranges)) === 1; // v1.01
      // Einzelne Eingabefelder behalten Entf/Backspace am Cursor. // v1.00
      if (!view || (editingText && oneCell)) return; // v1.01
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) clearSelection(current, view, 'delete');
      return;
    }
    if (!(event.metaKey || event.ctrlKey) || !['c', 'x', 'v'].includes(event.key.toLowerCase())) return;
    const current = clipboardSelection(event.target);
    if (current && single(current) && // v1.01: Einfügen eines kopierten Bereichs beginnt an einer einzelnen Zelle
        !(event.key.toLowerCase() === 'v' && !event.shiftKey && copied && window.mllClipText === copied.text)) return; // v1.01
    if (current) event.stopPropagation(); // The native copy/paste events work on HTTP as well.
  }, true);

  const encode = value => /[\t\r\n"]/.test(value) ? '"' + value.replaceAll('"', '""') + '"' : value;

  function parseTsv(text) {
    if (!text.includes('\t') && !/[\r\n"]/.test(text)) return [[text]];
    const rows = [[]];
    let value = '';
    let quoted = false;
    let endedRow = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      endedRow = false;
      if (ch === '"' && (quoted || (!value && /[\t\r\n]|^$/.test(text[i - 1] ?? '')))) {
        if (quoted && text[i + 1] === '"') { value += '"'; i++; }
        else quoted = !quoted;
      } else if (!quoted && (ch === '\t' || ch === '\n' || ch === '\r')) {
        rows.at(-1).push(value);
        value = '';
        if (ch !== '\t') {
          if (ch === '\r' && text[i + 1] === '\n') i++;
          rows.push([]);
          endedRow = true;
        }
      } else {
        value += ch;
      }
    }
    if (endedRow) rows.pop();
    else rows.at(-1).push(value);
    return rows;
  }

  function copyOrCut(event) {
    const current = clipboardSelection(event.target);
    const view = current && table(current.root);
    if (!view || !event.clipboardData) return;
    if (single(current)) { copied = null; schedulePaint(); return; } // v1.01: kopiert hat cell_keydown.js
    const box = bounds(current.ranges);
    const input = event.target;
    if (area(box) === 1 && input.selectionStart < input.selectionEnd) return;
    if (area(box) > limit) { event.preventDefault(); tooBig(current); return; } // v1.01
    const matrix = [];
    for (let r = box.top; r <= box.bottom; r++) {
      const row = [];
      for (let c = box.left; c <= box.right; c++) {
        row.push(selected(current.ranges, {r, c}) ? view.read(r, c) : null);
      }
      matrix.push(row);
    }
    const text = matrix.map(row => row.map(value => encode(value ?? '')).join('\t')).join('\n');
    event.clipboardData.setData('text/plain', text);
    try { event.clipboardData.setData(mime, JSON.stringify(matrix)); } catch {}
    window.mllClipText = text;
    try { sessionStorage.setItem('mllClip', text); } catch {}
    copied = {...current, matrix, text, ranges: current.ranges.slice()};
    event.preventDefault();
    event.stopPropagation();
    if (event.type === 'cut') clearSelection(current, view, 'cut');
    schedulePaint();
  }
  document.addEventListener('copy', copyOrCut, true);
  document.addEventListener('cut', copyOrCut, true);

  document.addEventListener('paste', event => {
    const current = clipboardSelection(event.target);
    const view = current && table(current.root);
    if (!view || !event.clipboardData) return;
    const text = event.clipboardData.getData('text/plain');
    // Markierten Text in einer einzelnen Eingabe normal ersetzen. // v1.00
    if (area(bounds(current.ranges)) === 1 && event.target.matches('input, textarea') &&
        event.target.selectionStart < event.target.selectionEnd) return;
    const payload = event.clipboardData.getData(mime);
    const refuse = () => { event.preventDefault(); event.stopPropagation(); tooBig(current); }; // v1.01
    if (text.length > 2000000 || payload.length > 2000000) { refuse(); return; } // v1.01
    let rows;
    try { rows = payload && JSON.parse(payload); } catch {}
    if (!Array.isArray(rows) || !rows.every(row =>
      Array.isArray(row) && row.every(value => value === null || typeof value === 'string'))) {
      if (!text && copied?.text !== '' && !event.clipboardData.types.includes('text/plain')) return;
      rows = copied?.text === text ? copied.matrix : parseTsv(text);
    }
    const box = bounds(current.ranges);
    const multi = area(box) > 1;
    const start = multi ? {r: box.top, c: box.left} : current.anchor;
    const width = rows.reduce((max, row) => Math.max(max, row.length), 0);
    if (!rows.length || !width) return; // v1.01
    if (rows.length * width > limit) { refuse(); return; } // v1.01
    const repeat = multi && (box.bottom - box.top + 1) % rows.length === 0 &&
      (box.right - box.left + 1) % width === 0;
    const height = repeat ? box.bottom - box.top + 1 : rows.length;
    const columns = repeat ? box.right - box.left + 1 : width;
    if (height * columns > limit) { refuse(); return; } // v1.01
    const items = [];
    for (let r = 0; r < height; r++) {
      for (let c = 0; c < columns; c++) {
        const point = {r: start.r + r, c: start.c + c};
        if (repeat && !selected(current.ranges, point)) continue;
        const value = rows[r % rows.length][c % width];
        const target = value == null ? null : view.target(point.r, point.c, value);
        if (target) items.push(target);
      }
    }
    event.preventDefault();
    event.stopPropagation();
    write(current, view, items, 'paste');
  }, true);

  document.addEventListener('scroll', schedulePaint, true);
  window.addEventListener('resize', schedulePaint);
  // AG Grid recycles cells during scrolling; NiceGUI can also replace a grid on refresh.
  new MutationObserver(() => {
    if (selection || copied) schedulePaint();
  }).observe(document.body, {subtree: true, childList: true});
})();
