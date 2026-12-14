/** What the desktop shell hands the window: files dropped on the window (with their paths, so a dropped .fdes saves
 *  back to the same file), files the system opens with FormDesign (double-click, Open With, the Dock icon, a launcher's
 *  arguments) and the request to quit, which the window answers after asking about unsaved documents. In a browser
 *  none of this exists and the page's own drop and beforeunload handling stays in charge. */

export const inDesktop = (): boolean => '__TAURI_INTERNALS__' in window;

export interface DesktopHooks {
  /** Paths of layout documents to open, in order. */
  open(paths: string[]): Promise<void>;
  /** Paths of other files (text, pictures, PDFs to lay out, folders) for Make. */
  make(paths: string[]): Promise<void>;
  /** Asks about unsaved documents; true when FormDesign may close. */
  quit(): Promise<boolean>;
  /** Shows or hides the drop overlay. */
  over(on: boolean): void;
}

const QUIT_EVENT = 'formdesign://quit-requested';
const OPEN_EVENT = 'formdesign://open-files';
export const LAYOUT_DOCS = /\.(fdes|fdoc|idml|pdf|pub|qxd|qxp|pmd|p65|pm6|pm5|pm4|pm3|pt5|pt6|dxf|dwg|indd|indt|indb|inx)$/i;
const DROP_LAYOUT = /\.(fdes|fdoc|idml|pub|qxd|qxp|pmd|p65|pm6|pm5|pm4|pm3|pt5|pt6|dxf|dwg|indd|indt|indb|inx)$/i;

let quitting = false;

export async function quitDesktop(hooks: DesktopHooks): Promise<void> {
  if (quitting) return;
  quitting = true;
  try {
    if (!(await hooks.quit())) return;
    const core = await import('@tauri-apps/api/core');
    await core.invoke('quit_now');
  } finally {
    quitting = false;
  }
}

export async function wireDesktop(hooks: DesktopHooks): Promise<void> {
  if (!inDesktop()) return;
  const core = await import('@tauri-apps/api/core');
  const event = await import('@tauri-apps/api/event');
  const webview = await import('@tauri-apps/api/webview');
  await event.listen(QUIT_EVENT, () => {
    void core.invoke('quit_ack').catch(() => undefined);
    void quitDesktop(hooks);
  });
  await event.listen<string[]>(OPEN_EVENT, (e) => void hooks.open(e.payload.filter((p) => LAYOUT_DOCS.test(p))));
  await webview.getCurrentWebview().onDragDropEvent((e) => {
    const p = e.payload;
    if (p.type === 'enter' || p.type === 'over') { hooks.over(true); return; }
    hooks.over(false);
    if (p.type !== 'drop' || !p.paths.length) return;
    const docs = p.paths.filter((x) => DROP_LAYOUT.test(x));
    const rest = p.paths.filter((x) => !DROP_LAYOUT.test(x));
    if (docs.length) void hooks.open(docs);
    if (rest.length) void hooks.make(rest);
  });
  const waiting = await core.invoke<string[]>('window_ready').catch(() => [] as string[]);
  if (waiting.length) await hooks.open(waiting.filter((p) => LAYOUT_DOCS.test(p)));
}
