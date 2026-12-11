// Renders cover.html (characters layer + glass pills) to the final cover:
// 2000 px from the original-size layer, 3600 px (12 in at 300 dpi) from the enlarged layer.
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const browser = await chromium.launch();
  const jobs = [[1, "", "cover-12x12-final.png"], [1.8, "#print", "cover-12x12-final@300dpi.png"]];
  for (const [scale, hash, name] of jobs) {
    const page = await browser.newPage({ viewport: { width: 2000, height: 2000 }, deviceScaleFactor: scale });
    await page.goto("file://" + path.join(__dirname, "cover.html") + hash);
    await page.evaluate(() => document.fonts.ready);
    const font = await page.evaluate(() => document.fonts.check("27px Inter"));
    if (!font) throw new Error("Inter is not available");
    await page.waitForLoadState("networkidle");
    await page.waitForFunction(() => window.fitted);
    console.log("font size", (await page.evaluate(() => window.fitted)).toFixed(1));
    await page.screenshot({ path: path.join(__dirname, name) });
    console.log("saved", name);
    await page.close();
  }
  await browser.close();
})();
