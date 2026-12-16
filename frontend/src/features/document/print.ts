import { editor } from '../../editor/editor';
import { confirmAction, Dialog, promptName } from '../../ui/dialogs';
import { el, q, setClass, setDisabled, setHidden, setText, setTitle } from '../../ui/dom';
import { t, tf } from '../../ui/i18n';
import { toast } from '../../ui/toast';
import type { Workspace } from '../../ui/workspace';
import { Check, field, IntField, LengthField, Pick, row, Seg } from './form';
import { docIcon } from './icons';

type Section = 'general' | 'setup' | 'marks' | 'output' | 'summary';
type Orientation = 'auto' | 'portrait' | 'landscape' | 'reversePortrait' | 'reverseLandscape';
type Position = 'center' | 'top-left' | 'top' | 'top-right' | 'left' | 'right' | 'bottom-left' | 'bottom' | 'bottom-right';

/** Everything the window keeps in a preset; the names match file.print's parameters where there is one. */
interface Settings {
  printer: string; copies: number; collate: boolean; reverse: boolean; range: 'all' | 'range'; pages: string;
  paper: string; orientation: Orientation; fit: boolean; scale: number; position: Position;
  bleed: boolean; crop: boolean; bleedMarks: boolean; registration: boolean; colorBars: boolean; pageInfo: boolean;
  markType: 'default' | 'japanese'; markWeight: number; markOffset: number;
  separations: boolean; inks: string[];
}

const DEFAULTS: Settings = {
  printer: '', copies: 1, collate: true, reverse: false, range: 'all', pages: '',
  paper: 'auto', orientation: 'auto', fit: false, scale: 100, position: 'center',
  bleed: false, crop: false, bleedMarks: false, registration: false, colorBars: false, pageInfo: false,
  markType: 'default', markWeight: 0.25, markOffset: 6,
  separations: false, inks: [],
};

const PRESETS = 'formdesign.printPresets';
const LAST = 'formdesign.printLast';
const DEFAULT_PRESET = '[Default]';
const CUSTOM_PRESET = '[Custom]';

const PAPERS: Array<[string, string, number, number]> = [
  ['Letter', 'Letter', 612, 792], ['Legal', 'Legal', 612, 1008], ['Tabloid', 'Tabloid', 792, 1224], ['Ledger', 'Ledger', 1224, 792],
  ['Executive', 'Executive', 522, 756], ['Statement', 'Statement', 396, 612], ['A3', 'A3', 842, 1191], ['A4', 'A4', 595, 842],
  ['A5', 'A5', 420, 595], ['A6', 'A6', 298, 420], ['B4', 'B4', 729, 1032], ['B5', 'B5', 516, 729],
];

const POSITIONS: Array<{ value: Position; label: string }> = [
  { value: 'center', label: 'Centred' }, { value: 'top-left', label: 'Upper left' }, { value: 'top', label: 'Top centre' }, { value: 'top-right', label: 'Upper right' },
  { value: 'left', label: 'Left centre' }, { value: 'right', label: 'Right centre' }, { value: 'bottom-left', label: 'Lower left' }, { value: 'bottom', label: 'Bottom centre' }, { value: 'bottom-right', label: 'Lower right' },
];

const SECTIONS: Array<{ id: Section; label: string; sub: string }> = [
  { id: 'general', label: 'General', sub: 'Copies and pages' },
  { id: 'setup', label: 'Setup', sub: 'Paper, orientation, scale' },
  { id: 'marks', label: 'Marks and Bleed', sub: 'Printer marks and bleed' },
  { id: 'output', label: 'Output', sub: 'Composite or separations' },
  { id: 'summary', label: 'Summary', sub: 'Every setting at a glance' },
];

const ORIENT_ICON = (body: string): string => `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
const ORIENTATIONS: Array<{ value: Orientation; title: string; icon: string }> = [
  { value: 'portrait', title: 'Portrait', icon: ORIENT_ICON('<rect x="6.5" y="3" width="11" height="18" rx="1.4"/><path d="M10 8h4"/>') },
  { value: 'landscape', title: 'Landscape', icon: ORIENT_ICON('<rect x="3" y="6.5" width="18" height="11" rx="1.4"/><path d="M8 10v4"/>') },
  { value: 'reversePortrait', title: 'Reverse portrait', icon: ORIENT_ICON('<rect x="6.5" y="3" width="11" height="18" rx="1.4"/><path d="M10 16h4"/>') },
  { value: 'reverseLandscape', title: 'Reverse landscape', icon: ORIENT_ICON('<rect x="3" y="6.5" width="18" height="11" rx="1.4"/><path d="M16 10v4"/>') },
];

function readJson<T>(key: string, fallback: T): T {
  try { const v = localStorage.getItem(key); return v ? { ...fallback, ...JSON.parse(v) } as T : fallback; } catch { return fallback; }
}

function readPresets(): Record<string, Partial<Settings>> {
  try { const v = JSON.parse(localStorage.getItem(PRESETS) ?? '{}'); return v && typeof v === 'object' ? v : {}; } catch { return {}; }
}

function writeJson(key: string, value: unknown): void {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { }
}

/** File > Print: a sectioned window (General, Setup, Marks and Bleed, Output, Summary) with presets, the printer
 *  list and a preview of where the page lands on the sheet, in place of the parameter form file.print had before. */
export class PrintDialog {
  private readonly d = new Dialog('Print', 760);
  private s: Settings = readJson(LAST, DEFAULTS);
  private section: Section = 'general';
  private running = false;

  private readonly preset = new Pick<string>([], CUSTOM_PRESET, 'Print preset');
  private readonly savePreset: HTMLButtonElement;
  private readonly deletePreset: HTMLButtonElement;
  private readonly printer = new Pick<string>([], '', 'Printer');
  private readonly nav = el('<div class="fd-prn-nav" role="tablist" aria-label="Print settings"></div>');
  private readonly panels = new Map<Section, HTMLElement>();

  private readonly copies = new IntField(1, 999);
  private readonly collate = new Check('Collate');
  private readonly reverse = new Check('Reverse order');
  private readonly range = new Seg<'all' | 'range'>([{ value: 'all', label: 'All' }, { value: 'range', label: 'Range' }], 'all');
  private readonly pages = el<HTMLInputElement>('<input class="fd-f-text" type="text" spellcheck="false" placeholder="1-3, 5">');
  private readonly pageCount = el('<p class="fd-f-note"></p>');

  private readonly paper = new Pick<string>([{ value: 'auto', label: 'Defined by printer' }, ...PAPERS.map(([v, l]) => ({ value: v, label: l }))], 'auto', 'Paper size');
  private readonly paperSize = el('<p class="fd-f-note"></p>');
  private readonly orient = new Seg<Orientation>(ORIENTATIONS.map((o) => ({ value: o.value, icon: o.icon, title: o.title })), 'portrait');
  private readonly scaleMode = new Seg<'percent' | 'fit'>([{ value: 'percent', label: 'Percent' }, { value: 'fit', label: 'Scale to fit' }], 'percent');
  private readonly scale = new IntField(1, 1000);
  private readonly position = new Pick<Position>(POSITIONS, 'center', 'Page position');

  private readonly allMarks = new Check('All printer marks');
  private readonly crop = new Check('Crop marks');
  private readonly bleedMarks = new Check('Bleed marks');
  private readonly registration = new Check('Registration marks');
  private readonly colorBars = new Check('Colour bars');
  private readonly pageInfo = new Check('Page information');
  private readonly markType = new Pick<'default' | 'japanese'>([{ value: 'default', label: 'Default' }, { value: 'japanese', label: 'Japanese' }], 'default', 'Mark type');
  private readonly markWeight = new LengthField('pt', 0.05, 4);
  private readonly markOffset = new LengthField('pt', 0, 72);
  private readonly bleed = new Check('Include the document bleed');
  private readonly bleedNote = el('<p class="fd-f-note"></p>');

  private readonly color = new Seg<'composite' | 'separations'>([{ value: 'composite', label: 'Composite' }, { value: 'separations', label: 'Separations' }], 'composite');
  private readonly inkBox = el('<div class="fd-prn-inks"></div>');
  private readonly inkNote = el('<p class="fd-f-note">Each ink prints as its own grey plate.</p>');
  private readonly inkChecks = new Map<string, Check>();

  private readonly summary = el('<dl class="fd-prn-summary"></dl>');
  private readonly summaryRows = new Map<string, HTMLElement>();

  private readonly svg = el(`<div class="fd-prn-preview" aria-hidden="true"><svg viewBox="0 0 120 120" preserveAspectRatio="xMidYMid meet">
    <rect class="fd-prn-sheet" x="0" y="0" width="0" height="0" rx="1"/>
    <rect class="fd-prn-bleed" x="0" y="0" width="0" height="0"/>
    <rect class="fd-prn-page" x="0" y="0" width="0" height="0"/>
    <path class="fd-prn-lines" d=""/>
    <path class="fd-prn-marks" d=""/>
  </svg><span class="fd-prn-prevnote"></span></div>`);
  private readonly status = el('<span class="fd-ex-status" aria-live="polite"></span>');
  private readonly go: HTMLButtonElement;

  constructor(private readonly ws: Workspace) {
    q<HTMLElement>(this.d.scrim, '.cv-dialog').classList.add('fd-print');
    this.d.body.classList.add('fd-prn-body');

    const top = el('<div class="fd-prn-top"></div>');
    const presetRow = el('<div class="fd-prn-presetrow"></div>');
    this.savePreset = el<HTMLButtonElement>('<button class="cv-btn" type="button">Save Preset…</button>');
    this.deletePreset = el<HTMLButtonElement>('<button class="cv-btn cv-btn-ghost" type="button">Delete</button>');
    presetRow.append(this.preset.root, this.savePreset, this.deletePreset);
    top.append(field('Print preset', presetRow), field('Printer', this.printer.root));

    for (const sec of SECTIONS) {
      const b = el<HTMLButtonElement>('<button class="fd-ex-fmt fd-prn-tab" type="button" role="tab"><span class="fd-ex-fname"></span><span class="fd-ex-fsub"></span></button>');
      setText(q(b, '.fd-ex-fname'), sec.label);
      setText(q(b, '.fd-ex-fsub'), sec.sub);
      b.dataset.section = sec.id;
      b.addEventListener('click', () => this.show(sec.id));
      this.nav.appendChild(b);
      const panel = el('<div class="fd-ex-group fd-prn-panel" role="tabpanel"></div>');
      panel.dataset.section = sec.id;
      const head = el('<div class="fd-prn-phead"></div>');
      setText(head, sec.label);
      panel.appendChild(head);
      this.panels.set(sec.id, panel);
    }

    this.panel('general').append(
      row(field('Copies', this.copies.root), el('<div class="fd-f-checks fd-prn-copychecks"></div>')),
      row(field('Pages', this.range.root), field('Range', this.pages)),
      this.pageCount,
    );
    q(this.panel('general'), '.fd-prn-copychecks').append(this.collate.root, this.reverse.root);

    const scaleRow = row(field('Scale', this.scaleMode.root), field('Percent', this.scale.root));
    this.panel('setup').append(
      row(field('Paper size', this.paper.root), field('Orientation', this.orient.root)),
      this.paperSize,
      scaleRow,
      field('Page position', this.position.root),
      el('<p class="fd-f-note">The printer places and scales the page on the sheet. Some printers keep their own setting for these.</p>'),
    );

    const marks = el('<div class="fd-f-checks fd-prn-markchecks"></div>');
    marks.append(this.crop.root, this.bleedMarks.root, this.registration.root, this.colorBars.root, this.pageInfo.root);
    this.panel('marks').append(
      el('<div class="fd-prn-sub">Marks</div>'), this.allMarks.root, marks,
      row(field('Type', this.markType.root), field('Weight', this.markWeight.root), field('Offset', this.markOffset.root)),
      el('<div class="fd-prn-sub">Bleed</div>'), this.bleed.root, this.bleedNote,
    );

    this.panel('output').append(field('Colour', this.color.root), this.inkNote, field('Inks', this.inkBox));
    this.panel('summary').append(this.summary);
    for (const k of ['Printer', 'Copies', 'Pages', 'Paper size', 'Orientation', 'Scale', 'Page position', 'Printer marks', 'Bleed', 'Colour']) {
      const dt = el('<dt></dt>');
      const dd = el('<dd></dd>');
      setText(dt, k);
      this.summary.append(dt, dd);
      this.summaryRows.set(k, dd);
    }

    const side = el('<div class="fd-prn-side"></div>');
    side.append(this.nav, this.svg);
    const right = el('<div class="fd-ex-opts fd-prn-panels"></div>');
    right.append(...this.panels.values());
    const grid = el('<div class="fd-prn-grid"></div>');
    grid.append(side, right);
    this.d.body.append(top, grid);

    this.d.foot.appendChild(this.status);
    this.d.button('Cancel', 'ghost', () => this.d.close());
    this.go = this.d.button('Print', 'primary', () => void this.run());

    const changed = (): void => { this.read(); this.preset.set(CUSTOM_PRESET); this.sync(); };
    for (const c of [this.collate, this.reverse, this.crop, this.bleedMarks, this.registration, this.colorBars, this.pageInfo, this.bleed]) c.onChange = changed;
    for (const p of [this.printer, this.paper, this.position, this.markType] as Array<Pick<string>>) p.onChange = changed;
    for (const s of [this.range, this.orient, this.scaleMode, this.color] as Array<Seg<string>>) s.onChange = changed;
    for (const f of [this.copies, this.scale]) f.onChange = changed;
    for (const f of [this.markWeight, this.markOffset]) f.onChange = changed;
    this.pages.addEventListener('input', changed);
    this.pages.addEventListener('focus', () => { if (this.range.value !== 'range') { this.range.set('range'); changed(); } });
    this.allMarks.onChange = (on) => { for (const c of [this.crop, this.bleedMarks, this.registration, this.colorBars, this.pageInfo]) c.set(on); changed(); };
    this.preset.onChange = (name) => this.applyPreset(name);
    this.savePreset.addEventListener('click', () => void this.save());
    this.deletePreset.addEventListener('click', () => void this.remove());
    this.d.scrim.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.target as HTMLElement).tagName === 'INPUT' && (e.target as HTMLInputElement).type !== 'checkbox') { e.preventDefault(); this.go.click(); }
    });
  }

  async open(): Promise<void> {
    if (!editor.hasDoc) { toast('Open a document to print it'); return; }
    setText(this.status, '');
    this.fillPresets();
    this.write();
    this.show(this.section);
    this.sync();
    this.d.open(this.go);
    await Promise.all([this.loadPrinters(), this.loadInks()]);
    this.sync();
  }

  private panel(id: Section): HTMLElement { return this.panels.get(id) as HTMLElement; }

  private show(id: Section): void {
    this.section = id;
    for (const b of Array.from(this.nav.querySelectorAll<HTMLElement>('.fd-prn-tab'))) {
      const on = b.dataset.section === id;
      setClass(b, 'is-on', on);
      if (b.getAttribute('aria-selected') !== String(on)) b.setAttribute('aria-selected', String(on));
    }
    for (const [sid, p] of this.panels) setHidden(p, sid !== id);
  }

  private async loadPrinters(): Promise<void> {
    const r = await this.ws.editor.exec<{ printers: string[]; default: string | null }>('file.printers', {}, true).catch(() => undefined);
    const list = r?.printers ?? [];
    const def = r?.default ?? '';
    const none = t('No printer found (saves a PDF)');
    const opts = [{ value: '', label: !list.length ? none : def ? tf('System default ({name})', { name: def }) : t('System default') }, ...list.map((n) => ({ value: n, label: n }))];
    this.printer.setOptions(opts);
    this.printer.set(list.includes(this.s.printer) ? this.s.printer : '');
    setTitle(this.printer.root, list.length ? '' : t('No printer was found on this computer. Print saves the pages as a PDF file to print from another app.'));
  }

  private async loadInks(): Promise<void> {
    const r = await this.ws.editor.exec<{ inks: Array<{ name: string }> }>('ink.list', {}, true).catch(() => undefined);
    const names = (r?.inks ?? []).map((i) => i.name);
    for (const [name, c] of this.inkChecks) if (!names.includes(name)) { c.root.remove(); this.inkChecks.delete(name); }
    for (const name of names) {
      if (this.inkChecks.has(name)) continue;
      const c = new Check(name, true);
      c.root.dataset.noI18n = '';
      c.onChange = () => { this.read(); this.preset.set(CUSTOM_PRESET); this.sync(); };
      this.inkChecks.set(name, c);
      this.inkBox.appendChild(c.root);
    }
    for (const [name, c] of this.inkChecks) c.set(!this.s.inks.length || this.s.inks.includes(name));
  }

  /** Puts the settings into the controls. */
  private write(): void {
    const s = this.s;
    this.copies.set(s.copies);
    this.collate.set(s.collate);
    this.reverse.set(s.reverse);
    this.range.set(s.range);
    this.pages.value = s.pages;
    this.paper.set(s.paper);
    this.orient.set(s.orientation === 'auto' ? 'portrait' : s.orientation);
    this.scaleMode.set(s.fit ? 'fit' : 'percent');
    this.scale.set(s.scale);
    this.position.set(s.position);
    this.crop.set(s.crop);
    this.bleedMarks.set(s.bleedMarks);
    this.registration.set(s.registration);
    this.colorBars.set(s.colorBars);
    this.pageInfo.set(s.pageInfo);
    this.markType.set(s.markType);
    this.markWeight.set(s.markWeight);
    this.markOffset.set(s.markOffset);
    this.bleed.set(s.bleed);
    this.color.set(s.separations ? 'separations' : 'composite');
    for (const [name, c] of this.inkChecks) c.set(!s.inks.length || s.inks.includes(name));
  }

  /** Reads the controls back into the settings. */
  private read(): void {
    const all = [...this.inkChecks.keys()];
    const on = all.filter((n) => this.inkChecks.get(n)?.value);
    this.s = {
      printer: this.printer.value, copies: this.copies.value || 1, collate: this.collate.value, reverse: this.reverse.value,
      range: this.range.value, pages: this.pages.value.trim(),
      paper: this.paper.value, orientation: this.orient.value, fit: this.scaleMode.value === 'fit', scale: this.scale.value || 100, position: this.position.value,
      bleed: this.bleed.value, crop: this.crop.value, bleedMarks: this.bleedMarks.value, registration: this.registration.value, colorBars: this.colorBars.value, pageInfo: this.pageInfo.value,
      markType: this.markType.value, markWeight: this.markWeight.value, markOffset: this.markOffset.value,
      separations: this.color.value === 'separations', inks: on.length === all.length ? [] : on,
    };
  }

  private anyMarks(): boolean { const s = this.s; return s.crop || s.bleedMarks || s.registration || s.colorBars || s.pageInfo; }

  /** Brings every dependent control, the preview and the summary in line with the settings, writing only what changed. */
  private sync(): void {
    const s = this.s;
    const pagesTotal = editor.layout?.pages.length ?? 0;
    setClass(this.pages, 'is-off', s.range !== 'range');
    setText(this.pageCount, pagesTotal === 1 ? t('The document has 1 page.') : tf('The document has {n} pages.', { n: pagesTotal }));
    this.scale.setDisabled(s.fit);
    const marks = [s.crop, s.bleedMarks, s.registration, s.colorBars, s.pageInfo];
    this.allMarks.set(marks.every(Boolean));
    setClass(this.allMarks.root, 'is-mixed', marks.some(Boolean) && !marks.every(Boolean));
    const off = !this.anyMarks();
    this.markType.select.disabled = off;
    this.markWeight.setDisabled(off);
    this.markOffset.setDisabled(off);
    const b = this.docBleed();
    setText(this.bleedNote, b > 0 ? tf('The document’s bleed is {n} pt on each side.', { n: +b.toFixed(2) }) : t('The document has no bleed set (File > Document Setup).'));
    setHidden(this.inkNote, !s.separations);
    for (const c of this.inkChecks.values()) c.setDisabled(!s.separations);
    const [pw, ph] = this.pageSize();
    const paper = PAPERS.find(([v]) => v === s.paper);
    const turned = !!paper && (s.orientation === 'landscape' || s.orientation === 'reverseLandscape') !== paper[2] > paper[3];
    const [sw, sh] = paper ? (turned ? [paper[3], paper[2]] : [paper[2], paper[3]]) : [0, 0];
    setText(this.paperSize, paper ? `${sw} × ${sh} pt (${(sw / 72).toFixed(2)} × ${(sh / 72).toFixed(2)} in)` : tf('The printer’s paper. The page is {w} × {h} pt.', { w: Math.round(pw), h: Math.round(ph) }));
    const name = this.preset.value;
    setDisabled(this.deletePreset, name === CUSTOM_PRESET || name === DEFAULT_PRESET);
    setDisabled(this.go, this.running);
    this.drawPreview();
    this.fillSummary();
  }

  private docBleed(): number {
    const b = editor.layout?.bleed;
    return Array.isArray(b) ? Math.max(0, ...b) : typeof b === 'number' ? b : 0;
  }

  private pageSize(): [number, number] {
    const r = editor.layout?.pages[0]?.rect;
    return r ? [Math.abs(r[2] - r[0]), Math.abs(r[3] - r[1])] : [612, 792];
  }

  /** The sheet, the page on it at the chosen scale and position, the bleed and the marks, drawn by moving five shapes. */
  private drawPreview(): void {
    const s = this.s;
    const [pw, ph] = this.pageSize();
    const paper = PAPERS.find(([v]) => v === s.paper);
    let sw = paper ? paper[2] : pw, sh = paper ? paper[3] : ph;
    const land = s.orientation === 'landscape' || s.orientation === 'reverseLandscape';
    if (paper && land !== sw > sh) [sw, sh] = [sh, sw];
    const bleed = s.bleed ? this.docBleed() : 0;
    const marks = this.anyMarks() ? s.markOffset + 18 : 0;
    const k = s.fit ? Math.min(sw / (pw + 2 * (bleed + marks)), sh / (ph + 2 * (bleed + marks))) : s.scale / 100;
    const box = 108;
    const unit = box / Math.max(sw, sh);
    const W = sw * unit, H = sh * unit;
    const ox = (120 - W) / 2, oy = (120 - H) / 2;
    const w = pw * k * unit, h = ph * k * unit;
    const pos = s.position;
    const x = ox + (pos.endsWith('left') ? 0 : pos.endsWith('right') ? W - w : (W - w) / 2) + (pos.endsWith('left') ? (bleed + marks) * k * unit : pos.endsWith('right') ? -(bleed + marks) * k * unit : 0);
    const y = oy + (pos.startsWith('top') ? (bleed + marks) * k * unit : pos.startsWith('bottom') ? H - h - (bleed + marks) * k * unit : (H - h) / 2);
    const svg = q<SVGSVGElement>(this.svg, 'svg');
    const set = (sel: string, a: Record<string, number | string>): void => {
      const n = q<SVGElement>(svg, sel);
      for (const [key, v] of Object.entries(a)) { const val = typeof v === 'number' ? (+v.toFixed(2)).toString() : v; if (n.getAttribute(key) !== val) n.setAttribute(key, val); }
    };
    set('.fd-prn-sheet', { x: ox, y: oy, width: W, height: H });
    const bu = bleed * k * unit;
    set('.fd-prn-bleed', { x: x - bu, y: y - bu, width: w + 2 * bu, height: h + 2 * bu, opacity: bu > 0 ? 1 : 0 });
    set('.fd-prn-page', { x, y, width: w, height: h });
    const lines: string[] = [];
    for (let i = 1; i <= 4; i++) { const ly = y + (h * i) / 6; lines.push(`M${(x + w * 0.14).toFixed(2)} ${ly.toFixed(2)}H${(x + w * (i === 1 ? 0.62 : 0.86)).toFixed(2)}`); }
    set('.fd-prn-lines', { d: lines.join('') });
    let md = '';
    if (s.crop || s.bleedMarks) {
      const g = (s.markOffset * k * unit) + bu, len = Math.max(2, 12 * k * unit);
      for (const [cx, cy, dx, dy] of [[x, y, -1, -1], [x + w, y, 1, -1], [x, y + h, -1, 1], [x + w, y + h, 1, 1]] as Array<[number, number, number, number]>) {
        md += `M${(cx + dx * g).toFixed(2)} ${cy.toFixed(2)}h${(dx * len).toFixed(2)}M${cx.toFixed(2)} ${(cy + dy * g).toFixed(2)}v${(dy * len).toFixed(2)}`;
      }
    }
    if (s.registration) {
      const r = Math.max(1.2, 4 * k * unit), g = (s.markOffset + 10) * k * unit + bu;
      for (const [cx, cy] of [[x + w / 2, y - g], [x + w / 2, y + h + g], [x - g, y + h / 2], [x + w + g, y + h / 2]] as Array<[number, number]>) {
        md += `M${(cx - r).toFixed(2)} ${cy.toFixed(2)}h${(2 * r).toFixed(2)}M${cx.toFixed(2)} ${(cy - r).toFixed(2)}v${(2 * r).toFixed(2)}`;
      }
    }
    set('.fd-prn-marks', { d: md });
    const outside = x < ox - 0.01 || y < oy - 0.01 || x + w > ox + W + 0.01 || y + h > oy + H + 0.01;
    setText(q(this.svg, '.fd-prn-prevnote'), outside ? t('Part of the page falls off the sheet') : '');
    setClass(this.svg, 'is-over', outside);
  }

  private fillSummary(): void {
    const s = this.s;
    const put = (k: string, v: string): void => setText(this.summaryRows.get(k) ?? null, v);
    put('Printer', s.printer || t('System default'));
    const copyNotes = [s.copies > 1 ? t(s.collate ? 'Collated' : 'Not collated') : '', s.reverse ? t('Reverse order') : ''].filter(Boolean);
    put('Copies', [String(s.copies), ...copyNotes].join(', '));
    put('Pages', s.range === 'range' && s.pages ? s.pages : t('All'));
    put('Paper size', s.paper === 'auto' ? t('Defined by printer') : s.paper);
    put('Orientation', t(ORIENTATIONS.find((o) => o.value === s.orientation)?.title ?? 'Portrait'));
    put('Scale', s.fit ? t('Scale to fit') : `${s.scale}%`);
    put('Page position', t(POSITIONS.find((p) => p.value === s.position)?.label ?? 'Centred'));
    const names = ([[s.crop, 'Crop marks'], [s.bleedMarks, 'Bleed marks'], [s.registration, 'Registration marks'], [s.colorBars, 'Colour bars'], [s.pageInfo, 'Page information']] as Array<[boolean, string]>).filter(([on]) => on).map(([, n]) => t(n));
    put('Printer marks', names.length ? `${names.join(', ')} (${t(s.markType === 'japanese' ? 'Japanese' : 'Default')}, ${s.markWeight} pt, ${t('Offset')} ${s.markOffset} pt)` : t('None'));
    put('Bleed', t(s.bleed ? 'Included' : 'Not included'));
    put('Colour', s.separations ? `${t('Separations')}${s.inks.length ? `: ${s.inks.join(', ')}` : ''}` : t('Composite'));
  }

  private fillPresets(): void {
    const saved = Object.keys(readPresets()).sort((a, b) => a.localeCompare(b));
    this.preset.setOptions([{ value: CUSTOM_PRESET, label: CUSTOM_PRESET }, { value: DEFAULT_PRESET, label: DEFAULT_PRESET }, ...saved.map((n) => ({ value: n, label: n }))]);
  }

  private applyPreset(name: string): void {
    if (name === CUSTOM_PRESET) { this.sync(); return; }
    const p = name === DEFAULT_PRESET ? {} : readPresets()[name];
    if (!p) return;
    this.s = { ...DEFAULTS, ...p, printer: this.s.printer };
    if (p.printer !== undefined && this.printerKnown(p.printer)) this.s.printer = p.printer;
    this.write();
    this.printer.set(this.s.printer);
    this.sync();
  }

  private printerKnown(name: string): boolean { return name === '' || Array.from(this.printer.select.options).some((o) => o.value === name); }

  private async save(): Promise<void> {
    const name = ((await promptName('Save Print Preset', '', 'Save')) ?? '').trim();
    if (!name) return;
    if (name === CUSTOM_PRESET || name === DEFAULT_PRESET) { toast('That name is kept for the built-in presets', 'error'); return; }
    this.read();
    const all = readPresets();
    all[name] = { ...this.s };
    writeJson(PRESETS, all);
    this.fillPresets();
    this.preset.set(name);
    this.sync();
    toast(tf('Saved the print preset {name}', { name }));
  }

  private async remove(): Promise<void> {
    const name = this.preset.value;
    const all = readPresets();
    if (!(name in all)) return;
    if (!(await confirmAction('Delete Print Preset', tf('Delete the print preset {name}?', { name }), 'Delete', true))) return;
    delete all[name];
    writeJson(PRESETS, all);
    this.fillPresets();
    this.preset.set(CUSTOM_PRESET);
    this.sync();
  }

  /** The settings as file.print's parameters. */
  private params(): Record<string, unknown> {
    const s = this.s;
    const p: Record<string, unknown> = { copies: s.copies, collate: s.collate };
    if (s.printer) p.printer = s.printer;
    if (s.reverse) p.reverse = true;
    if (s.range === 'range' && s.pages) p.pages = s.pages;
    if (s.paper !== 'auto') p.paper = s.paper;
    if (s.orientation !== 'auto') p.orientation = s.orientation;
    p.scale = s.fit ? 'fit' : s.scale;
    if (s.position !== 'center') p.position = s.position;
    if (s.bleed) p.bleed = true;
    if (this.anyMarks()) {
      p.marks = { crop: s.crop, bleed: s.bleedMarks, registration: s.registration, colorBars: s.colorBars, pageInfo: s.pageInfo, type: s.markType, weight: s.markWeight, offset: s.markOffset };
    }
    if (s.separations) { p.separations = true; if (s.inks.length) p.inks = s.inks; }
    return p;
  }

  private async run(): Promise<void> {
    if (this.running) return;
    this.read();
    if (this.s.range === 'range' && !this.s.pages) { toast('Type the pages to print, for example 1-3, 5', 'error'); this.show('general'); this.pages.focus(); return; }
    if (this.s.separations && this.inkChecks.size && !this.s.inks.length && ![...this.inkChecks.values()].some((c) => c.value)) { toast('Choose at least one ink to print', 'error'); this.show('output'); return; }
    writeJson(LAST, this.s);
    this.running = true;
    setText(this.status, 'Sending to the printer…');
    this.sync();
    const r = await this.ws.runCore('file.print', this.params()) as { printed?: boolean; message?: string; pdf?: string; pages?: number } | undefined;
    this.running = false;
    setText(this.status, '');
    this.sync();
    if (!r) return;
    this.d.close();
    if (r.printed === false) toast(r.pdf ? tf('No print system was found, so the pages were saved as a PDF: {path}', { path: r.pdf }) : t('Saved the pages as PDF'), 'info');
    else toast(r.pages === 1 ? t('Sent 1 page to the printer') : tf('Sent {n} pages to the printer', { n: r.pages ?? 0 }), 'info');
  }
}
