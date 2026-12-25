// Draws the pictures of the tutorial videos in Chrome. Use: node make_tutorials.cjs <bundle.js> <dots.js> <output folder> [every Nth picture]
const puppeteer = require("puppeteer-core"), fs = require("fs"), path = require("path");
const [bundle, dots, out, every = "1"] = process.argv.slice(2);
(async () => {
  const chrome = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(fs.existsSync);
  const browser = await puppeteer.launch({ executablePath: chrome, headless: true });
  await Promise.all(["sources", "clock", "weak", "private"].map(async (name) => {
    const page = await browser.newPage();
    page.on("pageerror", (error) => console.log(name, error.message));
    await page.setContent("<!doctype html><body></body>");
    await page.addScriptTag({ path: dots });
    await page.addScriptTag({ path: bundle });
    fs.mkdirSync(path.join(out, name), { recursive: true });
    const total = await page.evaluate((n) => start(n), name);
    for (let i = 0; i < total; i += 15) {
      const pictures = await page.evaluate((n) => Array.from({ length: n }, () => frame()), Math.min(15, total - i));
      pictures.forEach((data, k) => { if ((i + k) % Number(every) === 0) fs.writeFileSync(path.join(out, name, String(i + k).padStart(4, "0") + ".jpg"), Buffer.from(data.split(",")[1], "base64")); });
    }
    console.log(name, total);
  }));
  await browser.close();
})().catch((error) => { console.log(error.message); process.exit(1); });
