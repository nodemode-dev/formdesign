import '../styles/link.css';
import { editor, friendly } from '../editor/editor';
import { api, engine } from '../engine/client';
import { Dialog } from '../ui/dialogs';
import { el, patchList, q, setDisabled, setHidden, setText } from '../ui/dom';
import { t, tf } from '../ui/i18n';
import type { MenuItem } from '../ui/menu';
import { wantsNativeMenus } from '../ui/native-menu';
import { toast } from '../ui/toast';
import type { Workspace } from '../ui/workspace';

interface Takes { kind: string; formats: string[] }
interface App { app: string; name: string; running: boolean; installed: boolean; ready: boolean; takes: Takes[] }
interface Parcel {
  id: string; from: string; name: string; kind: string; title: string; format: string; returned: boolean; document: string;
  canOpen: boolean; canPlace: boolean; canReplace: boolean; wantsBack: boolean;
}
interface Sent { name: string; title: string; running: boolean }
interface State { ready: boolean; apps: App[]; parcels: Parcel[]; sendBack: { name: string } | null }
interface Placed { loaded?: string; choose?: number }

const message = (err: unknown): string => friendly((err as Error).message);
const FORMATS: Array<{ what: string; kind: string; format: string; label: string }> = [
  { what: 'selection', kind: 'vector', format: 'svg', label: 'Drawing (SVG)' },
  { what: 'selection', kind: 'picture', format: 'png', label: 'Picture (PNG)' },
  { what: 'page', kind: 'vector', format: 'svg', label: 'Drawing (SVG)' },
  { what: 'page', kind: 'picture', format: 'png', label: 'Picture (PNG)' },
  { what: 'page', kind: 'layout', format: 'pdf', label: 'PDF' },
  { what: 'document', kind: 'layout', format: 'idml', label: 'Editable layout (IDML)' },
  { what: 'document', kind: 'layout', format: 'pdf', label: 'PDF' },
];

class SendDialog {
  private readonly d = new Dialog(t('Send To'), 420);
  private readonly app = el<HTMLSelectElement>('<select class="cv-select"></select>');
  private readonly what = el<HTMLSelectElement>('<select class="cv-select"></select>');
  private readonly as = el<HTMLSelectElement>('<select class="cv-select"></select>');
  private readonly ok: HTMLButtonElement;
  private apps: App[] = [];

  constructor(private readonly send: (app: App, body: Record<string, unknown>) => Promise<boolean>) {
    this.d.field(t('App'), this.app);
    this.d.field(t('Send'), this.what);
    this.d.field(t('As'), this.as);
    this.d.button(t('Cancel'), 'ghost', () => this.d.close());
    this.ok = this.d.button(t('Send'), 'primary', () => void this.go());
    this.app.addEventListener('change', () => this.fillWhat());
    this.what.addEventListener('change', () => this.fillAs());
  }

  open(apps: App[]): void {
    this.apps = apps.filter((a) => a.ready);
    if (!this.apps.length) { toast('No other Form app on this computer can take work from FormDesign yet.'); return; }
    this.app.replaceChildren(...this.apps.map((a) => new Option(a.running ? a.name : tf('{name} (Open First)', { name: a.name }), a.app)));
    this.fillWhat();
    this.d.open(this.app);
  }

  private get chosen(): App | undefined { return this.apps.find((a) => a.app === this.app.value); }

  private rows(): typeof FORMATS {
    const takes = this.chosen?.takes ?? [];
    return FORMATS.filter((f) => takes.some((x) => x.kind === f.kind && x.formats.includes(f.format)) && (f.what !== 'selection' || !!editor.selection?.items?.length));
  }

  private fillWhat(): void {
    const names: Record<string, string> = { selection: t('Selection'), page: t('Current Page'), document: t('Document') };
    const had = this.what.value;
    const list = [...new Set(this.rows().map((r) => r.what))];
    this.what.replaceChildren(...list.map((w) => new Option(names[w], w)));
    if (list.includes(had)) this.what.value = had;
    this.fillAs();
  }

  private fillAs(): void {
    const rows = this.rows().filter((r) => r.what === this.what.value);
    this.as.replaceChildren(...rows.map((r) => new Option(t(r.label), `${r.kind}/${r.format}`)));
    setDisabled(this.ok, !rows.length);
  }

  private async go(): Promise<void> {
    const app = this.chosen;
    if (!app) return;
    const [kind, format] = this.as.value.split('/');
    setDisabled(this.ok, true);
    if (await this.send(app, { what: this.what.value, kind, format })) this.d.close();
    setDisabled(this.ok, false);
  }
}

class PageDialog {
  private readonly d = new Dialog(t('Choose a Page'), 360);
  private readonly page = el<HTMLInputElement>('<input class="cv-input" type="number" min="1" step="1">');
  private readonly note = el('<p class="cv-note"></p>');
  private resolve: ((n: number | null) => void) | null = null;

  constructor() {
    this.d.body.appendChild(this.note);
    this.d.field(t('Page'), this.page);
    this.d.button(t('Cancel'), 'ghost', () => this.d.close());
    this.d.button(t('Place'), 'primary', () => this.done());
    this.page.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); this.done(); } });
    this.d.onClose = () => { const r = this.resolve; this.resolve = null; r?.(null); };
  }

  ask(pages: number): Promise<number | null> {
    this.page.max = String(pages);
    this.page.value = '1';
    setText(this.note, tf('This PDF has {n} pages. Choose the one to place.', { n: pages }));
    this.d.open(this.page);
    return new Promise((r) => { this.resolve = r; });
  }

  private done(): void {
    const n = Math.round(Number(this.page.value));
    if (!(n >= 1 && n <= Number(this.page.max))) { this.page.focus(); return; }
    const r = this.resolve;
    this.resolve = null;
    this.d.close();
    r?.(n - 1);
  }
}

class Link {
  private apps: App[] = [];
  private parcels: Parcel[] = [];
  private back: { name: string } | null = null;
  private target: { name: string; app: string } | null = null;
  private readonly busy = new Set<string>();
  private readonly known = new Set<string>();
  readonly submenu: { label: string; items: MenuItem[] } = { label: 'Send To', items: ['ui.link.none'] };
  private readonly host = el('<div class="fl-notices" role="region" aria-live="polite"></div>');
  private dialog: SendDialog | null = null;
  private pages: PageDialog | null = null;
  private timer = 0;
  private asked = 0;

  constructor(private readonly ws: Workspace) {
    this.host.setAttribute('aria-label', t('Work from other Form apps'));
    document.body.appendChild(this.host);
    ws.addCommands(
      { id: 'ui.link.none', label: 'No Other Form App Found', enabled: () => false, run: () => undefined },
      { id: 'ui.link.sendAs', label: 'Choose What to Send…', enabled: () => editor.hasDoc && this.apps.some((a) => a.ready), run: () => (this.dialog ??= new SendDialog((a, b) => this.send(a, b))).open(this.apps) },
      { id: 'ui.link.editIn', label: () => (this.target ? tf('Edit in {name}', { name: this.target.name }) : t('Edit in Another App')), enabled: () => !!this.target, run: () => this.editIn() },
      { id: 'ui.link.back', label: () => (this.back ? tf('Send Back to {name}', { name: this.back.name }) : t('Send Back')), enabled: () => !!this.back && editor.hasDoc, run: () => this.sendBack() },
    );
    ws.addMenuItems({ menu: 'File', items: [this.submenu, 'ui.link.back'], at: 'start' });
    ws.addMenuItems({ menu: 'Object', items: ['ui.link.editIn'], at: 'end' });
    engine.on('link', (m: { apps: App[]; parcels: Parcel[] }) => this.take(m.apps, m.parcels));
    editor.on('ready', () => void this.load());
    editor.on('docs', () => { void this.askBack(); this.paint(); });
    editor.on('selection', () => this.askEditor());
    editor.on('docs', () => this.askEditor());
  }

  private async load(): Promise<void> {
    try {
      const s = await api<State>('/link');
      this.back = s.sendBack;
      this.take(s.apps, s.parcels);
    } catch { }
  }

  private async askBack(): Promise<void> {
    try { this.back = (await api<{ sendBack: State['sendBack'] }>('/link/back')).sendBack; } catch { this.back = null; }
  }

  private askEditor(): void {
    window.clearTimeout(this.timer);
    const items = editor.selection?.items ?? [];
    const turn = ++this.asked;
    if (items.length !== 1 || !editor.hasDoc) { this.target = null; return; }
    this.timer = window.setTimeout(async () => {
      let found: { name: string; app: string } | null = null;
      try { found = (await api<{ editor: { name: string; app: string } | null }>(`/link/editor?item=${items[0]}`)).editor; } catch { }
      if (turn === this.asked) this.target = found;
    }, 180);
  }

  private take(apps: App[], parcels: Parcel[]): void {
    const key = apps.map((a) => a.app).join(), had = this.apps.map((a) => a.app).join();
    this.apps = apps;
    this.parcels = parcels;
    for (const a of apps) {
      if (this.known.has(a.app)) continue;
      this.known.add(a.app);
      this.ws.addCommands({ id: `ui.link.to.${a.app}`, label: () => { const x = this.apps.find((y) => y.app === a.app); return !x || x.running ? x?.name ?? a.name : tf('{name} (Open First)', { name: x.name }); },
        enabled: () => editor.hasDoc && this.apps.some((x) => x.app === a.app), run: () => { const x = this.apps.find((y) => y.app === a.app); return x ? this.send(x, {}) : undefined; } });
    }
    this.submenu.items = apps.length ? [...apps.map((a) => `ui.link.to.${a.app}`), '-', 'ui.link.sendAs'] : ['ui.link.none'];
    if (key !== had && wantsNativeMenus()) editor.emit('commands');
    this.paint();
  }

  private async opened(app: { app: string; name: string }, running: boolean): Promise<void> {
    if (running) return;
    toast(tf('Opening {name}…', { name: app.name }));
    await api('/link/open-app', { json: { app: app.app } });
  }

  private told(r: Sent): void {
    toast(tf('Sent {title} to {name}. Open it there.', { title: r.title, name: r.name }));
  }

  private async send(app: App, body: Record<string, unknown>): Promise<boolean> {
    try {
      await this.opened(app, app.running);
      this.told(await api<Sent>('/link/send', { json: { to: app.app, page: this.ws.viewport.currentPage(), ...body } }));
      return true;
    } catch (err) { toast(message(err), 'error'); return false; }
  }

  private async editIn(): Promise<void> {
    const to = this.target, item = editor.selection?.items?.[0];
    if (!to || item === undefined) return;
    try {
      await this.opened(to, !!this.apps.find((a) => a.app === to.app)?.running);
      this.told(await api<Sent>('/link/edit', { json: { item } }));
    } catch (err) { toast(message(err), 'error'); }
  }

  private async sendBack(): Promise<void> {
    try { this.told(await api<Sent>('/link/back', { method: 'POST' })); } catch (err) { toast(message(err), 'error'); }
  }

  private paint(): void {
    patchList<Parcel>(this.host, this.parcels.slice(0, 4), {
      key: (p) => p.id,
      create: (p) => {
        const n = el('<section class="cv-toast fl-notice"><p class="fl-title"></p><p class="fl-from"></p><div class="fl-acts"><button class="cv-btn cv-btn-primary" type="button" data-do="replace">Replace</button><button class="cv-btn" type="button" data-do="open">Open</button><button class="cv-btn" type="button" data-do="place">Place</button><button class="cv-btn cv-btn-ghost" type="button" data-do="decline">Decline</button></div></section>');
        n.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-do]'); if (b) void this.act(p.id, b.dataset.do as string); });
        this.fill(n, p);
        return n;
      },
      update: (n, p) => this.fill(n, p),
    });
  }

  private fill(n: HTMLElement, p: Parcel): void {
    setText(q(n, '.fl-title'), p.title);
    setText(q(n, '.fl-from'), p.returned && p.document ? tf('{name} sent this back for {document}.', { name: p.name, document: p.document }) : tf('From {name}', { name: p.name }));
    const on = (what: string, shown: boolean, able: boolean): void => { const b = q<HTMLButtonElement>(n, `[data-do="${what}"]`); setHidden(b, !shown); setDisabled(b, !able || this.busy.has(p.id)); };
    on('replace', p.canReplace, true);
    on('open', p.canOpen, true);
    on('place', p.canPlace, editor.hasDoc);
    on('decline', true, true);
  }

  private async act(id: string, what: string): Promise<void> {
    if (this.busy.has(id)) return;
    this.busy.add(id);
    this.paint();
    try {
      if (what === 'place') { if (!(await this.place(id))) return; } else await api(`/link/parcels/${id}/${what}`, { method: 'POST' });
      this.parcels = this.parcels.filter((p) => p.id !== id);
      if (what === 'open') window.dispatchEvent(new Event('formdesign:opened'));
      if (what === 'open' || what === 'replace') { editor.refreshMeta(); void this.askBack(); }
    } catch (err) {
      toast(message(err), 'error');
    } finally {
      this.busy.delete(id);
      this.paint();
    }
  }

  private async place(id: string): Promise<boolean> {
    let r = await api<Placed>(`/link/parcels/${id}/place`, { json: {} });
    if (r.choose) {
      const page = await (this.pages ??= new PageDialog()).ask(r.choose);
      if (page === null) return false;
      r = await api<Placed>(`/link/parcels/${id}/place`, { json: { page } });
    }
    editor.schedule();
    this.ws.setHint('Click or drag to place the loaded content');
    return true;
  }
}

export function installLink(ws: Workspace): void { new Link(ws); }
