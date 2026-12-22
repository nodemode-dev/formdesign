import { api } from '../engine/client';
import { el, q, setChecked, setClass, setHidden, setText } from '../ui/dom';
import { enhanceSelect } from '../ui/dropdown';
import { toast } from '../ui/toast';

export interface ProviderRow {
  id: string; kind: 'preset' | 'custom'; name: string; base_url: string; model: string; editable: boolean; local: boolean;
  key: { present: boolean; last4: string | null; kept: 'keychain' | 'file' | null };
}

export interface AiSettings {
  enabled: boolean; active: string; activeName: string; model: string; providers: ProviderRow[]; configured: boolean; imageConfigured: boolean;
  image: { provider: string; model: string; baseUrl: string; apiKeySet: boolean; kept: 'keychain' | 'file' | null; defaultUrls: Record<string, string> };
}

export const AI_CHANGED = 'fd:ai-changed';
export const loadAi = (): Promise<AiSettings> => api<AiSettings>('/assistant/settings');

const MODEL_HINT: Record<string, string> = { 'opencode-zen': 'claude-sonnet-4-6', anthropic: 'claude-sonnet-4-5', openai: 'gpt-4.1', ollama: 'llama3.2-vision' };
const IMAGE_HINT: Record<string, string> = { openai: 'gpt-image-1', stability: 'core' };
const KEPT: Record<string, string> = { keychain: 'in the system keychain', file: "in an encrypted file in FormDesign's data folder" };

/** Preferences > AI: one page, built once. Keys are typed here and sent once; the engine keeps them and only says whether one is set. */
export class AiPage {
  readonly root = el(`<div class="fd-pr-ai">
    <section class="cv-prefs-group">
      <h3 class="cv-prefs-label">Assistant and AI helpers</h3>
      <p class="cv-note">Off by default. When on, the Assistant panel, Generate Alt Text, Auto Style (model path), Generate Image and AI Expand send text or pictures to the provider you choose below. Nothing is sent while this is off.</p>
      <label class="cv-opt"><input class="fa-on" type="checkbox"><span>Turn on AI features</span></label>
    </section>
    <section class="cv-prefs-group">
      <h3 class="cv-prefs-label">Language model</h3>
      <p class="cv-note">OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama and LM Studio are ready to use, and Add a provider takes any other that speaks the OpenAI chat API. OpenCode sends each model to the endpoint it answers on. Ollama and LM Studio run on this computer or at any address you give. Alt text needs a model that can read images.</p>
      <label class="fa-row"><span>Provider</span><select class="cv-select fa-provider" aria-label="Provider"></select></label>
      <label class="fa-row fa-namerow" hidden><span>Name</span><input class="cv-input fa-name" type="text" autocomplete="off" spellcheck="false"></label>
      <label class="fa-row"><span>Model</span><span class="fa-keywrap"><input class="cv-input fa-model" type="text" autocomplete="off" spellcheck="false" list="fa-models"><button class="cv-btn fa-ask-models" type="button">List models</button></span></label>
      <datalist id="fa-models"></datalist>
      <label class="fa-row"><span>Base URL</span><input class="cv-input fa-url" type="text" autocomplete="off" spellcheck="false"></label>
      <label class="fa-row"><span>API key</span><span class="fa-keywrap"><input class="cv-input fa-key" type="password" autocomplete="new-password" spellcheck="false"><span class="fa-keystate"></span><button class="cv-btn fa-keyclear" type="button">Remove</button></span></label>
      <p class="cv-note fa-kept"></p>
      <div class="fa-actions"><button class="cv-btn fa-add" type="button">Add a provider</button><button class="cv-btn fa-remove" type="button" hidden>Remove this provider</button></div>
    </section>
    <section class="cv-prefs-group">
      <h3 class="cv-prefs-label">Images</h3>
      <p class="cv-note">For Generate Image and AI Expand. An OpenAI compatible images endpoint (generations and edits with a mask) or a Stability compatible one. A blank key and address here use the language model's when it is OpenAI compatible.</p>
      <label class="fa-row"><span>Provider</span><select class="cv-select fa-iprovider" aria-label="Image provider"><option value="openai">OpenAI compatible</option><option value="stability">Stability compatible</option></select></label>
      <label class="fa-row"><span>Model</span><input class="cv-input fa-imodel" type="text" autocomplete="off" spellcheck="false"></label>
      <label class="fa-row"><span>Base URL</span><input class="cv-input fa-iurl" type="text" autocomplete="off" spellcheck="false"></label>
      <label class="fa-row"><span>API key</span><span class="fa-keywrap"><input class="cv-input fa-ikey" type="password" autocomplete="new-password" spellcheck="false"><span class="fa-ikeystate"></span><button class="cv-btn fa-ikeyclear" type="button">Remove</button></span></label>
    </section>
    <section class="cv-prefs-group">
      <div class="fa-actions"><button class="cv-btn cv-btn-primary fa-save" type="button">Save</button><button class="cv-btn fa-test" type="button">Test the model</button><span class="fa-result"></span></div>
    </section>
  </div>`);
  private cur: AiSettings | null = null;
  private shown = '';
  private readonly on = q<HTMLInputElement>(this.root, '.fa-on');
  private readonly pick = q<HTMLSelectElement>(this.root, '.fa-provider');

  constructor() {
    for (const s of Array.from(this.root.querySelectorAll<HTMLSelectElement>('select'))) enhanceSelect(s);
    this.on.addEventListener('change', () => void this.save({ enabled: this.on.checked }, false));
    this.pick.addEventListener('change', () => { if (this.pick.value !== this.shown) void this.save({ ...this.form(), active: this.pick.value }, false); });
    q(this.root, '.fa-iprovider').addEventListener('change', () => this.hints());
    q(this.root, '.fa-save').addEventListener('click', () => void this.save(this.form(), true));
    q(this.root, '.fa-keyclear').addEventListener('click', () => void this.save({ provider: { id: this.shown, clearKey: true } }, true));
    q(this.root, '.fa-ikeyclear').addEventListener('click', () => void this.save({ image: { clearKey: true } }, true));
    q(this.root, '.fa-test').addEventListener('click', () => void this.test());
    q(this.root, '.fa-ask-models').addEventListener('click', () => void this.models());
    q(this.root, '.fa-add').addEventListener('click', () => void this.save({ ...this.form(), addCustom: { name: 'My provider' } }, false));
    q(this.root, '.fa-remove').addEventListener('click', () => void this.save({ removeCustom: this.shown }, true));
  }

  private f(sel: string): HTMLInputElement { return q<HTMLInputElement>(this.root, sel); }

  private row(): ProviderRow | undefined { return this.cur?.providers.find((p) => p.id === this.shown); }

  private form(): Record<string, unknown> {
    const key = this.f('.fa-key').value.trim(), ikey = this.f('.fa-ikey').value.trim();
    const row = this.row();
    return {
      enabled: this.on.checked,
      ...(row ? { provider: { id: row.id, model: this.f('.fa-model').value, ...(row.editable ? { base_url: this.f('.fa-url').value } : {}), ...(row.kind === 'custom' ? { name: this.f('.fa-name').value } : {}), ...(key ? { apiKey: key } : {}) } } : {}),
      image: { provider: q<HTMLSelectElement>(this.root, '.fa-iprovider').value, model: this.f('.fa-imodel').value, baseUrl: this.f('.fa-iurl').value, ...(ikey ? { apiKey: ikey } : {}) },
    };
  }

  private options(rows: ProviderRow[]): void {
    const have = Array.from(this.pick.options);
    rows.forEach((p, i) => {
      let o = have[i];
      if (!o) { o = document.createElement('option'); this.pick.appendChild(o); }
      if (o.value !== p.id) o.value = p.id;
      const label = p.kind === 'custom' ? `${p.name || 'My provider'} (your own)` : p.name;
      if (o.textContent !== label) o.textContent = label;
    });
    for (const o of have.slice(rows.length)) o.remove();
  }

  private hints(): void {
    const c = this.cur;
    const ip = q<HTMLSelectElement>(this.root, '.fa-iprovider').value;
    this.f('.fa-model').placeholder = MODEL_HINT[this.shown] ?? 'Model id, or List models';
    this.f('.fa-url').placeholder = this.row()?.kind === 'custom' ? 'https://example.com/v1' : '';
    this.f('.fa-imodel').placeholder = IMAGE_HINT[ip] ?? '';
    this.f('.fa-iurl').placeholder = c?.image.defaultUrls[ip] ?? '';
  }

  private async models(): Promise<void> {
    const out = q(this.root, '.fa-result');
    const list = q(this.root, '#fa-models');
    setText(out, 'Asking the provider for its models...');
    try {
      await api('/assistant/settings', { json: this.form() });
      this.f('.fa-key').value = '';
      await this.load();
      const r = await api<{ models: Array<{ id: string }> }>(`/assistant/providers/${encodeURIComponent(this.shown)}/models`);
      const have = Array.from(list.children) as HTMLOptionElement[];
      r.models.forEach((m, i) => {
        let o = have[i];
        if (!o) { o = document.createElement('option'); list.appendChild(o); }
        if (o.value !== m.id) o.value = m.id;
      });
      for (const o of have.slice(r.models.length)) o.remove();
      setText(out, r.models.length ? `${r.models.length} models: pick one in the Model field.` : 'The provider listed no models; type the model id.');
    } catch (e) { setText(out, (e as Error).message); }
  }

  async load(): Promise<void> {
    try { this.cur = await loadAi(); } catch (e) { setText(q(this.root, '.fa-result'), (e as Error).message); return; }
    const c = this.cur;
    setChecked(this.on, c.enabled);
    const moved = this.shown !== c.active;
    const sync = (sel: string, v: string): void => { const n = this.f(sel); if (n.value !== v && (moved || document.activeElement !== n)) n.value = v; };
    const selv = (sel: string, v: string): void => { const n = q<HTMLSelectElement>(this.root, sel); if (n.value !== v) { n.value = v; n.dispatchEvent(new Event('change')); } };
    this.options(c.providers);
    this.shown = c.active;
    if (this.pick.value !== c.active) this.pick.value = c.active;
    const row = this.row();
    selv('.fa-iprovider', c.image.provider);
    sync('.fa-model', row?.model ?? ''); sync('.fa-url', row?.base_url ?? ''); sync('.fa-name', row?.kind === 'custom' ? row.name : '');
    sync('.fa-imodel', c.image.model); sync('.fa-iurl', c.image.baseUrl);
    this.f('.fa-url').readOnly = !row?.editable;
    setHidden(q(this.root, '.fa-namerow'), row?.kind !== 'custom');
    setHidden(q(this.root, '.fa-remove'), row?.kind !== 'custom');
    if (moved) setText(q(this.root, '.fa-result'), '');
    this.keyState('.fa-keystate', '.fa-keyclear', '.fa-key', !!row?.key.present, row?.key.last4 ?? null);
    this.keyState('.fa-ikeystate', '.fa-ikeyclear', '.fa-ikey', c.image.apiKeySet, null);
    const where = row?.key.kept ?? c.image.kept;
    setText(q(this.root, '.fa-kept'), where ? `Keys are kept ${KEPT[where]}, never in a document or a project file, and are sent only to the provider's own address.` : row?.local ? 'A provider on this computer or your own network may need no key.' : 'Keys are kept in the system keychain, or where there is none in an encrypted file in FormDesign\'s data folder.');
    this.hints();
  }

  private keyState(stateSel: string, clearSel: string, inputSel: string, set: boolean, last4: string | null): void {
    setText(q(this.root, stateSel), set ? (last4 ? `Set, ends ${last4}` : 'Set') : 'Not set');
    setClass(q(this.root, stateSel), 'is-set', set);
    (q(this.root, clearSel) as HTMLButtonElement).hidden = !set;
    this.f(inputSel).placeholder = set ? 'Set. Type a new key to replace it' : 'Paste the key';
  }

  private async save(body: Record<string, unknown>, say: boolean): Promise<void> {
    try {
      await api('/assistant/settings', { json: body });
      this.f('.fa-key').value = '';
      this.f('.fa-ikey').value = '';
      await this.load();
      document.dispatchEvent(new CustomEvent(AI_CHANGED));
      if (say) toast('AI settings saved');
    } catch (e) { toast((e as Error).message, 'error'); await this.load(); }
  }

  private async test(): Promise<void> {
    const out = q(this.root, '.fa-result');
    setText(out, 'Asking the model...');
    try {
      await api('/assistant/settings', { json: this.form() });
      this.f('.fa-key').value = '';
      this.f('.fa-ikey').value = '';
      await this.load();
      const r = await api<{ reply: string }>('/assistant/test', { json: {} });
      setText(out, `The model answered: ${r.reply}`);
      document.dispatchEvent(new CustomEvent(AI_CHANGED));
    } catch (e) { setText(out, (e as Error).message); }
  }
}
