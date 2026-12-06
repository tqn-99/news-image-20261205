// THE WORLD — Saturday 5 December 2026 (v3 rebuild)
// Entrypoint: validate entry.png and copy it to /output/entry.png.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";

const SRC = new URL("./entry.png", import.meta.url).pathname;
const OUT = "/output/entry.png";
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const data = readFileSync(SRC);
if (data.length < 8 || !PNG_MAGIC.every((b, i) => data[i] === b)) {
  throw new Error("entry.png is not a valid PNG file");
}
// IHDR chunk: width at bytes 16-19, height at bytes 20-23 (big-endian).
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png must be 1024x1024, got ${width}x${height}`);
}
if (data.length > 1024 * 1024) {
  throw new Error(`entry.png must be <= 1 MiB, got ${data.length} bytes`);
}
mkdirSync("/output", { recursive: true });
copyFileSync(SRC, OUT);
console.log(`OK: entry.png (${data.length} bytes) -> ${OUT}`);
