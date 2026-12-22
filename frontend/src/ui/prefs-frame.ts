export interface PrefsFrame { opened(): void; closed(): void }
export interface PrefsFrameParts { scrim: HTMLElement; frame: HTMLElement; head: HTMLElement; nav: HTMLElement; spotKey: string; close(): void }

const REACH = 48;
const HEAD_H = 44;
const FOCUSABLE = ['button', 'input', 'select', 'textarea', 'a[href]', '[tabindex]'].join(',');

export function prefsFrame(p: PrefsFrameParts): PrefsFrame {
  let offset = { x: 0, y: 0 }, spot = { x: 0, y: 0 };
  try {
    const at = JSON.parse(localStorage.getItem(p.spotKey) ?? 'null') as { x?: unknown; y?: unknown } | null;
    if (at && Number.isFinite(at.x) && Number.isFinite(at.y)) spot = { x: Number(at.x), y: Number(at.y) };
  } catch { spot = { x: 0, y: 0 }; }
  const zoom = (): number => (p.frame.offsetWidth ? p.frame.getBoundingClientRect().width / p.frame.offsetWidth : 1);
  const moveTo = (x: number, y: number): void => {
    const r = p.frame.getBoundingClientRect(), z = zoom();
    if (!r.width) return;
    const left = r.left / z - offset.x, top = r.top / z - offset.y, w = r.width / z;
    const nx = Math.min(Math.max(x, REACH - w - left), window.innerWidth / z - REACH - left);
    const ny = Math.min(Math.max(y, -top), window.innerHeight / z - HEAD_H - top);
    offset = { x: nx, y: ny };
    p.frame.style.translate = nx || ny ? `${nx}px ${ny}px` : '';
  };
  const expanded = (on: boolean): void => {
    for (const b of Array.from(document.querySelectorAll('[data-prefs-open]'))) if (b.getAttribute('aria-expanded') !== String(on)) b.setAttribute('aria-expanded', String(on));
  };

  p.head.style.userSelect = 'none';
  p.head.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || (e.target instanceof Element && e.target.closest('button, input, label'))) return;
    const at = { ...offset }, sx = e.clientX, sy = e.clientY, z = zoom();
    p.head.setPointerCapture(e.pointerId);
    const move = (ev: PointerEvent): void => moveTo(at.x + (ev.clientX - sx) / z, at.y + (ev.clientY - sy) / z);
    const up = (): void => {
      p.head.removeEventListener('pointermove', move);
      p.head.removeEventListener('pointerup', up);
      p.head.removeEventListener('pointercancel', up);
      spot = { ...offset };
      try { localStorage.setItem(p.spotKey, JSON.stringify(spot)); } catch { return; }
    };
    p.head.addEventListener('pointermove', move);
    p.head.addEventListener('pointerup', up);
    p.head.addEventListener('pointercancel', up);
  });
  window.addEventListener('resize', () => { if (!p.scrim.hidden) moveTo(offset.x, offset.y); });

  p.nav.addEventListener('keydown', (e) => {
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp' && e.key !== 'Home' && e.key !== 'End') return;
    e.preventDefault();
    const tabs = (Array.from(p.nav.children) as HTMLElement[]).filter((b) => !b.hidden);
    if (!tabs.length) return;
    const at = tabs.findIndex((b) => b.classList.contains('is-active'));
    const next = e.key === 'Home' ? tabs[0] : e.key === 'End' ? tabs[tabs.length - 1] : tabs[(at + (e.key === 'ArrowDown' ? 1 : tabs.length - 1)) % tabs.length];
    next.click();
    next.focus();
  });

  p.scrim.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === ',') { e.preventDefault(); e.stopPropagation(); p.close(); return; }
    if (e.key !== 'Tab') return;
    const items = Array.from(p.frame.querySelectorAll<HTMLElement>(FOCUSABLE)).filter((n) => n.offsetParent !== null && n.tabIndex >= 0);
    const first = items[0], last = items[items.length - 1];
    if (!first) return;
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }, true);

  return {
    opened: () => { offset = { x: 0, y: 0 }; p.frame.style.translate = ''; moveTo(spot.x, spot.y); expanded(true); },
    closed: () => expanded(false),
  };
}
