// Print an edition's HTML to PDF with Chromium and refuse anything that is not exactly one A4 page.
//   node scripts/render.mjs <edition.html> <edition.pdf> [preview.png]
// Also counts the words a reader has to read (everything except the small print): the edition
// must be readable in five minutes, so more than MAX_WORDS fails the build.
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const MAX_WORDS = 850; // five minutes at a careful 170 words a minute
const MIN_SPARE_MM = 1; // every column keeps at least this much air
const MAX_SPARE_MM = 9; // and no more than this, or the page looks unfinished

const [htmlPath, pdfPath, pngPath] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.resolve(htmlPath)).href);
await page.evaluate(() => document.fonts.ready);

const report = await page.evaluate(() => {
  const mm = (px) => Math.round((px / 96) * 25.4 * 10) / 10;
  const pageEl = document.querySelector(".page");
  const base = document.querySelector(".base").getBoundingClientRect();
  // spare height of a column = its height minus the natural height of its blocks
  const spare = [...document.querySelectorAll(".col")].map((col) => {
    let used = 0;
    for (const el of col.children) {
      const cs = getComputedStyle(el);
      used += el.getBoundingClientRect().height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
    }
    return mm(col.getBoundingClientRect().height - used);
  });
  // text that sticks out of its own box (a label too long for a tile, for example)
  const clipped = [...document.querySelectorAll("h1, .stat .l, .stat .v, .fact .fig, .co .big, .co .h")]
    .filter((el) => el.scrollWidth > el.clientWidth + 1)
    .map((el) => el.textContent.trim());
  const clone = pageEl.cloneNode(true);
  clone.querySelectorAll(".fine, figcaption, .statnote").forEach((el) => el.remove());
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
  };
});
console.log(JSON.stringify(report));

await page.pdf({ path: pdfPath, format: "A4", printBackground: true, preferCSSPageSize: true });
if (pngPath) await page.screenshot({ path: pngPath, fullPage: false });
await browser.close();

const problems = [];
if (!report.geist || report.fontsLoaded < 4) problems.push("Geist did not load");
if (report.spareMm.some((v) => v < MIN_SPARE_MM)) problems.push("a column does not fit above the calendar");
if (report.spareMm.some((v) => v > MAX_SPARE_MM)) problems.push("a column leaves too much empty space");
if (report.clipped.length) problems.push("text does not fit its box: " + report.clipped.join(" | "));
if (report.baseBottomMm > 297.2 || report.scrollHeightMm > 297.4) problems.push("the page is taller than A4");
if (report.words > MAX_WORDS) problems.push(`${report.words} words, more than ${MAX_WORDS}: not a five-minute read`);
if (problems.length) {
  console.error("LAYOUT: " + problems.join("; "));
  process.exit(1);
}
