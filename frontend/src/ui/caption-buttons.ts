import { q, setClass, setHidden, setTitle } from './dom';
import { icon } from './icons';

export const wantsCustomTitleBar = (): boolean => '__TAURI_INTERNALS__' in window && !/Mac/.test(navigator.platform);
export const onLinuxDesktop = (): boolean => wantsCustomTitleBar() && /Linux/.test(navigator.platform);

type Win = ReturnType<typeof import('@tauri-apps/api/window').getCurrentWindow>;
type Edge = 'North' | 'South' | 'East' | 'West' | 'NorthEast' | 'NorthWest' | 'SouthEast' | 'SouthWest';
export interface TitlebarState { own: boolean; desktop: boolean; setting: boolean }
const EDGES: Edge[] = ['North', 'South', 'East', 'West', 'NorthEast', 'NorthWest', 'SouthEast', 'SouthWest'];
let shown: CaptionButtons | null = null;
export const titlebarControl = (): CaptionButtons | null => shown;

export class CaptionButtons {
  private readonly box = document.createElement('div');
  private readonly edges = document.createElement('div');
  private win: Promise<Win> | null = null;
  private on = document.documentElement.classList.contains('has-own-titlebar');
  private maximized = false;
  readonly state: TitlebarState = { own: this.on, desktop: false, setting: false };

  constructor(private readonly header: HTMLElement) {
    this.box.className = 'cv-caption';
    this.box.hidden = !this.on;
    this.edges.className = 'fd-resize-edges';
    this.edges.setAttribute('aria-hidden', 'true');
    this.edges.innerHTML = EDGES.map((d) => `<div class="fd-resize" data-dir="${d}"></div>`).join('');
    this.edges.addEventListener('mousedown', (e) => {
      const edge = e.target instanceof Element ? e.target.closest<HTMLElement>('[data-dir]') : null;
      if (!edge || e.button !== 0) return;
      e.preventDefault();
      void this.use((w) => w.startResizeDragging(edge.dataset.dir as Edge));
    });
    if (onLinuxDesktop()) document.body.append(this.edges);
    shown = this;
    this.box.innerHTML =
      `<button class="cv-caption-btn" type="button" data-cap="min" title="Minimize" aria-label="Minimize">${icon('capMin', 16)}</button>` +
      `<button class="cv-caption-btn" type="button" data-cap="max" title="Maximize" aria-label="Maximize">${icon('capMax', 16)}</button>` +
      `<button class="cv-caption-btn is-close" type="button" data-cap="close" title="Close" aria-label="Close">${icon('close', 16)}</button>`;
    header.append(this.box);
    if ('__TAURI_INTERNALS__' in window) for (const n of header.querySelectorAll('.cv-menubar, .cv-zoom')) n.setAttribute('data-tauri-drag-region', '');
    this.box.addEventListener('click', (e) => {
      const b = e.target instanceof Element ? e.target.closest<HTMLElement>('[data-cap]') : null;
      if (b) void this.act(b.dataset.cap ?? '');
    });
    window.addEventListener('resize', () => { if (this.on) void this.look(); });
    if (this.on) void this.look();
    if (wantsCustomTitleBar()) void this.ask('titlebar_get');
  }

  get active(): boolean { return this.on; }

  async useDesktopTitlebar(on: boolean): Promise<void> { await this.ask('titlebar_set', { desktop: on }); }

  private async ask(cmd: string, args?: Record<string, unknown>): Promise<void> {
    try {
      const core = await import('@tauri-apps/api/core');
      Object.assign(this.state, await core.invoke<TitlebarState>(cmd, args));
    } catch { return; }
    this.apply(this.state.own);
  }

  private apply(want: boolean): void {
    if (want === this.on) return;
    this.on = want;
    setHidden(this.box, !want);
    const root = document.documentElement;
    setClass(root, 'has-caption-buttons', want);
    setClass(root, 'has-own-titlebar', want);
    setClass(root, 'has-resize-edges', want && onLinuxDesktop());
    if (want) void this.look();
  }

  private async use<T>(run: (w: Win) => Promise<T>): Promise<T | undefined> {
    try {
      this.win ??= import('@tauri-apps/api/window').then((m) => m.getCurrentWindow());
      return await run(await this.win);
    } catch { return undefined; }
  }

  private async act(what: string): Promise<void> {
    if (what === 'min') await this.use((w) => w.minimize());
    else if (what === 'max') { await this.use((w) => w.toggleMaximize()); await this.look(); }
    else if (what === 'close') await this.use((w) => w.close());
  }

  private async look(): Promise<void> {
    const now = !!(await this.use((w) => w.isMaximized()));
    if (now === this.maximized && this.box.dataset.shown) return;
    this.maximized = now;
    this.box.dataset.shown = '1';
    const b = q<HTMLElement>(this.box, '[data-cap="max"]');
    b.innerHTML = icon(now ? 'capRestore' : 'capMax', 16);
    setTitle(b, now ? 'Restore' : 'Maximize');
    b.setAttribute('aria-label', now ? 'Restore' : 'Maximize');
  }
}
