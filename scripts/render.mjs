// Print an edition's HTML to PDF with Chromium and refuse anything that is not exactly one A4 page.
//   node scripts/render.mjs <edition.html> <edition.pdf> [preview.png] [max words]
// Also counts the words a reader has to read (everything except the small print) and the font sizes
// and weights on the page: more than MAX_WORDS, MAX_SIZES or MAX_WEIGHTS fails the build.
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const WEEKLY_WORDS = 540; // read in a few minutes; raised from 475 when the theme card had room left (R28)
const MIN_SPARE_MM = 6; // every column keeps at least this much air between its blocks
const MAX_SPARE_MM = 40; // and no more than this, or the page looks unfinished
const MAX_SIZES = 5; // font sizes on the page
const MAX_WEIGHTS = 3; // font weights on the page

const [htmlPath, pdfPath, pngPath, maxWords] = process.argv.slice(2);
const MAX_WORDS = Number(maxWords) || WEEKLY_WORDS; // the mid-week update passes its own, lower limit (scripts/build.py)
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.resolve(htmlPath)).href);
await page.evaluate(() => document.fonts.ready);

const report = await page.evaluate(() => {
  const mm = (px) => Math.round((px / 96) * 25.4 * 10) / 10;
  const pageEl = document.querySelector(".page");
  const base = document.querySelector(".base").getBoundingClientRect();
  // spare height of a column = its inner height minus the natural height of its blocks
  const spare = [...document.querySelectorAll(".fit")].map((col) => {
    const cc = getComputedStyle(col);
    let used = parseFloat(cc.paddingTop) + parseFloat(cc.paddingBottom);
    for (const el of col.children) {
      const cs = getComputedStyle(el);
      used += el.getBoundingClientRect().height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
    }
    return mm(col.getBoundingClientRect().height - used);
  });
  // text that sticks out of its own box
  const clipped = [...document.querySelectorAll("h1, .gc .t, .sent .meter span, .tile span, .next .ev span")]
    .filter((el) => el.scrollWidth > el.clientWidth + 1)
    .map((el) => el.textContent.trim());
  // every size and weight of text actually on the page (chart text counted at its printed size)
  const sizes = new Set(), weights = new Set();
  for (const el of pageEl.querySelectorAll("*")) {
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
    const cs = getComputedStyle(el);
    let px = parseFloat(cs.fontSize);
    const svg = el.closest("svg");
    if (svg) px *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
    sizes.add(Math.round(px * 0.75 * 5) / 5); // points, to the nearest 0.2
    weights.add(cs.fontWeight);
  }
  const clone = pageEl.cloneNode(true);
  clone.querySelectorAll(".fine, figcaption").forEach((el) => el.remove());
  const div = document.createElement("div");
  div.style.cssText = "position:absolute;left:-9999px;top:0;width:210mm";
  div.appendChild(clone);
  document.body.appendChild(div);
  const words = clone.innerText.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
  div.remove();
  return {
    geist: document.fonts.check('12px "Geist"'),
    fontsLoaded: [...document.fonts].filter((f) => f.status === "loaded").length,
    spareMm: spare,
    clipped,
    baseBottomMm: mm(base.bottom),
    pageMm: mm(pageEl.getBoundingClientRect().height),
    scrollHeightMm: mm(document.documentElement.scrollHeight),
    words,
    sizesPt: [...sizes].sort((x, y) => x - y),
    weights: [...weights].sort(),
  };
});
console.log(JSON.stringify(report));

await page.pdf({ path: pdfPath, format: "A4", printBackground: true, preferCSSPageSize: true });
if (pngPath) await page.screenshot({ path: pngPath, fullPage: false });
await browser.close();

const problems = [];
if (!report.geist || report.fontsLoaded < 3) problems.push("Geist did not load");
if (report.spareMm.some((v) => v < MIN_SPARE_MM)) problems.push("a column is too full");
if (report.spareMm.some((v) => v > MAX_SPARE_MM)) problems.push("a column leaves too much empty space");
if (report.clipped.length) problems.push("text does not fit its box: " + report.clipped.join(" | "));
if (report.baseBottomMm > 297.2 || report.scrollHeightMm > 297.4) problems.push("the page is taller than A4");
if (report.words > MAX_WORDS) problems.push(`${report.words} words, more than ${MAX_WORDS}: too much text`);
if (report.sizesPt.length > MAX_SIZES) problems.push(`${report.sizesPt.length} font sizes (${report.sizesPt.join(", ")} pt), more than ${MAX_SIZES}`);
if (report.weights.length > MAX_WEIGHTS) problems.push(`${report.weights.length} font weights, more than ${MAX_WEIGHTS}`);
if (problems.length) {
  console.error("LAYOUT: " + problems.join("; "));
  process.exit(1);
}
