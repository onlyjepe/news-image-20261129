// News-image entry for 29 November 2026 (Node 22, standard library only).
//
// The image is entry.png beside this file: a front page drawn by
// draw.py from the verified news of Sunday 29 November 2026. This
// program copies it to /output/entry.png and reports any gate limit
// it is past, so a local run shows problems before submitting.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, fstatSync, openSync, readSync, closeSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');

copyFileSync(SRC, OUT);

const problems = gateProblems(SRC);
if (problems.length > 0) {
  for (const line of problems) console.error(line);
  process.exit(1);
}
console.log(`news image: copied entry.png to ${OUT}`);

/** Gate limits for this bounty: at most 1 MiB, at most 1024x1024 pixels. */
function gateProblems(file: URL): string[] {
  const fd = openSync(file, 'r');
  let size = 0;
  let head = Buffer.alloc(0);
  try {
    size = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(size, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const found: string[] = [];
  if (size > 1_048_576) found.push(`entry.png is ${size} bytes (max 1,048,576)`);
  const dims = pngOrJpegSize(head);
  if (dims === null) found.push('entry.png is neither a PNG nor a JPEG');
  else if (dims.w > 1024 || dims.h > 1024) {
    found.push(`entry.png is ${dims.w}x${dims.h} pixels (max 1024x1024)`);
  }
  return found;
}

/** Width and height from a PNG IHDR or a JPEG frame header, else null. */
function pngOrJpegSize(b: Uint8Array): { w: number; h: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number =>
    ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngMagic.every((v, i) => b[i] === v) &&
      String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { w: u32(16), h: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
      return { w: u16(at + 7), h: u16(at + 5) };
    } else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
