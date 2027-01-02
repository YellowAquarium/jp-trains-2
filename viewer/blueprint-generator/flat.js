// Sheets without a key: each one a single picture with the watermark in it, so that there are no lines to take out of the file.
import { mark } from './engine/sheet.js';
import { svg } from './engine/svg.js';

const DOTS = 200 / 25.4; // in a millimetre: an A3 page of 3307 by 2339, which phones can still hold

/** The sheet as a .jpg picture: { bytes, w, h, blob } */
export async function flat(sheet) {
  const url = URL.createObjectURL(new Blob([svg(mark(sheet))], { type: 'image/svg+xml' })), w = Math.round(sheet.w * DOTS), h = Math.round(sheet.h * DOTS);
  try {
    const image = new Image(); await new Promise((yes, no) => { image.onload = yes; image.onerror = () => no(new Error('the picture of a sheet could not be made')); image.src = url; });
    const canvas = Object.assign(document.createElement('canvas'), { width: w, height: h }); canvas.getContext('2d').drawImage(image, 0, 0, w, h);
    const blob = await new Promise((yes) => { canvas.toBlob(yes, 'image/jpeg', 0.88); }); canvas.width = canvas.height = 0; if (!blob) throw new Error('the picture of a sheet could not be made');
    return { bytes: new Uint8Array(await blob.arrayBuffer()), w, h, blob };
  } finally { URL.revokeObjectURL(url); }
}
