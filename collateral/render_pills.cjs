// Renders pills.html to transparent PNGs at 1x (2000 px cover) and 1.8x (3600 px cover).
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const browser = await chromium.launch();
  for (const [scale, name] of [[1, "pills.png"], [1.8, "pills@1.8x.png"]]) {
    const page = await browser.newPage({ viewport: { width: 1700, height: 130 }, deviceScaleFactor: scale });
    await page.goto("file://" + path.join(__dirname, "pills.html"));
    await page.evaluate(() => document.fonts.ready);
    const fonts = await page.evaluate(() => [...document.fonts].filter(f => f.status === "loaded").map(f => f.family));
    console.log(name, "fonts loaded:", [...new Set(fonts)].join(", "));
    await page.screenshot({ path: path.join(__dirname, name), omitBackground: true });
    await page.close();
  }
  await browser.close();
})();
