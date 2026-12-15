import { api, engine } from '../engine/client';
import { editor } from '../editor/editor';
import { el, q, setDisabled, setHidden, setText } from '../ui/dom';
import { icon } from '../ui/icons';
import { toast } from '../ui/toast';
import type { Workspace } from '../ui/workspace';
import { registerDockTab } from './agent-dock';
import { AI_CHANGED, loadAi } from './ai-settings';

interface FormPlatform { os: string; form: 'desktop' | 'tablet' | 'phone' }
interface AndroidBridge {
  save(token: string, path: string, name: string, mime: string): void;
  share(token: string, path: string, name: string, mime: string): void;
  termuxState(): string;
  termuxAllow(token: string): void;
  termuxCheck(token: string): void;
  termuxRun(token: string, id: string): void;
}
interface TermuxAgent { id: string; program: string; label: string }
interface TermuxAnswer { installed: boolean; permitted: boolean; answered: boolean; agents: TermuxAgent[]; steps: string[]; note: string }

declare global {
  interface Window {
    __FORM_PLATFORM__?: FormPlatform;
    FormdesignAndroid?: AndroidBridge;
    __formdesignOpen?: (paths: string[]) => void;
    __formdesignAndroidDone?: (token: string, label: string) => void;
  }
}

export const onAndroid = (): boolean => window.__FORM_PLATFORM__?.os === 'android';

const waiting = new Map<string, (label: string) => void>();
let serial = 0;

function call(run: (token: string) => void): Promise<string> {
  const token = `t${++serial}`;
  return new Promise((resolve) => { waiting.set(token, resolve); run(token); });
}

const MIME: Record<string, string> = { fdes: 'application/vnd.formdesign+zip', idml: 'application/vnd.adobe.indesign-idml-package', pdf: 'application/pdf' };
const mimeOf = (path: string): string => MIME[path.split('.').pop()?.toLowerCase() ?? ''] ?? 'application/octet-stream';

function savedPath(): string | null {
  const d = editor.doc;
  if (!d) return null;
  if (!d.path || d.dirty) { toast('Save the document first (File, Save), then send or save a copy of it.', 'error'); return null; }
  return d.path;
}

function termuxPane(host: HTMLElement): void {
  const pane = el(`<div class="fd-termux">
    <p class="cv-note fd-termux-lead">Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. FormDesign lists the ones Termux has and starts them there. Ollama is reached as a provider by its address in Preferences, AI.</p>
    <div class="fd-termux-actions"><button class="cv-btn fd-termux-allow" type="button">Allow Termux commands</button><button class="cv-btn fd-termux-check" type="button">Check Termux</button></div>
    <ol class="fd-steps fd-termux-steps"></ol>
    <p class="cv-note fd-termux-note"></p>
    <div class="fd-termux-list" role="list"></div>
  </div>`);
  host.append(pane);
  const bridge = window.FormdesignAndroid;
  const note = q(pane, '.fd-termux-note'), list = q(pane, '.fd-termux-list'), steps = q(pane, '.fd-termux-steps');
  const allowBtn = q<HTMLButtonElement>(pane, '.fd-termux-allow'), checkBtn = q<HTMLButtonElement>(pane, '.fd-termux-check');
  const show = (a: TermuxAnswer): void => {
    setHidden(allowBtn, !a.installed || a.permitted);
    const rows = Array.from(list.children) as HTMLElement[];
    a.agents.forEach((agent, i) => {
      let row = rows[i];
      if (!row) { row = el('<div class="fd-termux-row" role="listitem"><span></span><button class="cv-btn cv-btn-primary" type="button">Start</button></div>'); list.append(row); q(row, 'button').addEventListener('click', () => void start(row.dataset.id ?? '')); }
      row.dataset.id = agent.id;
      setText(q(row, 'span'), agent.label);
    });
    for (const r of rows.slice(a.agents.length)) r.remove();
    const shownSteps = Array.from(steps.children) as HTMLElement[];
    a.steps.forEach((s, i) => { let li = shownSteps[i]; if (!li) { li = document.createElement('li'); steps.append(li); } setText(li, s); });
    for (const li of shownSteps.slice(a.steps.length)) li.remove();
    setText(note, !a.installed ? 'Termux is not installed. Install it from F-Droid or GitHub, then check again.' : a.answered && !a.agents.length ? 'Termux has none of claude, codex, opencode or grok on its PATH yet. Install one inside Termux, then check again.' : a.note);
  };
  const check = async (): Promise<void> => {
    if (!bridge) return;
    setDisabled(checkBtn, true);
    const said = await call((t) => bridge.termuxCheck(t));
    setDisabled(checkBtn, false);
    try { show(JSON.parse(said) as TermuxAnswer); } catch { setText(note, 'Termux did not answer.'); }
  };
  const start = async (id: string): Promise<void> => {
    if (!bridge || !id) return;
    if (await call((t) => bridge.termuxRun(t, id)) !== 'ok') toast('Termux did not start it. Check the two setup steps, then try again.', 'error');
  };
  allowBtn.addEventListener('click', () => { if (bridge) void call((t) => bridge.termuxAllow(t)).then(() => check()); });
  checkBtn.addEventListener('click', () => void check());
  if (!bridge) { setText(note, 'The Termux bridge is not available in this window.'); return; }
  try {
    const st = JSON.parse(bridge.termuxState()) as { installed: boolean; permission: boolean };
    show({ installed: st.installed, permitted: st.permission, answered: false, agents: [], steps: [], note: st.installed ? 'Check Termux to list the agents it has.' : '' });
  } catch { return; }
  void check();
}

function ollamaPane(host: HTMLElement, ws: Workspace): void {
  const pane = el(`<div class="fd-termux">
    <p class="cv-note">Ollama is reached by its address, on another computer on your network or in Termux on this device. List models asks it which models it has, and Use sets the Assistant to one of them.</p>
    <p class="cv-note fd-ollama-at"></p>
    <div class="fd-termux-actions"><button class="cv-btn fd-ollama-check" type="button">List models</button><button class="cv-btn fd-ollama-edit" type="button">AI Preferences…</button></div>
    <p class="cv-note fd-ollama-note"></p>
    <div class="fd-termux-list" role="list"></div>
  </div>`);
  host.append(pane);
  const at = q(pane, '.fd-ollama-at'), note = q(pane, '.fd-ollama-note'), list = q(pane, '.fd-termux-list');
  const checkBtn = q<HTMLButtonElement>(pane, '.fd-ollama-check');
  const use = async (model: string): Promise<void> => {
    if (!model) return;
    try {
      await api('/assistant/settings', { json: { active: 'ollama', provider: { id: 'ollama', model } } });
      document.dispatchEvent(new CustomEvent(AI_CHANGED));
      toast(`The Assistant now uses ${model} on Ollama`);
    } catch (e) { toast((e as Error).message, 'error'); }
  };
  const shown = (ids: string[]): void => {
    const rows = Array.from(list.children) as HTMLElement[];
    ids.forEach((id, i) => {
      let row = rows[i];
      if (!row) {
        const made = el('<div class="fd-termux-row" role="listitem"><span></span><button class="cv-btn cv-btn-primary" type="button">Use</button></div>');
        q(made, 'button').addEventListener('click', () => void use(made.dataset.id ?? ''));
        list.append(made);
        row = made;
      }
      row.dataset.id = id;
      setText(q(row, 'span'), id);
    });
    for (const r of rows.slice(ids.length)) r.remove();
  };
  const check = async (): Promise<void> => {
    setDisabled(checkBtn, true);
    try {
      const row = (await loadAi()).providers.find((p) => p.id === 'ollama');
      setText(at, row?.base_url ?? '');
      const r = await api<{ models: Array<{ id: string }> }>('/assistant/providers/ollama/models');
      shown(r.models.map((m) => m.id));
      setText(note, r.models.length ? 'Ollama answered. Pick the model the Assistant uses.' : 'Ollama answered but has no models yet. Run ollama pull with a model name where it runs, then list again.');
    } catch (e) {
      shown([]);
      setText(note, (e as Error).message);
    }
    setDisabled(checkBtn, false);
  };
  checkBtn.addEventListener('click', () => void check());
  q(pane, '.fd-ollama-edit').addEventListener('click', () => ws.commands.run('ui.prefsAi'));
  void check();
}

export function installAndroid(ws: Workspace): void {
  if (!onAndroid()) return;
  const root = document.documentElement;
  const reform = (): void => { const f = window.__FORM_PLATFORM__?.form ?? 'desktop'; if (root.getAttribute('data-form') !== f) root.setAttribute('data-form', f); };
  reform();
  window.addEventListener('form-platform', reform);
  window.__formdesignAndroidDone = (token, label) => { const done = waiting.get(token); waiting.delete(token); done?.(label); };
  window.__formdesignOpen = (paths) => { for (const p of paths) void ws.openPath(p); };
  const given = new URLSearchParams(location.search).getAll('open');
  if (given.length) {
    let off: (() => void) | null = null;
    off = engine.on('open', () => { off?.(); off = null; for (const p of given) void ws.openPath(p); });
  }
  const bridge = window.FormdesignAndroid;
  ws.addCommands(
    { id: 'ui.android.saveCopy', label: 'Save a Copy to This Device…', enabled: () => !!editor.doc && !!bridge, run: async () => {
      const path = savedPath();
      if (!path || !bridge) return;
      const name = path.split(/[\\/]/).pop() ?? 'Document.fdes';
      const label = await call((t) => bridge.save(t, path, name, mimeOf(path)));
      if (label) toast(`Saved a copy as ${label}`);
    } },
    { id: 'ui.android.share', label: 'Send a Copy…', enabled: () => !!editor.doc && !!bridge, run: async () => {
      const path = savedPath();
      if (!path || !bridge) return;
      await call((t) => bridge.share(t, path, path.split(/[\\/]/).pop() ?? 'Document.fdes', mimeOf(path)));
    } },
  );
  ws.addMenuItems({ menu: 'File', items: ['ui.android.saveCopy', 'ui.android.share'], at: 'end' });
  registerDockTab({ id: 'termux', label: 'Termux agents', icon: icon('terminal', 14), mount: termuxPane });
  registerDockTab({ id: 'ollama', label: 'Ollama', icon: icon('agent', 14), mount: (host) => ollamaPane(host, ws) });
}
