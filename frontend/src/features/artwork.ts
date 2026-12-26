import { editor, friendly, type Rect4 } from '../editor/editor';
import { engine } from '../engine/client';
import { signed } from '../engine/window-key';
import { holdShortcuts } from '../ui/dialogs';
import { el } from '../ui/dom';
import { language, t, tf } from '../ui/i18n';
import { toast } from '../ui/toast';
import type { Workspace } from '../ui/workspace';
import { loadDrawing, type DrawingEditor, type DrawingFonts, type DrawingOptions } from './artwork/library';
import '../styles/artwork.css';

interface Source {
  kind: 'artwork' | 'objects' | 'frame';
  id?: number;
  ids?: number[];
  svg?: string | null;
  doc?: string | null;
  width: number;
  height: number;
  rect?: Rect4;
  at?: number[];
}

const FONT_KEYS = /"(?:font|family|fontFamily)":"([^"\\]{1,120})"/g;
const FONT_ATTR = /font-family\s*[=:]\s*["']?\s*['"]?([^"';,>]{1,120})/g;

/** The layout's own fonts in the drawing editor: a family's faces are loaded the first time something asks for it. */
class Fonts implements DrawingFonts {
  private list: string[] = [];
  private readonly styles = new Map<string, string[]>();
  private readonly asked = new Set<string>();
  private readonly added: FontFace[] = [];

  async open(used: Iterable<string>): Promise<void> {
    this.list = (await engine.call<string[]>('fonts.families').then((r) => r.result).catch(() => null)) ?? [];
    await Promise.all([...used].filter((f) => this.list.includes(f)).slice(0, 24).map((f) => this.load(f)));
  }

  families(): string[] { return this.list; }
  aliasesOf(): string { return ''; }
  stylesOf(family: string): string[] {
    void this.load(family);
    return this.styles.get(family) ?? ['Regular'];
  }

  private async load(family: string): Promise<void> {
    if (this.asked.has(family)) return;
    this.asked.add(family);
    const styles = (await engine.call<string[]>('fonts.styles', { family }).then((r) => r.result).catch(() => null)) ?? [];
    if (styles.length) this.styles.set(family, styles);
    const plain = styles.filter((s) => /^(?:Regular|Italic|Bold|Bold Italic)$/.test(s));
    await Promise.all((plain.length ? plain : styles.slice(0, 1)).map(async (style) => {
      const face = new FontFace(family, `url(${signed(`/api/core/font?family=${encodeURIComponent(family)}&style=${encodeURIComponent(style)}`)})`, { weight: /Bold/.test(style) ? '700' : '400', style: /Italic/.test(style) ? 'italic' : 'normal' });
      try { document.fonts.add(await face.load()); this.added.push(face); } catch { }
    }));
  }

  close(): void { for (const f of this.added) document.fonts.delete(f); }
}

function fontsIn(text: string): Set<string> {
  const out = new Set<string>();
  for (const re of [FONT_KEYS, FONT_ATTR]) for (const m of text.matchAll(re)) out.add(m[1].trim());
  return out;
}

/** The drawing's size in points: the editor works in points and writes them as the view box. */
function sizeOf(svg: string, fallback: { width: number; height: number }): { width: number; height: number } {
  const box = /<svg\b[^>]*?\bviewBox\s*=\s*["']\s*[-\d.e]+[\s,]+[-\d.e]+[\s,]+([\d.e]+)[\s,]+([\d.e]+)/i.exec(svg);
  const width = Number(box?.[1]), height = Number(box?.[2]);
  return width > 0 && height > 0 ? { width, height } : { width: fallback.width, height: fallback.height };
}

class ArtworkEditor {
  private live: { root: HTMLElement; fonts: Fonts; drawing: DrawingEditor | null; doc: number | null } | null = null;

  constructor(private readonly ws: Workspace) {
    window.addEventListener('beforeunload', (e) => { if (this.live && !('__TAURI_INTERNALS__' in window)) e.preventDefault(); });
    ws.commands.hold = (id) => {
      const d = this.live?.drawing?.engine;
      if (!this.live) return false;
      if (id === 'ui.undo') d?.undo();
      else if (id === 'ui.redo') d?.redo();
      else if (id === 'edit.copy') d?.copy();
      else if (id === 'edit.cut') d?.cut();
      else if (id === 'edit.paste') d?.paste();
      else if (id === 'edit.selectAll') d?.selectAll();
      return true;
    };
  }

  async create(): Promise<void> {
    if (!editor.hasDoc || this.live) return;
    const items = editor.selection?.items ?? [];
    const picked = items.length === 1 ? await editor.exec<Source>('artwork.source', { ids: items }, true) : undefined;
    if (picked?.kind === 'frame' && picked.width >= 8 && picked.height >= 8) { await this.open(picked); return; }
    const page = this.ws.viewport.currentPage(), info = editor.layout?.pages.find((p) => p.abs === page);
    const wide = info ? info.rect[2] - info.rect[0] : 612, tall = info ? info.rect[3] - info.rect[1] : 792;
    const width = Math.round(Math.min(360, wide * 0.8)), height = Math.round(Math.min(240, tall * 0.8));
    await this.open({ kind: 'frame', ids: [], width, height }, { page, spread: info?.spread ?? 0 });
  }

  async edit(id?: number): Promise<void> {
    if (!editor.hasDoc || this.live) return;
    const ids = id === undefined ? editor.selection?.items ?? [] : [id];
    if (!ids.length) { toast(t('Select artwork, or the objects to turn into artwork.'), 'error'); return; }
    const source = await editor.exec<Source>('artwork.source', { ids });
    if (source) await this.open(source);
  }

  private async open(source: Source, place: Record<string, unknown> = {}): Promise<void> {
    if (this.live) return;
    const root = el(`<div class="fd-artwork" role="dialog" aria-modal="true" aria-label="${t('Artwork')}"></div>`), fonts = new Fonts();
    const live = this.live = { root, fonts, drawing: null as DrawingEditor | null, doc: editor.doc?.uid ?? null };
    document.getElementById('overlay-root')?.appendChild(root);
    holdShortcuts(true);
    try {
      const [open] = await Promise.all([loadDrawing(), fonts.open(fontsIn(source.doc ?? source.svg ?? ''))]);
      if (this.live !== live) return;
      if (!open) throw new Error(t('This build of FormDesign has no drawing editor.'));
      const options: DrawingOptions = {
        width: source.width, height: source.height, unit: 'pt', language: language(), fonts, storagePrefix: 'formdesign.artwork.',
        ...(source.doc ? { doc: JSON.parse(source.doc) as unknown } : source.svg ? { svg: source.svg } : {}),
        onDone: (r) => void this.done(source, place, r.svg, r.doc),
        onCancel: () => this.close(),
      };
      live.drawing = open(root, options);
    } catch (err) {
      this.close();
      toast(tf('The drawing editor did not open: {reason}', { reason: friendly((err as Error).message) }), 'error');
    }
  }

  private async done(source: Source, place: Record<string, unknown>, svg: string, doc: unknown): Promise<void> {
    const live = this.live;
    if (!live) return;
    if (source.kind !== 'objects' && live.drawing && live.drawing.engine.current?.history.canUndo === false) { this.close(); return; }
    if (live.doc !== (editor.doc?.uid ?? null)) {
      const at = editor.docs.findIndex((d) => d.uid === live.doc);
      if (at < 0) { toast(t('The document this artwork belongs to was closed.'), 'error'); return; }
      await editor.activate(at);
    }
    const params = { svg, doc: JSON.stringify(doc), ...sizeOf(svg, source) };
    const r = source.kind === 'artwork'
      ? await editor.exec('artwork.edit', { id: source.id, ...params })
      : await editor.exec('artwork.new', { ...params, ...place, name: t('Artwork'), ...(source.ids?.length ? { ids: source.ids } : {}), ...(source.at ? { at: source.at } : source.rect ? { rect: source.rect } : {}) });
    if (r !== undefined) this.close();
  }

  private close(): void {
    const live = this.live;
    if (!live) return;
    this.live = null;
    live.drawing?.destroy();
    live.fonts.close();
    live.root.remove();
    holdShortcuts(false);
    this.ws.viewport.refreshOverlays();
  }
}

export function installArtwork(ws: Workspace): void {
  const artwork = new ArtworkEditor(ws);
  ws.override('artwork.new', () => { void artwork.create(); });
  ws.override('artwork.edit', (p) => { void artwork.edit(typeof p?.id === 'number' ? p.id : undefined); });
}
