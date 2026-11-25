// news-image-20261125 entry program.
// The poster is pre-rendered (entry.png, drawn by build_poster.py).
// This program verifies the image and copies it to the output directory.
// Node.js standard library only; no network; deterministic output.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_DIM = 1024;

function fail(msg: string): never {
  console.error("entry: " + msg);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(process.env.MAKEFUN_BOT_DIR ?? here, "entry.png");
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const dst = join(outDir, "entry.png");

  let data: Buffer;
  try {
    data = readFileSync(src);
  } catch {
    fail("cannot read " + src);
  }

  if (data.length === 0 || data.length > MAX_BYTES) {
    fail("size out of range: " + data.length + " bytes");
  }

  const isPng =
    data.length > 24 &&
    data[0] === 0x89 && data[1] === 0x50 && data[2] === 0x4e && data[3] === 0x47 &&
    data[4] === 0x0d && data[5] === 0x0a && data[6] === 0x1a && data[7] === 0x0a;
  const isJpeg = data.length > 3 && data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff;
  if (!isPng && !isJpeg) fail("not a PNG or JPEG image");

  if (isPng) {
    const w = data.readUInt32BE(16);
    const h = data.readUInt32BE(20);
    if (w > MAX_DIM || h > MAX_DIM) fail("dimensions too large: " + w + "x" + h);
  }

  mkdirSync(outDir, { recursive: true });
  writeFileSync(dst, data);
  console.log("entry: wrote " + dst + " (" + data.length + " bytes)");
}

main();
