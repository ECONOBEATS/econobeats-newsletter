// Print a thematic report's HTML to PDF with Chromium and check every page.
//   node thematic/scripts/render.mjs <report.html> <report.pdf> <preview prefix> <pages>
// Fails when: Geist is not loaded; a page is not A4; the blocks of a page are taller than its white part (text would be
// cut); a page is left more than MAX_SPARE_MM empty; a title or a figure sticks out of its box; the report uses more than
// five font sizes or three weights. Prints the words a reader has to read (small print left out) and the minutes at 230 words.
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const MAX_SPARE_MM = 34, MAX_SIZES = 5, MAX_WEIGHTS = 3, MAX_WORDS = 1700;

const [htmlPath, pdfPath, prefix, pages] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.resolve(htmlPath)).href);
await page.evaluate(() => document.fonts.ready);

const r = await page.evaluate(() => {
  const mm = (px) => Math.round((px / 96) * 25.4 * 10) / 10;
  const pagesEl = [...document.querySelectorAll(".page")];
  const per = pagesEl.map((pg) => {
    const body = pg.querySelector(".body");
    const cs = getComputedStyle(body);
    let used = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom) + (parseFloat(cs.rowGap) || 0) * Math.max(0, body.children.length - 1);   // the smallest gap between blocks counts as used
    for (const el of body.children) {
      const s = getComputedStyle(el);
      used += el.getBoundingClientRect().height + parseFloat(s.marginTop) + parseFloat(s.marginBottom);
    }
    const b = pg.getBoundingClientRect();
    return { w: mm(b.width), h: mm(b.height), spare: mm(body.getBoundingClientRect().height - used), blocks: body.children.length };
  });
  const clipped = [...document.querySelectorAll("h1, h2, h3, .gc .v, .trio .v, .band, .card, .cols > div")]
    .filter((el) => el.scrollWidth > el.clientWidth + 1 || (el.matches(".band, .card") && el.scrollHeight > el.clientHeight + 1))
    .map((el) => (el.className || el.tagName) + ": " + el.textContent.trim().slice(0, 50));
  const sizes = new Set(), weights = new Set();
  let words = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.textContent.trim();
    if (!t || n.parentElement.closest("svg, style, script")) continue;
    const cs = getComputedStyle(n.parentElement);
    sizes.add(Math.round(parseFloat(cs.fontSize) * 100) / 100);
    weights.add(cs.fontWeight);
    if (parseFloat(cs.fontSize) > 9.5) words += t.split(/\s+/).length;       // the 7 pt small print is not counted
  }
  return { per, clipped, sizes: [...sizes].sort((a, b) => a - b), weights: [...weights].sort(), words,
    geist: document.fonts.check('300 12px "Geist"') && document.fonts.check('400 12px "Geist"') && document.fonts.check('600 12px "Geist"'),
    photos: [...document.querySelectorAll(".ph")].length };
});

await page.pdf({ path: pdfPath, format: "A4", printBackground: true, preferCSSPageSize: true });
const els = await page.$$(".page");
for (let i = 0; i < els.length; i++) await els[i].screenshot({ path: `${prefix}-p${i + 1}.png` });
await browser.close();

const problems = [];
if (!r.geist) problems.push("Geist is not loaded");
if (r.per.length !== Number(pages)) problems.push(`${r.per.length} pages rendered, ${pages} expected`);
r.per.forEach((p, i) => {
  if (Math.abs(p.w - 210) > 0.3 || Math.abs(p.h - 297) > 0.3) problems.push(`page ${i + 1} is ${p.w} x ${p.h} mm`);
  if (p.spare < 0) problems.push(`page ${i + 1}: the blocks are ${-p.spare} mm taller than the page`);
  if (p.spare > MAX_SPARE_MM * Math.max(1, p.blocks - 1) / 2) problems.push(`page ${i + 1}: ${p.spare} mm left empty`);
});
if (r.clipped.length) problems.push("sticks out of its box: " + r.clipped.join(" | "));
if (r.sizes.length > MAX_SIZES) problems.push(`${r.sizes.length} font sizes: ${r.sizes.join(", ")} px`);
if (r.weights.length > MAX_WEIGHTS) problems.push(`${r.weights.length} font weights: ${r.weights.join(", ")}`);
if (r.words > MAX_WORDS) problems.push(`${r.words} words, the limit is ${MAX_WORDS}`);
console.log(`pages ${r.per.length} | spare mm per page: ${r.per.map((p) => p.spare).join(", ")} | words ${r.words} (about ${Math.round(r.words / 230)} min) | sizes ${r.sizes.join(", ")} | weights ${r.weights.join(", ")} | photos ${r.photos}`);
if (problems.length) { console.error("NOT OK:\n  " + problems.join("\n  ")); process.exit(1); }
