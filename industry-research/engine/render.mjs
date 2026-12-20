// Print an Industry Research report to PDF with Chromium, save every page as a picture, and check the layout.
//   node industry-research/engine/render.mjs <report.html> <report.pdf> <png prefix> [max pages]
// The same idea as the newsletter's scripts/render.mjs, for several pages. The build fails when:
//   the report has more pages than allowed; a page is taller than A4 or something sticks out of it; a block marked
//   .fit is too full; a text is cut by its box; an image did not load; Geist did not load; the report uses more font
//   sizes or weights than the design allows; a text is smaller than the smallest size of the design.
// It also reports, page by page: the words to read, the reading time, and how the area is split between photographs,
// charts and diagrams, and text (the report is meant to be visual first).
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const MAX_SIZES = 6; // font sizes in the report (the newsletter has five; the report adds the size of tables and charts)
const MAX_WEIGHTS = 3;
const MIN_PT = 6.2; // nothing smaller than the small print
const MAX_SPARE_MM = 26; // a column with more empty space than this looks unfinished
const WORDS_PER_MIN = 238; // silent reading of non-fiction in English, the average of Brysbaert's 2019 meta-analysis
const SECONDS_PER_VISUAL = 10; // a chart, a table, a diagram or an annotated photograph is read too
const SECONDS_PER_PHOTO = 3;   // a plain photograph is looked at

const [htmlPath, pdfPath, pngPrefix, maxPagesArg] = process.argv.slice(2);
const maxPages = Number(maxPagesArg || 7);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.resolve(htmlPath)).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForLoadState("networkidle");

const report = await page.evaluate(() => {
  const mm = (px) => Math.round((px / 96) * 25.4 * 10) / 10;
  const sizes = new Set(), weights = new Set();
  const pages = [...document.querySelectorAll(".page")].map((pg, i) => {
    const box = pg.getBoundingClientRect();
    const out = [], clipped = [], full = [], spare = [], broken = [];
    // anything that ends below or to the right of the page (the page hides it, so it must be found here)
    for (const el of pg.querySelectorAll("*")) {
      if (el.closest("svg") && el.tagName !== "svg") continue;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) continue;
      if (r.bottom > box.bottom + 1 || r.right > box.right + 1) out.push(el.className?.baseVal ?? el.className ?? el.tagName);
    }
    // a block that hides what does not fit, or a single-line text wider than its box
    for (const el of pg.querySelectorAll(".clip, .nowrap, h1, h2, .kp .v, td, th")) {
      if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 2) clipped.push(el.textContent.trim().slice(0, 50));
    }
    // children that overflow their own container (a grid cell that is too full pushes its content over the next one)
    for (const el of pg.querySelectorAll("main, main > *, .fit, .cell")) {
      const r = el.getBoundingClientRect();
      for (const ch of el.children) {
        const c = ch.getBoundingClientRect();
        if (c.height && c.bottom > r.bottom + 1.5) full.push(`${el.className} > ${ch.className || ch.tagName}: ${mm(c.bottom - r.bottom)} mm`);
      }
    }
    // spare height of a column: its inner height minus the natural height of its blocks
    for (const col of pg.querySelectorAll(".fit")) {
      const cc = getComputedStyle(col);
      let used = parseFloat(cc.paddingTop) + parseFloat(cc.paddingBottom);
      for (const el of col.children) {
        const cs = getComputedStyle(el);
        used += el.getBoundingClientRect().height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
      }
      spare.push(mm(col.getBoundingClientRect().height - used));
    }
    for (const im of pg.querySelectorAll("img")) if (!im.complete || !im.naturalWidth) broken.push(im.getAttribute("src"));
    let minPt = 99;
    for (const el of pg.querySelectorAll("*")) {
      if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
      const cs = getComputedStyle(el);
      let px = parseFloat(cs.fontSize);
      const svg = el.closest("svg");
      if (svg) px *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
      const pt = Math.round(px * 0.75 * 5) / 5;
      sizes.add(pt);
      weights.add(cs.fontWeight);
      minPt = Math.min(minPt, pt);
    }
    // area: photographs, charts and diagrams (svg, tables, anything marked .viz), the rest of the page is text and air
    const area = (sel) => [...pg.querySelectorAll(sel)].reduce((a, el) => { const r = el.getBoundingClientRect(); return a + r.width * r.height; }, 0);
    const total = box.width * box.height;
    const photo = area("figure.ph, .shot");
    const viz = area("figure.ch, table, .viz");
    const clone = pg.cloneNode(true);
    clone.querySelectorAll(".foot, svg, .credit, .ptop .bar").forEach((el) => el.remove());
    const div = document.createElement("div");
    div.style.cssText = "position:absolute;left:-9999px;top:0;width:210mm";
    div.appendChild(clone);
    document.body.appendChild(div);
    const words = clone.innerText.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
    div.remove();
    return {
      n: i + 1, heightMm: mm(box.height), out: [...new Set(out)].slice(0, 6), clipped, full, spareMm: spare, broken, minPt, words,
      photos: pg.querySelectorAll("figure.ph, .shot").length, visuals: pg.querySelectorAll("figure.ch").length + [...pg.querySelectorAll("figure.ph")].filter((f) => f.querySelector(".dot")).length,
      plain: [...pg.querySelectorAll("figure.ph, .shot")].filter((f) => !f.querySelector(".dot")).length,
      photoPct: Math.round((photo / total) * 100), vizPct: Math.round((viz / total) * 100),
    };
  });
  return {
    geist: document.fonts.check('12px "Geist"'), fontsLoaded: [...document.fonts].filter((f) => f.status === "loaded").length,
    sizesPt: [...sizes].sort((x, y) => x - y), weights: [...weights].sort(), pages,
  };
});

await page.pdf({ path: pdfPath, format: "A4", printBackground: true, preferCSSPageSize: true });
const els = await page.$$(".page");
for (let i = 0; i < els.length; i++) await els[i].screenshot({ path: `${pngPrefix}-${i + 1}.png` });
await browser.close();

const words = report.pages.reduce((a, p) => a + p.words, 0);
const visuals = report.pages.reduce((a, p) => a + p.visuals, 0);
const plain = report.pages.reduce((a, p) => a + p.plain, 0);
const minutes = Math.round((words / WORDS_PER_MIN + (visuals * SECONDS_PER_VISUAL + plain * SECONDS_PER_PHOTO) / 60) * 10) / 10;
const avg = (k) => Math.round(report.pages.reduce((a, p) => a + p[k], 0) / report.pages.length);
for (const p of report.pages) {
  console.log(`page ${p.n}: ${p.words} words, photographs ${p.photoPct}% (${p.photos}), charts and diagrams ${p.vizPct}%, spare ${JSON.stringify(p.spareMm)} mm`);
}
console.log(JSON.stringify({ pages: report.pages.length, words, readingMinutes: minutes, photographs: report.pages.reduce((a, p) => a + p.photos, 0),
  photoPct: avg("photoPct"), vizPct: avg("vizPct"), textAndAirPct: 100 - avg("photoPct") - avg("vizPct"), sizesPt: report.sizesPt, weights: report.weights }));

const problems = [];
if (!report.geist || report.fontsLoaded < 3) problems.push("Geist did not load");
if (report.pages.length > maxPages) problems.push(`${report.pages.length} pages, the limit is ${maxPages}`);
if (report.sizesPt.length > MAX_SIZES) problems.push(`${report.sizesPt.length} font sizes (${report.sizesPt.join(", ")} pt), more than ${MAX_SIZES}`);
if (report.weights.length > MAX_WEIGHTS) problems.push(`${report.weights.length} font weights, more than ${MAX_WEIGHTS}`);
for (const p of report.pages) {
  if (p.heightMm > 297.2) problems.push(`page ${p.n} is taller than A4`);
  if (p.out.length) problems.push(`page ${p.n}: content outside the page (${p.out.join(", ")})`);
  if (p.full.length) problems.push(`page ${p.n}: a block is too full (${p.full.join("; ")})`);
  if (p.clipped.length) problems.push(`page ${p.n}: text does not fit its box (${p.clipped.join(" | ")})`);
  if (p.broken.length) problems.push(`page ${p.n}: image not loaded (${p.broken.join(", ")})`);
  if (p.minPt < MIN_PT) problems.push(`page ${p.n}: text of ${p.minPt} pt, smaller than ${MIN_PT} pt`);
  if (p.spareMm.some((v) => v > MAX_SPARE_MM)) problems.push(`page ${p.n}: a column leaves too much empty space (${p.spareMm.join(", ")} mm)`);
}
if (problems.length) {
  console.error("LAYOUT: " + problems.join("; "));
  process.exit(1);
}
