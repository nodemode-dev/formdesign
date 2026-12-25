/** Updates in the desktop app, looked for at start and from Help > Check for Updates. A new version is downloaded
 *  first; the question about unsaved documents comes after that, so nothing typed during the download is lost when
 *  FormDesign restarts. At start only a waiting update is mentioned. */

import { confirmAction } from './dialogs';
import { tf } from './i18n';
import { toast } from './toast';

interface UpdateReport { status: 'available' | 'current' | 'unconfigured' | 'failed'; version: string | null; error: string | null }

let busy = false;

export async function checkForUpdates(mayClose: () => Promise<boolean>, atStart = false): Promise<void> {
  if (busy) return;
  busy = true;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    let report: UpdateReport;
    try { report = await invoke<UpdateReport>('check_for_update'); } catch (e) { report = { status: 'failed', version: null, error: String(e) }; }
    if (atStart && report.status !== 'available') return;
    if (report.status === 'unconfigured') toast(tf('This build has no update key configured, so it cannot check for updates.', {}));
    else if (report.status === 'current') toast(tf('FormDesign is up to date.', {}));
    else if (report.status === 'failed') toast(tf('Could not check for updates: {error}', { error: report.error ?? '' }), 'error');
    else if (await confirmAction('Update available', tf('FormDesign {version} is available. Install it and restart?', { version: report.version ?? '' }), 'Install and Restart')) {
      try {
        await invoke('download_update');
        if (await mayClose()) await invoke('install_update');
      } catch (e) {
        toast(tf('Could not install the update: {error}', { error: String(e) }), 'error');
      }
    }
  } finally {
    busy = false;
  }
}
