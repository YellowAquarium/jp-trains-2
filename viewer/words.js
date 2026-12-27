// The language of the page. The English words stand where they are used, in index.html and in the scripts, and ja.js has the Japanese for each
// of them. A phrase that is not in there stays English. The station sign has both languages by itself, see signs.js.
let ja = null; // the words of ja.js, while the page is in Japanese
let fixed = null; // what index.html has written: [text or element, the name of the attribute or nothing, the English]

export const japanese = () => !!ja;

/** A phrase in the language of the page. {0}, {1}: places for the values that follow. */
export const t = (english, ...values) => (ja?.[english] ?? english).replace(/\{(\d)\}/g, (_, i) => values[i]);

/** A list of phrases with commas between them, each looked up by itself. */
export const listed = (english) => (ja && !(english in ja) ? english.split(', ').map((part) => t(part)).join('、') : t(english));

/** Writes what say() gives, and keeps the room that it takes in English, see [data-room] in style.css. In index.html data-room alone does it. */
export function write(e, say) {
  const words = ja, text = e.textContent = say();
  ja = null;
  const english = say();
  ja = words;
  if (english === text) delete e.dataset.room;
  else e.dataset.room = english;
  return e;
}

/** Finds the words of index.html, before the scripts have added any. */
function collect() {
  fixed = [];
  const all = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, (n) => (n.matches?.('script, style, noscript, #log, #major, [data-lang]') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT));
  while (all.nextNode()) {
    const n = all.currentNode;
    if (n.nodeType === Node.TEXT_NODE) { if (/\S/.test(n.data) && n.parentElement.lang !== 'ja') fixed.push([n, null, n.data]); continue; }
    for (const name of ['aria-label', 'title', 'placeholder']) if (n.hasAttribute(name)) fixed.push([n, name, n.getAttribute(name)]);
  }
}

/** Puts the page in English, or in Japanese ('ja'). Whatever the scripts have written they write afresh themselves, see speak() in app.js. */
export async function speak(language) {
  if (!fixed) collect();
  const words = language === 'ja' ? (await import('./ja.js')).default : null;
  ja = words;
  document.documentElement.lang = ja ? 'ja' : 'en-GB';
  for (const [n, name, english] of fixed) {
    const said = ja?.[english.trim()];
    if (name) n.setAttribute(name, said ?? english);
    else if (n.parentElement?.dataset.room !== undefined) { n.data = said ?? english; n.parentElement.dataset.room = said ? english : ''; }
    else n.data = ja && n.previousSibling?.lang === 'ja' ? '' : said ?? english; // a heading that has the Japanese already
  }
}
