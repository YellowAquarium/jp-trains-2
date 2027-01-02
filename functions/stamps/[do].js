// Checks the keys of the blueprint generator and stamps official sheets. Cloudflare Pages runs this for the addresses /stamps/...
// The keys are in the D1 database, only as fingerprints. Models and drawings never come here, only the fingerprints of finished files.
// Whoever tries wrong keys has to wait after 20 of them in an hour. For that the database holds a scrambled form of the address for up to two hours.
import { keyHash, hex, publicOf, signer } from '../../viewer/blueprint-generator/stamp.js';

const TABLES = ['CREATE TABLE IF NOT EXISTS blueprint_keys (id TEXT PRIMARY KEY, name TEXT NOT NULL, hash TEXT NOT NULL UNIQUE, made TEXT NOT NULL, cancelled TEXT, used TEXT, sheets INTEGER NOT NULL DEFAULT 0)',
  'CREATE TABLE IF NOT EXISTS blueprint_tries (who TEXT NOT NULL, hour INTEGER NOT NULL, count INTEGER NOT NULL, PRIMARY KEY (who, hour)) WITHOUT ROWID'];
const MOST = 20;
const say = (status, body) => Response.json(body, { status, headers: { 'Cache-Control': 'no-store' } });
function newKey() { const b = crypto.getRandomValues(new Uint8Array(25)); return `JPT2-${[...b].map((v) => '0123456789ABCDEFGHJKMNPQRSTVWXYZ'[v & 31]).join('').match(/.{5}/g).join('-')}`; } // 125 random bits
const fits = (t, most) => typeof t === 'string' && t.trim().length > 0 && t.length <= most && !/[\p{Cc}\p{Cf}]/u.test(t);

/** Who holds the key that came along, or the answer that turns it down. The owner's secret is good for `keys` and nothing else, and no other key is good for that. */
async function holder(request, env, owner) {
  const key = request.headers.get('Authorization')?.match(/^Bearer (.{10,80})$/)?.[1]; if (!key) return { no: say(401, { error: 'wrong' }) };
  const hour = Math.floor(Date.now() / 36e5), who = (await hex(`${env.BLUEPRINT_SIGNING_KEY} ${request.headers.get('CF-Connecting-IP') ?? ''}`)).slice(0, 24);
  const tries = await env.DB.prepare('SELECT count FROM blueprint_tries WHERE who = ?1 AND hour = ?2').bind(who, hour).first('count') ?? 0; if (tries >= MOST) return { no: say(429, { error: 'wait' }) };
  const hash = await keyHash(key); let row = null;
  if (owner) { if (hash === env.BLUEPRINT_OWNER.trim().toLowerCase()) return {}; } else { row = await env.DB.prepare('SELECT id, name, cancelled FROM blueprint_keys WHERE hash = ?1').bind(hash).first(); if (row && !row.cancelled) return { id: row.id, name: row.name }; }
  await env.DB.batch([env.DB.prepare('DELETE FROM blueprint_tries WHERE hour < ?1').bind(hour - 1), env.DB.prepare('INSERT INTO blueprint_tries (who, hour, count) VALUES (?1, ?2, 1) ON CONFLICT (who, hour) DO UPDATE SET count = count + 1').bind(who, hour)]);
  return { no: say(row ? 403 : 401, { error: row ? 'cancelled' : 'wrong' }) };
}

async function sign(by, body, env) {
  const { set, train, version, date, files } = body ?? {}, name = /^[\w.-]{1,100}$/;
  if (!name.test(set) || !fits(train, 120) || !/^\d{1,4}\.\d{1,4}\.\d{1,4}$/.test(version) || !fits(date, 40) || !Array.isArray(files) || !files.length || files.length > 100 || files.some((f) => !name.test(f?.file) || !/^[0-9a-f]{64}$/.test(f?.hash))) return say(400, { error: 'form' });
  const at = new Date().toISOString(), write = await signer(env.BLUEPRINT_SIGNING_KEY), stamps = await Promise.all(files.map(({ file, hash }) => write({ hash, set, file, train, version, date, by: by.name, key: by.id, at })));
  await env.DB.prepare('UPDATE blueprint_keys SET used = ?2, sheets = sheets + ?3 WHERE id = ?1').bind(by.id, at, files.length).run();
  return say(200, { stamps, by: by.name });
}

async function keys(body, env) {
  const now = new Date().toISOString(); let key;
  if (body?.cancel) await env.DB.prepare('UPDATE blueprint_keys SET cancelled = ?2 WHERE id = ?1 AND cancelled IS NULL').bind(String(body.cancel), now).run();
  else if (body) {
    if (!fits(body.name, 60)) return say(400, { error: 'form' }); key = newKey();
    await env.DB.prepare('INSERT INTO blueprint_keys (id, name, hash, made) VALUES (?1, ?2, ?3, ?4)').bind(`k${crypto.randomUUID().slice(0, 8)}`, body.name.trim(), await keyHash(key), now).run();
  }
  const { results } = await env.DB.prepare('SELECT id, name, made, cancelled, used, sheets FROM blueprint_keys ORDER BY made DESC').all(); return say(200, { keys: results, key });
}

async function respond({ request, env, params }) {
  const what = `${request.method} ${params.do}`; if (!['GET public', 'GET key', 'POST sign', 'GET keys', 'POST keys'].includes(what)) return say(404, { error: 'form' });
  if (!env.BLUEPRINT_SIGNING_KEY || !env.BLUEPRINT_OWNER || !env.DB) return say(503, { error: 'off' });
  if (what === 'GET public') return say(200, { key: publicOf(env.BLUEPRINT_SIGNING_KEY) });
  let body = null; if (request.method === 'POST') { try { body = await request.json(); } catch { /* answered below */ } if (!body || typeof body !== 'object') return say(400, { error: 'form' }); }
  const answer = async () => { const by = await holder(request, env, params.do === 'keys'); return by.no ?? (params.do === 'keys' ? keys(body, env) : params.do === 'sign' ? sign(by, body, env) : say(200, { name: by.name })); };
  try {
    try { return await answer(); } catch (e) { if (!/no such table/.test(e.message)) throw e; await env.DB.batch(TABLES.map((t) => env.DB.prepare(t))); return await answer(); } // the very first time
  } catch { return say(503, { error: 'down' }); }
}

export async function onRequest(c) {
  if (c.params.do !== 'keys') return respond(c);
  const answer = c.request.method === 'OPTIONS' ? new Response(null, { status: 204 }) : await respond(c); // asked for from a file, which has no address. Nothing is sent along by itself, so any page may ask; without the secret it gets nothing
  answer.headers.set('Access-Control-Allow-Origin', '*'); answer.headers.set('Access-Control-Allow-Headers', 'Authorization, Content-Type'); answer.headers.set('Access-Control-Allow-Methods', 'GET, POST'); return answer;
}
