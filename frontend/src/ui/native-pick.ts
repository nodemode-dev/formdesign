import { inDesktop } from './desktop-session';

type Invoke = (cmd: string, args?: Record<string, unknown>) => Promise<unknown>;

export const PICTURE_ACCEPT = '.jpg,.jpeg,.jpe,.png,.gif,.webp,.bmp,.tif,.tiff,.psd,.pdf';

export async function pickPaths(title: string, accept: string, multiple = false): Promise<string[] | null> {
  const invoke = inDesktop() ? (window as unknown as { __TAURI_INTERNALS__?: { invoke?: Invoke } }).__TAURI_INTERNALS__?.invoke : undefined;
  if (!invoke) return null;
  const listed = accept.split(',').map((x) => x.replace(/^\./, ''));
  const extensions = /Linux/.test(navigator.platform) ? [...listed, ...listed.map((x) => x.toUpperCase())] : listed;
  try {
    const got = await invoke('plugin:dialog|open', { options: { title, multiple, filters: [{ name: title, extensions }] } });
    if (!got) return [];
    return (Array.isArray(got) ? got : [got]).map(String);
  } catch {
    return null;
  }
}
