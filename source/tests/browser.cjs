// Run from the checkout with Playwright available on NODE_PATH.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({
    channel: process.env.CHROME_CHANNEL || "chrome",
    headless: true,
    args: ["--no-proxy-server"],
  });
  try {
    for (const url of [
      process.env.SEBMONO_SITE ||
        pathToFileURL(path.resolve("build/site/index.html")).href,
      pathToFileURL(path.resolve("Compare.html")).href,
    ]) {
      const page = await browser.newPage({
        viewport: { width: 1250, height: 910 },
      });
      const errors = [];
      const files = new Set();
      page.on("pageerror", (err) => errors.push(err.message));
      page.on("request", (r) => {
        if (!r.url().startsWith("data:")) files.add(r.url());
      });
      page.on("dialog", (d) => d.dismiss());
      await page.goto(url);
      await page.waitForFunction(
        () =>
          document.querySelectorAll("#primary [data-loaded=true]").length === 5,
      );
      if (url.includes("Compare.html")) assert.equal(files.size, 1);
      else {
        const fs = require("node:fs");
        const size = [...files].reduce(
          (n, f) =>
            n +
            fs.statSync(
              "build/site/" +
                (f === url
                  ? "index.html"
                  : "fonts/" +
                    decodeURIComponent(new URL(f).pathname.split("/").pop())),
            ).size,
          0,
        );
        console.log("Initial uncompressed bytes", size);
        assert(size < 5 * 1024 * 1024);
        assert(![...files].some((f) => f.includes("JetBrains")));
      }
      for (const row of await page.locator("#others article").all())
        await row.scrollIntoViewIfNeeded();
      await page.waitForFunction(
        () => document.querySelectorAll("[data-loaded=true]").length === 16,
      );
      const loaded = await page.evaluate(async () => {
        const fonts = [...document.fonts];
        await Promise.all(fonts.map((font) => font.load()));
        return fonts.filter((font) => font.status === "loaded").length;
      });
      assert.equal(loaded, 91);
      await page.click('[data-panel="terminal"]');
      await page.selectOption("#viewport", "960");
      await page.check("#cells");
      await page.waitForFunction(
        () => document.querySelector("#primary b").textContent === "144 cols",
      );
      assert.deepEqual(
        await page.locator("#primary b").allTextContents(),
        [144, 139, 126, 121, 116].map((n) => n + " cols"),
      );
      await page.click('[data-panel="operators"]');
      await page.check("#ss11");
      assert.equal(await page.inputValue("#edition"), "Code");
      assert.equal(await page.isChecked("#liga"), false);
      await page.click('[data-panel="features"]');
      await page.check("#cv04");
      await page.check("#equal");
      await page.selectOption("#sample", "Your text");
      await page.fill("#custom", "private-input 🔥");
      await page.click("#share");
      assert(!page.url().includes("private-input"));
      assert(page.url().includes("ss11=1"));
      await page.reload();
      assert(await page.isChecked("#cv04"));
      await page.click('[data-panel="inspect"]');
      await page.selectOption("#range", "Technical arrows");
      await page.click('#characters [aria-label="U+27F5"]');
      assert((await page.textContent("#info")).includes("uni27F5"));
      await page.fill("#glyph", "U+1F600");
      assert((await page.textContent("#info")).includes("Absent"));
      await page.click('[data-panel="config"]');
      for (const app of await page.locator("#app option").allTextContents()) {
        await page.selectOption("#app", app);
        assert(
          (await page.textContent("#snippet")).includes("SebMono Nano Code"),
        );
      }
      await page.setViewportSize({ width: 375, height: 740 });
      await page.click('[data-panel="pick"]');
      await page.click("#none");
      await page.check("#font0");
      await page.check("#font13");
      const rects = await page
        .locator("article:visible pre")
        .evaluateAll((nodes) => nodes.map((n) => n.getBoundingClientRect()));
      assert.equal(rects.length, 2);
      assert(
        rects[0].bottom <= rects[1].top && rects[0].left === rects[1].left,
      );
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await page.click("#reset");
      assert.equal(await page.locator("#primary article:visible").count(), 5);
      assert.deepEqual(errors, []);
      console.log("Passed", url);
      await page.close();
    }
  } finally {
    await browser.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
