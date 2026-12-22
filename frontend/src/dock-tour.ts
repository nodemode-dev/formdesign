import { DOCK_KEY } from './dock-adapter';

export interface TourStore { read(): Promise<boolean>; write(seen: boolean): Promise<unknown> }

let store: TourStore | null = null;
let seen: boolean | null = null;

function local(): Record<string, unknown> {
  try { const v: unknown = JSON.parse(localStorage.getItem(DOCK_KEY) ?? 'null'); return v && typeof v === 'object' ? v as Record<string, unknown> : {}; } catch { return {}; }
}

export async function loadDockTour(from: TourStore): Promise<void> {
  store = from;
  try {
    const kept = await from.read();
    if (seen !== null) return;
    seen = kept || local().seen === true;
    if (seen && !kept) await from.write(true);
  } catch { return; }
}

export const dockTourDue = (): boolean => seen === false;

export function setDockTourSeen(on: boolean): void {
  seen = on;
  if (!on) {
    const { seen: _old, ...rest } = local();
    try { localStorage.setItem(DOCK_KEY, JSON.stringify(rest)); } catch { void 0; }
  }
  void store?.write(on).catch(() => undefined);
}
