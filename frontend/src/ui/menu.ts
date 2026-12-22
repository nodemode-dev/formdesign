import { el, q, setClass, setDisabled, setText } from './dom';
import { icon } from './icons';
import { comboOf, type Commands } from './commands';
import { anyDialogOpen } from './dialogs';
import { MenuBarKeys, standaloneKeys } from './menu-keys';
import { rootZoom } from './ui-scale';

/** A command id, a separator, or a submenu of further items. */
export type MenuItem = string | '-' | SubMenu;
export interface SubMenu { label: string; items: MenuItem[] }
const isSub = (i: MenuItem): i is SubMenu => typeof i === 'object';
const MENU_SHARE = 0.75, MENU_PAD = 4;
const viewW = (): number => window.innerWidth / rootZoom();
const viewH = (): number => window.innerHeight / rootZoom();
const local = (r: DOMRect): DOMRect => { const z = rootZoom(); return z === 1 ? r : new DOMRect(r.x / z, r.y / z, r.width / z, r.height / z); };
const menuCap = (top: number): number => Math.max(0, Math.min(Math.floor(viewH() * MENU_SHARE), Math.floor(viewH() - top - MENU_PAD)));
const barFloor = (): number => { const bar = document.querySelector('.cv-menubar'); const r = bar ? local(bar.getBoundingClientRect()) : null; return r && r.height > 0 ? r.bottom + MENU_PAD : MENU_PAD; };

export class PopupMenu {
  readonly panel: HTMLElement;
  private readonly list: HTMLElement;
  private rows: Array<{ id: string; node: HTMLButtonElement }> = [];
  private subs: Array<{ sub: SubMenu; node: HTMLButtonElement; menu: PopupMenu }> = [];
  private seps: HTMLElement[] = [];
  private key = '';
  private openSub: PopupMenu | null = null;
  private subTop = 0;
  private floor: number | null = null;
  private readonly focusBack: (() => void) | null = null;
  onClose: (() => void) | null = null;

  constructor(private readonly commands: Commands, private readonly parent: PopupMenu | null = null, standalone = false) {
    this.panel = el('<div class="cv-menu" role="menu" hidden><div class="cv-menu-list" role="none"></div><div class="cv-menu-more" aria-hidden="true"><svg viewBox="0 0 12 8"><path d="M1.5 1.5 6 6l4.5-4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div>');
    this.list = q(this.panel, '.cv-menu-list');
    document.getElementById('overlay-root')?.appendChild(this.panel);
    this.panel.addEventListener('contextmenu', (e) => e.preventDefault());
    // A scrolled menu moves its rows, so a submenu opened beside one would no longer line up.
    this.list.addEventListener('scroll', () => { if (this.list.scrollTop !== this.subTop) this.closeSub(); this.showMore(); }, { passive: true });
    // A menu opened on its own (the layers' right-click menu) closes on a press anywhere outside it; the menubar's
    // menus are closed by the menubar, which also owns their buttons.
    if (standalone) document.addEventListener('pointerdown', (e) => { if (this.isOpen && !this.contains(e.target as Node)) this.close(); }, true);
    if (standalone) this.focusBack = standaloneKeys(this);
  }

  get isOpen(): boolean { return !this.panel.hidden; }

  /** Whether `t` is inside this menu or any submenu open from it. */
  contains(t: Node): boolean { return this.panel.contains(t) || !!this.openSub?.contains(t); }

  setItems(items: MenuItem[]): void {
    const key = JSON.stringify(items);
    if (key === this.key) return;
    this.key = key;
    this.closeSub();
    for (const s of this.subs) s.menu.panel.remove();
    this.list.textContent = '';
    this.rows = [];
    this.subs = [];
    this.seps = [];
    for (const item of items) {
      if (item === '-') { const s = el('<div class="cv-menu-sep"></div>'); this.seps.push(s); this.list.appendChild(s); continue; }
      if (isSub(item)) {
        const node = el<HTMLButtonElement>(`<button class="cv-menu-item cv-menu-sub" role="menuitem" aria-haspopup="menu" type="button"><span class="cv-menu-check"></span><span class="cv-menu-label"></span><span class="cv-menu-keys">${icon('chevronRight', 12)}</span></button>`);
        setText(q(node, '.cv-menu-label'), item.label);
        const menu = new PopupMenu(this.commands, this);
        menu.setItems(item.items);
        node.addEventListener('pointerenter', () => this.showSub(menu, node));
        node.addEventListener('click', () => this.showSub(menu, node));
        this.subs.push({ sub: item, node, menu });
        this.list.appendChild(node);
        continue;
      }
      const cmd = this.commands.get(item);
      if (!cmd) continue;
      const node = el<HTMLButtonElement>(`<button class="cv-menu-item" role="menuitem" type="button"><span class="cv-menu-check">${icon('check', 14)}</span><span class="cv-menu-label"></span><span class="cv-menu-keys"></span></button>`);
      setText(q(node, '.cv-menu-keys'), this.commands.keyLabel(cmd));
      node.addEventListener('pointerenter', () => this.closeSub());
      node.addEventListener('click', () => { this.root().close(); this.commands.run(item); });
      this.rows.push({ id: item, node });
      this.list.appendChild(node);
    }
  }

  items(): HTMLButtonElement[] { return Array.from(this.list.children).filter((n): n is HTMLButtonElement => n instanceof HTMLButtonElement && !n.disabled); }

  deepest(): PopupMenu { let m: PopupMenu = this; while (m.openSub?.isOpen) m = m.openSub; return m; }

  openSubAt(row: HTMLElement): PopupMenu | null {
    const s = this.subs.find((x) => x.node === row);
    if (!s) return null;
    this.showSub(s.menu, row);
    return s.menu;
  }

  leave(): boolean {
    const p = this.parent;
    if (!p) return false;
    const row = p.subs.find((x) => x.menu === this)?.node;
    p.closeSub();
    row?.focus();
    return true;
  }

  private root(): PopupMenu { let m: PopupMenu = this; while (m.parent) m = m.parent; return m; }

  private showSub(menu: PopupMenu, row: HTMLElement): void {
    if (this.openSub === menu && menu.isOpen) return;
    this.closeSub();
    this.openSub = menu;
    this.subTop = this.list.scrollTop;
    setClass(row, 'is-open', true);
    menu.onClose = () => setClass(row, 'is-open', false);
    menu.openBeside(local(row.getBoundingClientRect()));
  }

  private closeSub(): void {
    const s = this.openSub;
    this.openSub = null;
    s?.close();
  }

  /** Refreshes labels, checks and enabled states, then shows the menu at `x, y`, kept within the window; a menu taller
   *  than the window scrolls. */
  openAt(clientX: number, clientY: number): void {
    const z = rootZoom(), x = clientX / z, y = clientY / z, vw = viewW(), vh = viewH();
    this.floor = barFloor();
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    this.panel.style.maxHeight = `${menuCap(this.floor)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    // As native menus: below and right of the pointer when it fits, otherwise above or to the left of it, so the
    // pointer sits at a corner and never over an item (clamping alone could put a submenu under it, opening it).
    const fitsRight = x + w <= vw - 4, fitsBelow = y + h <= vh - 4;
    const left = Math.max(4, Math.min(fitsRight ? x : x - w, vw - w - 4));
    const top = Math.max(this.floor, Math.min(fitsBelow ? y : y - h, vh - h - 4));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(top)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  openUnder(clientX: number, clientY: number): void {
    const z = rootZoom(), x = clientX / z, y = clientY / z;
    this.floor = y;
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    this.panel.style.maxHeight = `${menuCap(y)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth;
    const left = Math.max(MENU_PAD, Math.min(x, viewW() - w - MENU_PAD));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(y)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  /** A submenu beside its row: to the right, or to the left when the right has no room. */
  private openBeside(row: DOMRect): void {
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    const floor = this.root().floor, pad = MENU_PAD;
    this.panel.style.maxHeight = floor === null ? '' : `${menuCap(floor)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    const right = row.right - 2, left = row.left - w + 2, vw = viewW();
    const x = right + w <= vw - pad ? right : Math.max(pad, Math.min(left, vw - w - pad));
    const y = Math.max(floor ?? pad, Math.min(row.top - pad, viewH() - h - pad));
    this.panel.style.left = `${Math.round(x)}px`;
    this.panel.style.top = `${Math.round(y)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  private showMore(instant = false): void {
    const l = this.list;
    const more = this.root().floor !== null && !this.panel.hidden && l.scrollHeight - l.clientHeight - l.scrollTop > 1;
    if (instant) setClass(this.panel, 'no-fade', true);
    setClass(this.panel, 'has-more', more);
    if (instant) { void getComputedStyle(this.panel.lastElementChild ?? this.panel).opacity; setClass(this.panel, 'no-fade', false); }
  }

  update(): void {
    if (this.panel.hidden) return;
    this.refresh();
    this.openSub?.update();
  }

  private refresh(): void {
    for (const r of this.rows) {
      const cmd = this.commands.get(r.id);
      if (!cmd) continue;
      setText(q(r.node, '.cv-menu-label'), this.commands.label(cmd));
      setText(q(r.node, '.cv-menu-keys'), this.commands.keyLabel(cmd));
      setDisabled(r.node, !this.commands.enabled(cmd));
      setClass(r.node, 'is-checked', !!cmd.checked?.());
    }
  }

  close(): void {
    this.closeSub();
    if (this.panel.hidden) return;
    this.panel.hidden = true;
    this.focusBack?.();
    this.onClose?.();
  }
}

/** A menubar menu; `items` may be a function, resolved each time the menu opens (File's Open Recent section). */
export interface MenuDef { label: string; items: MenuItem[] | (() => MenuItem[]) }

const itemsOf = (def: MenuDef): MenuItem[] => (typeof def.items === 'function' ? def.items() : def.items);

export class MenuBar {
  private readonly menus: Array<{ btn: HTMLButtonElement; menu: PopupMenu; def: MenuDef }> = [];
  private openIndex = -1;
  private readonly keys: MenuBarKeys;

  constructor(host: HTMLElement, commands: Commands, defs: MenuDef[]) {
    defs.forEach((def, i) => {
      const btn = el<HTMLButtonElement>('<button class="cv-menu-btn" type="button" aria-haspopup="menu"></button>');
      btn.textContent = def.label;
      host.appendChild(btn);
      const menu = new PopupMenu(commands);
      menu.setItems(itemsOf(def));
      menu.onClose = () => { if (this.openIndex === i) { this.openIndex = -1; setClass(btn, 'is-open', false); } this.keys.closed(); };
      btn.addEventListener('pointerdown', (e) => { if (e.button !== 0) return; e.preventDefault(); if (this.openIndex === i) this.close(); else this.open(i); });
      btn.addEventListener('pointerenter', () => { if (this.openIndex >= 0 && this.openIndex !== i) this.open(i); });
      this.menus.push({ btn, menu, def });
    });
    document.addEventListener('pointerdown', (e) => {
      if (this.openIndex < 0) return;
      const m = this.menus[this.openIndex];
      const t = e.target as Node;
      if (!m.menu.contains(t) && !m.btn.contains(t)) this.close();
    }, true);
    window.addEventListener('blur', () => this.close());
    window.addEventListener('resize', () => this.close());
    this.keys = new MenuBarKeys({
      buttons: () => this.menus.map((m) => m.btn),
      openIndex: () => this.openIndex,
      menu: (i) => this.menus[i].menu,
      open: (i) => this.open(i),
      close: () => this.close(),
      blocked: anyDialogOpen,
      taken: (e) => !!commands.forCombo(comboOf(e)),
    });
  }

  get isOpen(): boolean { return this.openIndex >= 0; }
  onBeforeOpen: (() => void) | null = null;

  refreshOpen(): void {
    if (this.openIndex >= 0) this.menus[this.openIndex].menu.update();
  }

  open(i: number): void {
    this.close();
    this.onBeforeOpen?.();
    const m = this.menus[i];
    m.menu.setItems(itemsOf(m.def));
    const b = m.btn.getBoundingClientRect();
    this.openIndex = i;
    setClass(m.btn, 'is-open', true);
    m.menu.openUnder(b.left, b.bottom + 4 * rootZoom());
  }

  close(): void {
    if (this.openIndex < 0) return;
    const m = this.menus[this.openIndex];
    this.openIndex = -1;
    setClass(m.btn, 'is-open', false);
    m.menu.close();
  }
}
