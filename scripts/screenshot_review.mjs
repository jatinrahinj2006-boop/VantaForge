#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

async function loadPlaywright() {
  try {
    return await import("playwright");
  } catch (error) {
    console.error("Playwright is required for screenshot review.");
    console.error("Install it in the target project with: npm install -D playwright");
    process.exit(2);
  }
}

function parseArgs(argv) {
  const args = {
    url: null,
    out: "vantaforge-screenshots",
    wait: 1000,
    timeout: 30000,
    waitUntil: "domcontentloaded",
    failOnIssues: false,
  };

  for (let index = 2; index < argv.length; index += 1) {
    const value = argv[index];
    if (value === "--url") args.url = argv[++index];
    else if (value === "--out") args.out = argv[++index];
    else if (value === "--wait") args.wait = Number(argv[++index]);
    else if (value === "--timeout") args.timeout = Number(argv[++index]);
    else if (value === "--waitUntil") args.waitUntil = argv[++index];
    else if (value === "--fail-on-issues") args.failOnIssues = true;
  }

  if (!args.url) {
    console.error("Usage: node screenshot_review.mjs --url http://localhost:5173 --out screenshots [--wait <ms>] [--timeout <ms>] [--waitUntil <strategy>] [--fail-on-issues]");
    process.exit(2);
  }

  return args;
}

function luminance(r, g, b) {
  const channels = [r, g, b].map((value) => {
    const channel = value / 255;
    return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

async function inspectPage(page) {
  return page.evaluate(() => {
    const viewportWidth = window.innerWidth;
    const viewportHeight = window.innerHeight;
    const issues = [];

    function selectorFor(element) {
      if (!element || !element.tagName) return "unknown";
      const tag = element.tagName.toLowerCase();
      if (element.id) return `${tag}#${element.id}`;
      const classes = typeof element.className === "string"
        ? element.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join(".")
        : "";
      return classes ? `${tag}.${classes}` : tag;
    }

    const all = Array.from(document.querySelectorAll("body *"));
    const interactive = Array.from(document.querySelectorAll("button, a, input, select, textarea, [role='button'], [tabindex]"));
    const images = Array.from(document.images);
    const sections = Array.from(document.querySelectorAll("section, main > div, article"));

    function parseColor(value) {
      const match = value.match(/rgba?\(([^)]+)\)/);
      if (!match) return null;
      const parts = match[1].split(",").map((part) => Number.parseFloat(part.trim()));
      if (parts.length < 3) return null;
      if (document.fonts && document.fonts.size > 0) {
      const failedFonts = Array.from(document.fonts).filter((font) => font.status === "error");
      if (failedFonts.length > 0) {
        issues.push({
          type: "font-load-failure",
          selector: "document.fonts",
          text: `${failedFonts.length} font face(s) failed to load: ${failedFonts.slice(0, 3).map((f) => f.family).join(", ")}`,
        });
      }
    }

    return { r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1 };
    }

    function luminanceValue(color) {
      const channels = [color.r, color.g, color.b].map((value) => {
        const channel = value / 255;
        return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
    }

    function contrastRatio(foreground, background) {
      const fg = luminanceValue(foreground);
      const bg = luminanceValue(background);
      const lighter = Math.max(fg, bg);
      const darker = Math.min(fg, bg);
      return (lighter + 0.05) / (darker + 0.05);
    }

    function effectiveBackground(element) {
      let current = element;
      while (current && current !== document.documentElement) {
        const color = parseColor(window.getComputedStyle(current).backgroundColor);
        if (color && color.a > 0.75) return color;
        current = current.parentElement;
      }
      return parseColor(window.getComputedStyle(document.body).backgroundColor) || { r: 255, g: 255, b: 255, a: 1 };
    }

    for (const element of all) {
      const rect = element.getBoundingClientRect();
      const style = window.getComputedStyle(element);
      if (rect.width === 0 || rect.height === 0) continue;

      if (rect.right > viewportWidth + 1 || rect.left < -1) {
        issues.push({
          type: "horizontal-overflow",
          selector: selectorFor(element),
          text: element.textContent?.trim().slice(0, 80) || element.tagName,
          width: Math.round(rect.width),
        });
      }

      if (element.scrollWidth > element.clientWidth + 2 && style.overflowX !== "visible") {
        issues.push({
          type: "text-or-content-clipping",
          selector: selectorFor(element),
          text: element.textContent?.trim().slice(0, 80) || element.tagName,
          scrollWidth: element.scrollWidth,
          clientWidth: element.clientWidth,
        });
      }

      const text = element.textContent?.trim() || "";
      const hasOwnText = Array.from(element.childNodes).some((node) => node.nodeType === Node.TEXT_NODE && node.textContent?.trim());
      if (hasOwnText && text.length > 0) {
        const fontSize = Number.parseFloat(style.fontSize || "0");
        if (fontSize > 0 && fontSize < 11 && text.length > 12) {
          issues.push({
            type: "tiny-readable-text",
            selector: selectorFor(element),
            text: text.slice(0, 80),
            fontSize: Math.round(fontSize * 10) / 10,
          });
        }

        const foreground = parseColor(style.color);
        const background = effectiveBackground(element);
        if (foreground && background) {
          const ratio = contrastRatio(foreground, background);
          if (ratio < 3.8 && fontSize < 24 && text.length > 8) {
            issues.push({
              type: "low-text-contrast",
              selector: selectorFor(element),
              text: text.slice(0, 80),
              contrast: Math.round(ratio * 100) / 100,
            });
          }
        }
      }
    }

    for (const element of interactive) {
      const rect = element.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0 && (rect.width < 32 || rect.height < 32)) {
        issues.push({
          type: "small-touch-target",
          selector: selectorFor(element),
          text: element.textContent?.trim().slice(0, 80) || element.getAttribute("aria-label") || element.tagName,
          width: Math.round(rect.width),
          height: Math.round(rect.height),
        });
      }
    }

    const firstViewportInteractive = interactive.filter((element) => {
      const rect = element.getBoundingClientRect();
      const style = window.getComputedStyle(element);
      return rect.width > 0 && rect.height > 0 && rect.top < viewportHeight && rect.bottom > 0 && style.visibility !== "hidden" && style.opacity !== "0";
    });
    const ctaWords = /book|buy|reserve|request|start|try|join|subscribe|contact|order|apply|demo|get|view|download|sign/i;
    const firstViewportCTA = firstViewportInteractive.find((element) => {
      const text = `${element.textContent || ""} ${element.getAttribute("aria-label") || ""} ${element.className || ""}`;
      const rect = element.getBoundingClientRect();
      return ctaWords.test(text) && rect.width >= 44 && rect.height >= 32;
    });
    if (!firstViewportCTA && firstViewportInteractive.length > 0) {
      issues.push({
        type: "weak-cta-discoverability",
        text: "No clear primary CTA detected in first viewport",
      });
    }

    for (const image of images) {
      if (!image.complete || image.naturalWidth === 0) {
        issues.push({
          type: "broken-image",
          text: image.getAttribute("src") || "unknown image",
        });
      }
      const alt = image.getAttribute("alt") || "";
      const rect = image.getBoundingClientRect();
      if (rect.width > 160 && rect.height > 120 && alt.length < 8) {
        issues.push({
          type: "weak-image-alt",
          text: image.getAttribute("src") || "image",
        });
      }
    }

    const firstViewportImages = images.filter((image) => {
      const rect = image.getBoundingClientRect();
      return rect.width > 120 && rect.height > 90 && rect.top < viewportHeight && rect.bottom > 0 && image.complete && image.naturalWidth > 0;
    });
    const firstViewportCanvas = Array.from(document.querySelectorAll("canvas, video, spline-viewer, iframe")).filter((element) => {
      const rect = element.getBoundingClientRect();
      return rect.width > 160 && rect.height > 120 && rect.top < viewportHeight && rect.bottom > 0;
    });
    if (firstViewportImages.length === 0 && firstViewportCanvas.length === 0) {
      issues.push({
        type: "weak-first-viewport-product-signal",
        text: "No substantial media/product surface detected in first viewport. Verify the hero visually proves the product.",
      });
    }

    const meaningfulMediaCount = images.filter((image) => {
      const rect = image.getBoundingClientRect();
      return rect.width > 180 && rect.height > 120 && image.complete && image.naturalWidth > 0;
    }).length + firstViewportCanvas.length;
    const sectionCount = sections.filter((section) => {
      const rect = section.getBoundingClientRect();
      return rect.height > 160;
    }).length;
    if (sectionCount >= 5 && meaningfulMediaCount < 2) {
      issues.push({
        type: "low-visual-event-density",
        text: `${meaningfulMediaCount} substantial media/event element(s) across ${sectionCount} sections`,
      });
    }

    const canvases = Array.from(document.querySelectorAll("canvas"));
    for (let i = 0; i < canvases.length; i++) {
      const canvas = canvases[i];
      try {
        const ctx = canvas.getContext("2d");
        if (ctx) {
          const w = canvas.width || canvas.offsetWidth;
          const h = canvas.height || canvas.offsetHeight;
          if (w > 0 && h > 0) {
            const imageData = ctx.getImageData(Math.floor(w/2) - 5, Math.floor(h/2) - 5, 10, 10);
            const data = imageData.data;
            let allSame = true;
            const r0 = data[0], g0 = data[1], b0 = data[2], a0 = data[3];
            for (let j = 0; j < data.length; j += 4) {
              if (data[j] !== r0 || data[j+1] !== g0 || data[j+2] !== b0 || data[j+3] !== a0) {
                allSame = false;
                break;
              }
            }
            if (allSame) {
              issues.push({
                type: "blank-canvas",
                text: canvas.id || `canvas-${i}`,
              });
            }
          }
        }
      } catch (e) {
      }
    }

    if (document.fonts && document.fonts.size > 0) {
      const failedFonts = Array.from(document.fonts).filter((font) => font.status === "error");
      if (failedFonts.length > 0) {
        issues.push({
          type: "font-load-failure",
          selector: "document.fonts",
          text: `${failedFonts.length} font face(s) failed to load: ${failedFonts.slice(0, 3).map((f) => f.family).join(", ")}`,
        });
      }
    }

    return {
      title: document.title,
      viewport: { width: viewportWidth, height: viewportHeight },
      bodyTextLength: document.body.innerText.trim().length,
      interactiveCount: interactive.length,
      imageCount: images.length,
      firstViewportInteractiveCount: firstViewportInteractive.length,
      meaningfulMediaCount,
      sectionCount,
      canvasCount: canvases.length,
      issues: issues.slice(0, 80),
    };
  });
}

function deduplicateIssues(issues) {
  const seen = new Set();
  const deduplicated = [];
  for (const issue of issues) {
    const key = `${issue.type}+${issue.text}`;
    if (!seen.has(key)) {
      seen.add(key);
      deduplicated.push(issue);
    }
  }
  return deduplicated;
}

async function main() {
  const args = parseArgs(process.argv);
  const { chromium } = await loadPlaywright();

  fs.mkdirSync(args.out, { recursive: true });

  const browser = await chromium.launch();
  const viewports = [
    { name: "desktop", width: 1440, height: 1000 },
    { name: "tablet", width: 900, height: 1100 },
    { name: "mobile", width: 390, height: 844 },
    { name: "reduced-motion", width: 1440, height: 1000, reducedMotion: true },
  ];

  const report = {
    url: args.url,
    createdAt: new Date().toISOString(),
    viewports: [],
  };

  for (const viewport of viewports) {
    let page = null;
    try {
      page = await browser.newPage({ viewport: { width: viewport.width, height: viewport.height } });
      const runtimeErrors = [];
      if (viewport.name === "desktop") {
        page.on("pageerror", (err) => runtimeErrors.push({ type: "console-error", selector: "window", text: err.message.slice(0, 140) }));
        page.on("console", (msg) => {
          if (msg.type() === "error") runtimeErrors.push({ type: "console-error", selector: "console", text: msg.text().slice(0, 140) });
        });
        page.on("response", (res) => {
          if (res.status() >= 400) runtimeErrors.push({ type: "network-error", selector: res.url().slice(0, 100), text: `HTTP ${res.status()} for ${res.url().slice(0, 100)}` });
        });
      }
      if (viewport.reducedMotion) {
        await page.emulateMedia({ reducedMotion: "reduce" });
      }
      await page.goto(args.url, { waitUntil: args.waitUntil, timeout: args.timeout });
      await page.waitForTimeout(args.wait);

      const screenshot = path.join(args.out, `${viewport.name}.png`);
      await page.screenshot({ path: screenshot, fullPage: true });
      const inspection = await inspectPage(page);
      if (runtimeErrors.length > 0) {
        inspection.issues.push(...runtimeErrors.slice(0, 10));
      }
      inspection.issues = deduplicateIssues(inspection.issues);
      if (viewport.reducedMotion) {
        inspection.viewportNote = "Tested with reduced-motion media feature";
      }
      report.viewports.push({ ...viewport, screenshot, inspection });
    } catch (error) {
      report.viewports.push({
        ...viewport,
        screenshot: null,
        inspection: { error: error.message, issues: [] },
      });
    } finally {
      if (page) {
        await page.close();
      }
    }
  }

  // Pass A — "scrolled-midpoint": Scroll to 50% and capture
  let page = null;
  try {
    page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    await page.goto(args.url, { waitUntil: args.waitUntil, timeout: args.timeout });
    await page.waitForTimeout(args.wait);

    // Get initial state for comparison
    const initialState = await inspectPage(page);
    initialState.issues = deduplicateIssues(initialState.issues);

    // Scroll to 50% of document height
    const scrollTarget = await page.evaluate(() => {
      return Math.floor(document.body.scrollHeight * 0.5);
    });
    await page.evaluate((target) => window.scrollTo(0, target), scrollTarget);
    await page.waitForTimeout(1000); // Wait for scroll-triggered animations

    const screenshot = path.join(args.out, "scrolled-midpoint.png");
    await page.screenshot({ path: screenshot, fullPage: true });
    const scrolledInspection = await inspectPage(page);
    const stuckInvisible = await page.evaluate(() => {
      const vh = window.innerHeight;
      return Array.from(document.querySelectorAll("section, article, main > div, h1, h2"))
        .filter((el) => {
          const r = el.getBoundingClientRect();
          const s = window.getComputedStyle(el);
          return r.width > 40 && r.height > 20 && r.top < vh && r.bottom > 0 && s.opacity === "0";
        })
        .slice(0, 5)
        .map((el) => ({
          type: "scroll-stuck-invisible",
          selector: el.id ? `${el.tagName.toLowerCase()}#${el.id}` : el.tagName.toLowerCase(),
          text: (el.textContent || "").trim().slice(0, 80) || el.tagName,
        }));
    });
    if (stuckInvisible.length > 0) {
      scrolledInspection.issues.push(...stuckInvisible);
    }
    scrolledInspection.issues = deduplicateIssues(scrolledInspection.issues);

    // Compare to initial state
    const interactiveCountDiff = Math.abs(scrolledInspection.interactiveCount - initialState.interactiveCount);
    const bodyTextLengthDiff = Math.abs(scrolledInspection.bodyTextLength - initialState.bodyTextLength);
    const flags = [];
    if (interactiveCountDiff > 5) {
      flags.push(`interactiveCount changed by ${interactiveCountDiff} (initial: ${initialState.interactiveCount}, scrolled: ${scrolledInspection.interactiveCount})`);
    }
    if (bodyTextLengthDiff > 100) {
      flags.push(`bodyTextLength changed by ${bodyTextLengthDiff} (initial: ${initialState.bodyTextLength}, scrolled: ${scrolledInspection.bodyTextLength})`);
    }
    if (flags.length > 0) {
      scrolledInspection.flags = flags;
    }

    report.viewports.push({ name: "scrolled-midpoint", screenshot, inspection: scrolledInspection });
  } catch (error) {
    report.viewports.push({
      name: "scrolled-midpoint",
      screenshot: null,
      inspection: { error: error.message, issues: [] },
    });
  } finally {
    if (page) {
      await page.close();
    }
  }

  // Pass B — "hover-cta": Find and hover the first CTA button
  page = null;
  try {
    page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    await page.goto(args.url, { waitUntil: args.waitUntil, timeout: args.timeout });
    await page.waitForTimeout(args.wait);

    // Find first button with "cta", "primary", or "hero" in class or text
    const ctaIndex = await page.evaluate(() => {
      const buttons = Array.from(document.querySelectorAll("button, a, [role='button']"));
      const idx = buttons.findIndex((btn) => {
        const className = btn.className?.toString().toLowerCase() || "";
        const text = btn.textContent?.toLowerCase() || "";
        const ariaLabel = btn.getAttribute("aria-label")?.toLowerCase() || "";
        return className.includes("cta") || className.includes("primary") || className.includes("hero") || text.includes("cta") || text.includes("primary") || text.includes("hero") || ariaLabel.includes("cta") || ariaLabel.includes("primary") || ariaLabel.includes("hero");
      });
      return idx >= 0 ? idx : (buttons.length > 0 ? 0 : -1);
    });

    let hoverTargetFound = false;
    if (ctaIndex >= 0) {
      hoverTargetFound = true;
      await page.locator("button, a, [role='button']").nth(ctaIndex).hover();
      await page.waitForTimeout(500);
    }

    const screenshot = path.join(args.out, "hover-cta.png");
    await page.screenshot({ path: screenshot, fullPage: true });
    const hoverInspection = await inspectPage(page);
    hoverInspection.issues = deduplicateIssues(hoverInspection.issues);
    hoverInspection.hoverTargetFound = hoverTargetFound;

    report.viewports.push({ name: "hover-cta", screenshot, inspection: hoverInspection });
  } catch (error) {
    report.viewports.push({
      name: "hover-cta",
      screenshot: null,
      inspection: { error: error.message, issues: [] },
    });
  } finally {
    if (page) {
      await page.close();
  }
  }

  await browser.close();

  const reportPath = path.join(args.out, "report.json");
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));

  console.log(`Screenshot review complete: ${reportPath}`);
  for (const viewport of report.viewports) {
    const issueCount = viewport.inspection?.issues?.length || 0;
    console.log(`- ${viewport.name}: ${issueCount} issue(s), screenshot ${viewport.screenshot}`);
  }

  if (args.failOnIssues) {
    const totalIssues = report.viewports.reduce((sum, vp) => sum + (vp.inspection?.issues?.length || 0), 0);
    if (totalIssues > 0) {
      console.error(`Fail-on-issues: found ${totalIssues} total issues`);
      process.exit(1);
    }
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
