// The key of the person at the page: kept on this device, checked by the site, and what it is good for, stamps.
import { hex, put } from './stamp.js';

const PLACE = 'blueprint-key'; let key = null;
/** A question to functions/stamps/[do].js. Throws an Error with `why`: wrong, cancelled, wait, off, down or form. */
export async function ask(what, body, mine = key) {
  let answer, said = {}; try { answer = await fetch(`/stamps/${what}`, { method: body ? 'POST' : 'GET', headers: { ...(mine ? { Authorization: `Bearer ${mine}` } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}) }, body: body ? JSON.stringify(body) : undefined, cache: 'no-store' }); said = await answer.json(); } catch { /* no server, or not ours */ }
  if (answer?.ok && !said.error) return said; throw Object.assign(new Error(said.error ?? 'down'), { why: said.error ?? 'down' });
}
export const kept = () => { try { return localStorage.getItem(PLACE); } catch { return null; } };
export function forget() { key = null; try { localStorage.removeItem(PLACE); } catch { /* storage switched off */ } }
/** Tries a key: { name }. A good one is remembered, one that is no good is forgotten. */
export async function unlock(typed) {
  const k = typed.trim().replace(/[^\x21-\x7e]+/g, ' '); // what a header can carry
  try { const by = await ask('key', null, k); key = k; try { localStorage.setItem(PLACE, k); } catch { /* for this visit only */ } return by; } catch (e) { if (e.why === 'wrong' || e.why === 'cancelled') forget(); throw e; }
}
/** Files { file, bytes } of one train, with their stamps put in. */
export async function stamped(set, files) {
  const { stamps } = await ask('sign', { ...set, files: await Promise.all(files.map(async ({ file, bytes }) => ({ file, hash: await hex(bytes) }))) }); return files.map(({ bytes }, i) => put(bytes, stamps[i]));
}
