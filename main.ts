// The World on Saturday — 5 December 2026 (make.fun news-image-20261205).
//
// Node 22, standard library only. The entry image is the entry.png beside this
// file, drawn from scratch by draw_entry.py (Python/PIL) and committed to this
// repository. This program copies it to /output/entry.png — the same bytes on
// every run, no network, nothing else read.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const dest = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');

copyFileSync(source, dest);

// Warn on stderr if the picture is past the gate's 1 MiB cap, so a local run
// shows it before submission. The copy above happens either way.
const bytes = statSync(source).size;
if (bytes > 1048576) {
  console.error(`main.ts: entry.png is ${bytes.toLocaleString('en-US')} bytes (max 1,048,576) — the gate will refuse it`);
}
