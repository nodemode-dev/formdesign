import { setClass } from './dom';

export interface KeyMenu {
  readonly isOpen: boolean;
  items(): HTMLButtonElement[];
  deepest(): KeyMenu;
  openSubAt(row: HTMLElement): KeyMenu | null;
  leave(): boolean;
  close(): void;
}

export interface KeyBar {
  buttons(): HTMLButtonElement[];
  openIndex(): number;
  menu(i: number): KeyMenu;
  open(i: number): void;
  close(): void;
  blocked(): boolean;
  taken(e: KeyboardEvent): boolean;
}

const MAC = /Mac/.test(navigator.platform);
const TYPE_GAP = 700;
const LETTER = /\S/;
const inMenu = (n: Element | null): boolean => !!n?.closest('.cv-menu');
const active = (): HTMLElement | null => (document.activeElement instanceof HTMLElement && document.activeElement !== document.body ? document.activeElement : null);
const initial = (b: HTMLElement): string => (b.textContent ?? '').trim().charAt(0).toLowerCase();
const inTerminal = (e: Event): boolean => e.target instanceof Element && !!e.target.closest('.xterm');

let typed = '';
let typedAt = 0;

function stop(e: KeyboardEvent): void {
  e.preventDefault();
  e.stopPropagation();
}

function openRow(menu: KeyMenu, row: HTMLButtonElement): void {
  const sub = menu.openSubAt(row);
  if (sub) sub.items()[0]?.focus(); else row.click();
}

function walk(e: KeyboardEvent, root: KeyMenu, step: (dir: 1 | -1) => void): void {
  const cur = root.deepest(), items = cur.items(), at = items.findIndex((n) => n === document.activeElement);
  const go = (i: number): void => { if (items.length) items[(i + items.length) % items.length].focus(); };
  if (e.key === 'ArrowDown') { stop(e); go(at + 1); }
  else if (e.key === 'ArrowUp') { stop(e); go(at < 0 ? -1 : at - 1); }
  else if (e.key === 'Home') { stop(e); go(0); }
  else if (e.key === 'End') { stop(e); go(-1); }
  else if (e.key === 'ArrowRight') { stop(e); const sub = at >= 0 ? cur.openSubAt(items[at]) : null; if (sub) sub.items()[0]?.focus(); else step(1); }
  else if (e.key === 'ArrowLeft') { stop(e); if (!cur.leave()) step(-1); }
  else if ((e.key === 'Enter' || e.key === ' ') && at >= 0) { stop(e); openRow(cur, items[at]); }
  else if (e.key === 'Escape') { stop(e); if (!cur.leave()) root.close(); }
  else if (e.key === 'Tab') { stop(e); root.close(); }
  else if (e.key.length === 1 && LETTER.test(e.key) && !e.shiftKey) {
    stop(e);
    const now = performance.now(), word = now - typedAt < TYPE_GAP ? typed + e.key.toLowerCase() : e.key.toLowerCase();
    typed = word;
    typedAt = now;
    const from = word.length === 1 ? at + 1 : Math.max(0, at);
    for (let k = 0; k < items.length; k++) {
      const n = items[(from + k) % items.length];
      if ((n.querySelector('.cv-menu-label')?.textContent ?? '').trim().toLowerCase().startsWith(word)) { n.focus(); break; }
    }
  }
}

export function standaloneKeys(menu: KeyMenu): () => void {
  let back: HTMLElement | null = null;
  document.addEventListener('keydown', (e) => {
    if (!menu.isOpen || e.ctrlKey || e.metaKey || e.altKey) return;
    if (!inMenu(document.activeElement)) back = active();
    walk(e, menu, () => undefined);
  }, true);
  return () => {
    const to = back;
    back = null;
    if (!inMenu(document.activeElement)) return;
    if (to?.isConnected) to.focus(); else active()?.blur();
  };
}

export class MenuBarKeys {
  private back: HTMLElement | null = null;
  private barBack: HTMLElement | null = null;
  private altLone = false;
  private moving = false;

  constructor(private readonly bar: KeyBar) {
    document.addEventListener('keydown', (e) => this.down(e), true);
    document.addEventListener('keyup', (e) => this.up(e), true);
    document.addEventListener('pointerdown', () => this.forgetAlt(), true);
    document.addEventListener('wheel', () => this.forgetAlt(), { capture: true, passive: true });
    window.addEventListener('blur', () => this.forgetAlt());
  }

  closed(): void {
    if (this.moving) return;
    const back = this.back;
    this.back = null;
    if (!inMenu(document.activeElement)) return;
    if (back?.isConnected) back.focus(); else active()?.blur();
  }

  private forgetAlt(): void {
    this.altLone = false;
    setClass(document.documentElement, 'is-menu-mnemonics', false);
  }

  private shown(): number[] {
    return this.bar.buttons().map((b, i) => (b.offsetParent ? i : -1)).filter((i) => i >= 0);
  }

  private open(i: number): void {
    const from = active();
    if (from && !inMenu(from)) this.back = this.bar.buttons().includes(from as HTMLButtonElement) ? this.barBack : from;
    this.moving = true;
    this.bar.open(i);
    this.moving = false;
    this.barBack = null;
    this.bar.menu(i).items()[0]?.focus();
  }

  private up(e: KeyboardEvent): void {
    if (e.key !== 'Alt') return;
    const lone = this.altLone, shown = this.shown();
    this.forgetAlt();
    if (!lone || this.bar.openIndex() >= 0 || this.bar.blocked() || !shown.length) return;
    e.preventDefault();
    const from = active(), buttons = this.bar.buttons();
    if (from && !buttons.includes(from as HTMLButtonElement)) this.barBack = from;
    buttons[shown[0]].focus();
  }

  private leaveBar(): void {
    const back = this.barBack;
    this.barBack = null;
    if (back?.isConnected) back.focus(); else active()?.blur();
  }

  private onBar(e: KeyboardEvent, at: number, shown: number[], buttons: HTMLButtonElement[]): boolean {
    const focus = (k: number): void => buttons[shown[(k + shown.length) % shown.length]].focus();
    const pos = shown.indexOf(at);
    if (e.key === 'ArrowRight') { stop(e); focus(pos + 1); return true; }
    if (e.key === 'ArrowLeft') { stop(e); focus(pos - 1); return true; }
    if (e.key === 'Home') { stop(e); focus(0); return true; }
    if (e.key === 'End') { stop(e); focus(-1); return true; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp' || e.key === 'Enter' || e.key === ' ') { stop(e); this.open(at); return true; }
    if (e.key === 'Escape') { stop(e); this.leaveBar(); return true; }
    if (e.key.length !== 1 || !LETTER.test(e.key)) return false;
    const hit = shown.find((i) => initial(buttons[i]) === e.key.toLowerCase());
    if (hit !== undefined) { stop(e); this.open(hit); }
    return true;
  }

  private down(e: KeyboardEvent): void {
    const at = this.bar.openIndex();
    if (e.key === 'Alt') {
      if (!e.repeat && !MAC && at < 0 && !this.bar.blocked() && !e.ctrlKey && !e.metaKey && !e.shiftKey && !inTerminal(e) && this.shown().length) {
        this.altLone = true;
        setClass(document.documentElement, 'is-menu-mnemonics', true);
      }
      return;
    }
    this.altLone = false;
    if (at >= 0) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (!this.back && !inMenu(document.activeElement)) this.back = active();
      const step = (dir: 1 | -1): void => { const s = this.shown(); if (s.length) this.open(s[(s.indexOf(at) + dir + s.length) % s.length]); };
      walk(e, this.bar.menu(at), step);
      return;
    }
    if (this.bar.blocked() || e.ctrlKey || e.metaKey || e.shiftKey || inTerminal(e)) return;
    const shown = this.shown(), buttons = this.bar.buttons();
    if (!shown.length) return;
    const on = buttons.findIndex((b) => b === document.activeElement);
    if (on >= 0 && !e.altKey && this.onBar(e, on, shown, buttons)) return;
    if (e.key === 'F10' && !e.altKey && !this.bar.taken(e)) { stop(e); this.open(shown[0]); return; }
    if (!e.altKey || MAC || !/^Key[A-Z]$/.test(e.code) || this.bar.taken(e)) return;
    const letter = e.code.slice(3).toLowerCase(), hit = shown.find((i) => initial(buttons[i]) === letter);
    if (hit === undefined) return;
    stop(e);
    this.open(hit);
  }
}
