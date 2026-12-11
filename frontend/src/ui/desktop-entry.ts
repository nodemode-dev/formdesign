import { toast } from './toast';

export interface EntryStatus { outcome: string; appimage: boolean; enabled: boolean; path: string }

const TOLD = 'formdesign.desktopEntryTold';
let known: Promise<EntryStatus | null> | null = null;

async function call<T>(name: string, args?: Record<string, unknown>): Promise<T | null> {
  if (!('__TAURI_INTERNALS__' in window)) return null;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    return await invoke<T>(name, args);
  } catch {
    return null;
  }
}

export function entryStatus(): Promise<EntryStatus | null> {
  known ??= call<EntryStatus>('desktop_entry_status');
  return known;
}

export async function setEntry(on: boolean): Promise<boolean> {
  const done = await call<unknown>('desktop_entry_set', { on });
  known = null;
  await entryStatus();
  return done !== null;
}

export function announceEntry(): void {
  void entryStatus().then((s) => {
    if (s?.outcome !== 'added' || sessionStorage.getItem(TOLD)) return;
    sessionStorage.setItem(TOLD, '1');
    toast('FormDesign was added to your applications menu. You can remove it now or turn this off at any time in Preferences.', 'info', {
      label: 'Remove',
      run: () => void setEntry(false).then((ok) => toast(ok ? 'FormDesign was removed from your applications menu.' : 'FormDesign could not change your applications menu.', ok ? 'info' : 'error')),
    });
  });
}
