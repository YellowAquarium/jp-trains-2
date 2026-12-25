// The visit count at the bottom of the viewer's note about the site. Cloudflare Pages runs this for the address /visits; the rest of
// the site is plain files.
//
//   POST  counts one visit and answers with the numbers
//   GET   only answers with the numbers: {"total": 12345, "month": 1204}
//
// It keeps one number for each day and nothing else: no cookies, no addresses, nothing about who came. The days are those of UTC.
// The numbers are in a D1 database that is bound to the Pages project under the name DB. Without it the answer is an error, and the
// page leaves the line out.

const TABLE = 'CREATE TABLE IF NOT EXISTS visits (day TEXT PRIMARY KEY, count INTEGER NOT NULL) WITHOUT ROWID';
const COUNT = 'INSERT INTO visits (day, count) VALUES (?1, 1) ON CONFLICT (day) DO UPDATE SET count = count + 1 RETURNING count';
const TODAY = 'SELECT count FROM visits WHERE day = ?1';
const BEFORE = 'SELECT COALESCE(SUM(count), 0) AS total, COALESCE(SUM(CASE WHEN day >= ?1 THEN count END), 0) AS month FROM visits WHERE day < ?2';

let before = null; // the sums of the days gone by, which no longer change: added up once a day, not at every visit

async function numbers(db, count) {
  const day = new Date().toISOString().slice(0, 10);
  if (before?.day !== day) before = { day, ...(await db.prepare(BEFORE).bind(day.slice(0, 7), day).first()) };
  const past = before, today = (await db.prepare(count ? COUNT : TODAY).bind(day).first('count')) ?? 0;
  return { total: past.total + today, month: past.month + today };
}

export async function onRequest({ request, env }) {
  const { method, headers } = request;
  if (method !== 'GET' && method !== 'POST') return new Response(null, { status: 405 });
  const count = method === 'POST' && headers.get('Origin') === new URL(request.url).origin; // only visits to this site's own page
  const answer = async () => Response.json(await numbers(env.DB, count), { headers: { 'Cache-Control': 'no-store' } });
  try {
    try {
      return await answer();
    } catch (e) {
      if (!/no such table/.test(e.message)) throw e;
      await env.DB.prepare(TABLE).run(); // the very first visit
      return await answer();
    }
  } catch {
    return new Response(null, { status: 503 });
  }
}
