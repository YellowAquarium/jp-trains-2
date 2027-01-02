// The stamp on an official sheet: who stamped it, when, and a fingerprint of the whole file, signed by the site. Used by the pages here, by the
// viewer and by functions/stamps/[do].js; viewer/check_stamps.py reads the same stamps in Python.
//
// A stamp is 1.<what it says>.<signature>, both parts in base64url. It is the last thing in the file:
//   .svg  <metadata id="stamp">...</metadata></svg>
//   .pdf  a line of its own, %JPT2 stamp ..., which programs for PDFs skip
// The fingerprint is the SHA-256 of the file without its stamp, so that changing a single byte breaks it.
// The signature is ECDSA on the curve P-256. Only the site has the secret half of the key, as a setting on the server. stamps.json has the public half.

const SVG = ['<metadata id="stamp">', '</metadata></svg>'], PDF = ['%JPT2 stamp ', '\n'], KIND = { name: 'ECDSA', namedCurve: 'P-256' }, HOW = { name: 'ECDSA', hash: 'SHA-256' };
const text = new TextEncoder(), one = (b) => String.fromCharCode(...b);
export const to64 = (b) => btoa(one(new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export const from64 = (t) => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
export const hex = async (b) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', typeof b === 'string' ? text.encode(b) : b))].map((v) => v.toString(16).padStart(2, '0')).join('');
/** A key as it is compared: without dashes, spaces and mix-ups of letters that look alike. Only this fingerprint of a key is ever stored. */
export const keyHash = (key) => hex(`JPT2 key ${key.toUpperCase().replace(/[^0-9A-Z]/g, '').replace(/O/g, '0').replace(/[IL]/g, '1')}`);

const signed = (what) => text.encode(`JPT2 blueprint stamp 1.${what}`);
/** secret: the three numbers of the key, d.x.y */
const half = (secret) => { const [d, x, y] = secret.trim().split('.'); return { kty: 'EC', crv: 'P-256', d, x, y }; };
export const publicOf = (secret) => { const { x, y } = half(secret); return `${x}.${y}`; };
export async function signer(secret) {
  const key = await crypto.subtle.importKey('jwk', half(secret), KIND, false, ['sign']);
  return async (says) => { const what = to64(text.encode(JSON.stringify(says))); return `1.${what}.${to64(await crypto.subtle.sign(HOW, key, signed(what)))}`; };
}

const isPdf = (b) => one(b.subarray(0, 5)) === '%PDF-';
/** A file with its stamp put in. */
export function put(bytes, stamp) {
  const [a, z] = isPdf(bytes) ? PDF : SVG, cut = isPdf(bytes) ? bytes.length : bytes.length - 6; // 6: </svg>
  return join(bytes.subarray(0, cut), text.encode(a + stamp + z));
}
function join(...parts) { const all = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let at = 0; for (const p of parts) { all.set(p, at); at += p.length; } return all; }
/** Takes a file apart: its stamp, null where it has none, and the rest. `torn`: there is something of a stamp, but not where it belongs. */
function open(bytes) {
  const [a, z] = isPdf(bytes) ? PDF : SVG, from = Math.max(0, bytes.length - 4096), end = one(bytes.subarray(from)), at = end.lastIndexOf(a), stamp = at < 0 ? '' : end.slice(at + a.length, end.length - z.length);
  if (at < 0 || !end.endsWith(z) || !/^1\.[\w-]+\.[\w-]+$/.test(stamp)) return { stamp: null, torn: at >= 0 };
  const rest = bytes.subarray(0, from + at); return { stamp, rest: isPdf(bytes) ? rest : join(rest, text.encode('</svg>')) };
}
/** What is to be known about a file: { state, says }. state: official, none (no stamp), changed, or refused (stamped with a key after it was stolen).
 *  known: stamps.json */
export async function check(bytes, known) {
  const { stamp, rest, torn } = open(bytes); if (!stamp) return { state: torn ? 'changed' : 'none' };
  const [, what, sign] = stamp.split('.'); let says = null, good = false; try { says = JSON.parse(new TextDecoder().decode(from64(what))); } catch { return { state: 'changed' }; }
  for (const k of known.keys) { const [x, y] = k.split('.'), key = await crypto.subtle.importKey('jwk', { kty: 'EC', crv: 'P-256', x, y }, KIND, false, ['verify']); good ||= await crypto.subtle.verify(HOW, key, from64(sign), signed(what)).catch(() => false); }
  if (!good || says.hash !== await hex(rest)) return { state: 'changed' };
  return { state: known.refused?.[says.key] && says.at >= known.refused[says.key] ? 'refused' : 'official', says };
}
