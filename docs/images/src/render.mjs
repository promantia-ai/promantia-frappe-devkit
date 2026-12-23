// Draws the pictures of the guide: every <section id> in pictures.html becomes ../<id>.png at double size.
// Run it from a folder that has @playwright/test installed:  node <path to this file> [id]
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
const { chromium } = createRequire(process.cwd() + "/")("@playwright/test");
const at = (p) => fileURLToPath(new URL(p, import.meta.url));

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 830, height: 900 }, deviceScaleFactor: 2 });
await page.goto("file://" + at("pictures.html"));
await page.evaluate(() => document.fonts.ready);
for (const s of await page.locator("section").all()) {
	const id = await s.getAttribute("id");
	if (process.argv[2] && process.argv[2] !== id) continue;
	const cut = await s.evaluate((e) => [...e.querySelectorAll("*")].filter((x) => x.textContent && x.clientWidth && x.scrollWidth > x.clientWidth + 1).map((x) => x.textContent.slice(0, 40)));
	if (cut.length) throw new Error(`${id}: text does not fit: ${cut.join(" | ")}`);
	await s.screenshot({ path: at(`../${id}.png`) });
	console.log(id);
}
await browser.close();
