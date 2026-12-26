import '../styles/link.css';
import { editor, friendly } from '../editor/editor';
import { api } from '../engine/client';
import { confirmAction, Dialog } from '../ui/dialogs';
import { el, patchList, q, setText } from '../ui/dom';
import { t, tf } from '../ui/i18n';
import { toast } from '../ui/toast';
import type { Workspace } from '../ui/workspace';

interface Page { index: number; width: number; height: number; unit: string }
interface Scan { token: string; name: string; pages: Page[]; warnings: string[]; fonts: string[] }
interface Status { installed: boolean; canInstall: boolean }

const message = (err: unknown): string => friendly((err as Error).message);

class DrawingDialog {
  private readonly d = new Dialog(t('Place a Drawing'), 520);
  private readonly note = el('<p class="cv-note"></p>');
  private readonly list = el('<div class="fdr-pages" role="group"></div>');
  private readonly ok: HTMLButtonElement;
  private readonly urls = new Map<string, string>();
  private scan: Scan | null = null;
  private picked = 0;
  private resolve: ((n: number | null) => void) | null = null;

  constructor() {
    this.list.setAttribute('aria-label', t('Pages'));
    this.d.body.append(this.note, this.list);
    this.d.button(t('Cancel'), 'ghost', () => this.d.close());
    this.ok = this.d.button(t('Place'), 'primary', () => this.done(this.picked));
    this.d.onClose = () => this.done(null);
    this.list.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest<HTMLElement>('.fdr-page'); if (b) { this.picked = Number(b.dataset.page); this.paint(); } });
    this.list.addEventListener('dblclick', (e) => { if ((e.target as HTMLElement).closest('.fdr-page')) this.done(this.picked); });
  }

  ask(scan: Scan): Promise<number | null> {
    this.scan = scan;
    this.picked = 0;
    setText(this.note, tf('{name} has {n} pages. Choose the one to place.', { name: scan.name, n: scan.pages.length }));
    this.paint();
    this.d.open(this.ok);
    return new Promise((r) => { this.resolve = r; });
  }

  private done(n: number | null): void {
    const r = this.resolve;
    this.resolve = null;
    if (this.d.isOpen) this.d.close();
    for (const u of this.urls.values()) URL.revokeObjectURL(u);
    this.urls.clear();
    r?.(n);
  }

  private paint(): void {
    const scan = this.scan;
    if (!scan) return;
    patchList<Page>(this.list, scan.pages, {
      key: (p) => `${scan.token}:${p.index}`,
      create: (p) => {
        const n = el('<button class="fdr-page" type="button"><img alt=""><span></span></button>');
        n.dataset.page = String(p.index);
        setText(q(n, 'span'), tf('Page {n}', { n: p.index + 1 }));
        n.setAttribute('aria-pressed', String(p.index === this.picked));
        void this.picture(scan, p, q<HTMLImageElement>(n, 'img'));
        return n;
      },
      update: (n, p) => n.setAttribute('aria-pressed', String(p.index === this.picked)),
    });
  }

  private async picture(scan: Scan, p: Page, img: HTMLImageElement): Promise<void> {
    try {
      const url = URL.createObjectURL(await api<Blob>(`/place/drawing/${scan.token}/${p.index}/preview`));
      if (!this.resolve) { URL.revokeObjectURL(url); return; }
      this.urls.set(`${scan.token}:${p.index}`, url);
      img.src = url;
    } catch { }
  }
}

async function readerReady(): Promise<boolean> {
  const s = await api<Status>('/place/drawing');
  if (s.installed) return true;
  if (!s.canInstall) {
    toast('The reader for .cdr and .cmx drawings is not installed, and there is none for this computer yet. Save the drawing as SVG or PDF and place that instead.', 'error');
    return false;
  }
  if (!(await confirmAction(t('Drawing Reader'), t('The reader for .cdr and .cmx drawings is not installed. Download it now? It is a separate free program, kept in your FormDesign folder.'), t('Install')))) return false;
  toast('Installing the drawing reader…');
  return (await api<Status>('/place/drawing/install', { method: 'POST' })).installed;
}

export function installDrawingPlace(ws: Workspace): void {
  let dlg: DrawingDialog | null = null;
  ws.onPlaceFile(async (path) => {
    if (!/\.(cdr|cmx)$/i.test(path) || !editor.hasDoc) return false;
    try {
      if (!(await readerReady())) return true;
      const scan = await api<Scan>('/place/drawing/scan', { json: { path } });
      const page = scan.pages.length > 1 ? await (dlg ??= new DrawingDialog()).ask(scan) : 0;
      if (page === null) return true;
      await api(`/place/drawing/${scan.token}/${page}`, { json: { name: scan.name, many: scan.pages.length > 1 } });
      editor.schedule();
      ws.setHint('Click or drag to place the loaded content');
      if (scan.warnings.length) toast(scan.warnings[0]);
    } catch (err) { toast(message(err), 'error'); }
    return true;
  });
}
