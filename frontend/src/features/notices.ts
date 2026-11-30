import { api } from '../engine/client';
import { el, q, setText } from '../ui/dom';
import { t } from '../ui/i18n';

async function noticesText(): Promise<string> {
  const body = await api<Blob>('/notices');
  return body.text();
}

export function thirdPartyNotices(): HTMLElement {
  const section = el<HTMLDetailsElement>('<details class="fd-pr-notices"><summary>Third-party notices</summary><pre class="fd-pr-notices-text" tabindex="0" translate="no" data-no-i18n></pre></details>');
  const text = q<HTMLElement>(section, 'pre');
  setText(text, t('Loading the notices...'));
  let asked = false;
  section.addEventListener('toggle', () => {
    if (!section.open || asked) return;
    asked = true;
    noticesText()
      .then((body) => { text.textContent = body; })
      .catch(() => {
        asked = false;
        setText(text, t('The notices could not be loaded. THIRD-PARTY-NOTICES.txt beside the app holds the same text.'));
      });
  });
  return section;
}
