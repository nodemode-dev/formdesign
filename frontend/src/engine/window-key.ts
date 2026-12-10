import { fromBase64Url, hex, hmacSha256 } from './url-sign';

const HEADER = 'X-Formdesign-Window-Key';
const STORE = 'formdesign-window-key';
const CLAIM_STORE = 'formdesign-window-claim';
const CLAIM_MARK = 'claim=';

let key = '';
let signKey: Uint8Array | null = null;
let signParam = 'fdsig';
let signLife = 300;

function remembered(): string {
  try { return sessionStorage.getItem(STORE) ?? ''; } catch { return ''; }
}

function remember(value: string): void {
  try { sessionStorage.setItem(STORE, value); } catch { return; }
}

function forgetClaim(): void {
  try { sessionStorage.removeItem(CLAIM_STORE); } catch { return; }
}

export function claimCode(): string {
  const hash = location.hash.replace(/^#/, '');
  const found = hash.split('&').find((part) => part.startsWith(CLAIM_MARK));
  if (found) {
    let code = '';
    try { code = decodeURIComponent(found.slice(CLAIM_MARK.length)); } catch { code = ''; }
    const rest = hash.split('&').filter((part) => !part.startsWith(CLAIM_MARK)).join('&');
    history.replaceState(history.state, '', `${location.pathname}${location.search}${rest ? `#${rest}` : ''}`);
    try { sessionStorage.setItem(CLAIM_STORE, code); } catch { return code; }
    return code;
  }
  try { return sessionStorage.getItem(CLAIM_STORE) ?? ''; } catch { return ''; }
}

async function claimKey(code: string): Promise<string> {
  if (!code) return '';
  try {
    const res = await fetch('/api/window/key', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code }) });
    const body = res.ok ? await res.json() as { key?: unknown } : {};
    return typeof body.key === 'string' ? body.key : '';
  } catch { return ''; }
}

export async function loadSignKey(): Promise<void> {
  if (!key) return;
  try {
    const res = await fetch('/api/window/sign', { method: 'POST', headers: keyHeaders() });
    if (!res.ok) return;
    const body = await res.json() as { key?: unknown; param?: unknown; life?: unknown };
    if (typeof body.key !== 'string' || !body.key) return;
    signKey = fromBase64Url(body.key);
    if (typeof body.param === 'string' && body.param) signParam = body.param;
    if (typeof body.life === 'number' && body.life > 60) signLife = body.life;
  } catch { return; }
}

export async function loadWindowKey(): Promise<void> {
  const holder = window as unknown as { __FORMDESIGN_WINDOW_KEY?: unknown };
  const given = holder.__FORMDESIGN_WINDOW_KEY;
  delete holder.__FORMDESIGN_WINDOW_KEY;
  const code = claimCode();
  if (typeof given === 'string' && given) {
    key = given;
  } else {
    key = remembered();
    if (!key || !await streamTicket().catch(() => '')) {
      key = await claimKey(code);
      if (key) remember(key);
    }
  }
  forgetClaim();
  await loadSignKey();
}

export const windowKey = (): string => key;

export const keyHeaders = (): Record<string, string> => (key ? { [HEADER]: key } : {});

export function signed(url: string): string {
  if (!signKey) return url;
  const at = new URL(url, location.origin);
  if (at.origin !== location.origin || !at.pathname.startsWith('/api/')) return url;
  let path: string;
  try { path = decodeURIComponent(at.pathname); } catch { return url; }
  at.searchParams.delete(signParam);
  const expires = (Math.floor(Date.now() / 60000) * 60) + signLife - 60;
  const message = new TextEncoder().encode(`${path}\n${expires}\n${canonicalQuery(at.searchParams)}`);
  at.searchParams.set(signParam, `${expires}.${hex(hmacSha256(signKey, message)).slice(0, 32)}`);
  return `${at.pathname}${at.search}${at.hash}`;
}

function canonicalQuery(params: URLSearchParams): string {
  const pairs = [...params].filter(([k]) => k !== signParam);
  pairs.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0));
  return JSON.stringify(pairs);
}

export async function streamTicket(): Promise<string> {
  const res = await fetch('/api/window/ticket', { method: 'POST', headers: keyHeaders() });
  if (!res.ok) return '';
  const body = await res.json() as { ticket?: unknown };
  return typeof body.ticket === 'string' ? body.ticket : '';
}
