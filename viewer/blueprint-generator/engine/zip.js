// Puts files into one .zip file: [{ name, bytes }]
const TABLE = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const sum = (b) => { let c = 0xffffffff; for (const v of b) c = TABLE[(c ^ v) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
export async function zip(files, now = new Date()) {
  const time = now.getHours() << 11 | now.getMinutes() << 5 | now.getSeconds() >> 1, day = (now.getFullYear() - 1980) << 9 | (now.getMonth() + 1) << 5 | now.getDate(), parts = [], list = []; let at = 0;
  for (const f of files) {
    const name = new TextEncoder().encode(f.name), crc = sum(f.bytes); let z = f.bytes, how = 0;
    if (!/\.pdf$/i.test(f.name)) { z = new Uint8Array(await new Response(new Blob([f.bytes]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer()); how = 8; }
    const head = (sig, more) => { const v = new DataView(new ArrayBuffer(more ? 46 : 30)); let p = 0; const w = (n, x) => { n === 2 ? v.setUint16(p, x, true) : v.setUint32(p, x, true); p += n; }; w(4, sig); if (more) w(2, 20); w(2, 20); w(2, 0x800); w(2, how); w(2, time); w(2, day); w(4, crc); w(4, z.length); w(4, f.bytes.length); w(2, name.length); w(2, 0); if (more) { w(2, 0); w(2, 0); w(2, 0); w(4, 0); w(4, at); } return new Uint8Array(v.buffer); };
    list.push(head(0x02014b50, true), name); const h = head(0x04034b50); parts.push(h, name, z); at += h.length + name.length + z.length;
  }
  const size = list.reduce((a, b) => a + b.length, 0), end = new DataView(new ArrayBuffer(22)); end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, size, true); end.setUint32(16, at, true);
  return new Blob([...parts, ...list, new Uint8Array(end.buffer)], { type: 'application/zip' });
}
