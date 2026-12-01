#!/usr/bin/env python3
"""Capture laboratory UI screenshots for Practicals 6–12."""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5176"
ROOT = Path("/workspace/iwd_dhaarmi")
SAMPLES = ROOT / "iwd_lab_app" / "samples"
DIRS = {n: ROOT / f"screenshots-exp{n}" for n in range(6, 13)}
for path in DIRS.values():
    path.mkdir(parents=True, exist_ok=True)

SPEECH_MOCK = r"""
(() => {
  class FakeSpeechRecognition {
    constructor() {
      this.lang = "en-IN";
      this.interimResults = true;
      this.continuous = false;
      this.onstart = null;
      this.onresult = null;
      this.onerror = null;
      this.onend = null;
    }
    start() {
      if (this.onstart) this.onstart();
      const fire = (text, isFinal) => {
        const result = [{ transcript: text, confidence: 0.97 }];
        result.isFinal = isFinal;
        result.length = 1;
        const results = [result];
        results.length = 1;
        results.item = (i) => results[i];
        if (this.onresult) this.onresult({ resultIndex: 0, results });
      };
      this._t1 = setTimeout(() => fire("I really enjoyed this product", false), 250);
      this._t2 = setTimeout(() => {
        fire("I really enjoyed this product.", true);
        if (this.onend) this.onend();
      }, 700);
    }
    stop() {
      if (this.onend) this.onend();
    }
    abort() {
      if (this.onend) this.onend();
    }
  }
  window.SpeechRecognition = FakeSpeechRecognition;
  window.webkitSpeechRecognition = FakeSpeechRecognition;
  window.__speechMocked = true;
})();
"""

DENIED_MOCK = r"""
(() => {
  class DeniedSpeechRecognition {
    constructor() {
      this.onstart = null;
      this.onerror = null;
      this.onend = null;
      this.onresult = null;
    }
    start() {
      if (this.onstart) this.onstart();
      setTimeout(() => {
        if (this.onerror) this.onerror({ error: "not-allowed" });
        if (this.onend) this.onend();
      }, 150);
    }
    stop() {}
    abort() {}
  }
  window.SpeechRecognition = DeniedSpeechRecognition;
  window.webkitSpeechRecognition = DeniedSpeechRecognition;
})();
"""

UNSUPPORTED = r"""
(() => {
  try { delete window.SpeechRecognition; } catch (e) {}
  try { delete window.webkitSpeechRecognition; } catch (e) {}
  window.SpeechRecognition = undefined;
  window.webkitSpeechRecognition = undefined;
})();
"""


def context(browser, width=1280, height=800, scripts=None, color_scheme="dark"):
    ctx = browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=2,
        color_scheme=color_scheme,
        locale="en-IN",
    )
    ctx.add_init_script("""try { localStorage.setItem("dhaarmi-lab-theme", "dark"); } catch (e) {}""")
    for script in scripts or []:
        ctx.add_init_script(script)
    return ctx


def shot(page, dest: Path, full=True):
    dest.parent.mkdir(parents=True, exist_ok=True)
    page.wait_for_timeout(250)
    page.screenshot(path=str(dest), full_page=full)
    print("wrote", dest)


def wait_api(page, text=None, timeout=20000):
    page.wait_for_timeout(300)
    if text:
        page.get_by_text(text, exact=False).first.wait_for(timeout=timeout)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--font-render-hinting=none"])

        # ----- Exp 6 + 7 + 8 + 12 desktop (standard context) -----
        ctx = context(browser)
        page = ctx.new_page()

        page.goto(f"{BASE}/sentiment", wait_until="networkidle")
        shot(page, DIRS[6] / "sentiment-empty.png")
        page.fill("#sentiment-text", "I really enjoyed this product.")
        wait_api(page, "Positive")
        shot(page, DIRS[6] / "sentiment-positive.png")
        page.fill("#sentiment-text", "I am very disappointed with this product.")
        wait_api(page, "Negative")
        shot(page, DIRS[6] / "sentiment-negative.png")
        page.fill("#sentiment-text", "The meeting is scheduled for Monday afternoon.")
        wait_api(page, "Neutral")
        shot(page, DIRS[6] / "sentiment-neutral.png")
        # live typing already covered; capture loading by intercepting is optional

        page.goto(f"{BASE}/iris", wait_until="networkidle")
        page.get_by_role("button", name="Setosa sample").click()
        wait_api(page, "Iris-setosa")
        shot(page, DIRS[6] / "iris-setosa.png")
        page.get_by_role("button", name="Versicolor sample").click()
        wait_api(page, "Iris-versicolor")
        shot(page, DIRS[6] / "iris-versicolor.png")
        page.get_by_role("button", name="Virginica sample").click()
        wait_api(page, "Iris-virginica")
        shot(page, DIRS[6] / "iris-virginica.png")

        page.goto(f"{BASE}/performance", wait_until="networkidle")
        wait_api(page, "Iris Random Forest")
        page.wait_for_timeout(600)
        shot(page, DIRS[7] / "performance-full.png")
        page.locator("#iris-random-forest").screenshot(path=str(DIRS[7] / "performance-iris.png"))
        page.locator("#sentiment-tfidf-logreg").screenshot(path=str(DIRS[7] / "performance-sentiment.png"))

        page.goto(f"{BASE}/image", wait_until="networkidle")
        shot(page, DIRS[8] / "image-empty.png")
        page.set_input_files("#image-input", str(SAMPLES / "golden-retriever.jpg"))
        page.get_by_role("button", name="Classify image").click()
        wait_api(page, "golden retriever", timeout=30000)
        shot(page, DIRS[8] / "image-golden-retriever.png")
        page.set_input_files("#image-input", str(SAMPLES / "tabby-cat.jpg"))
        page.get_by_role("button", name="Classify image").click()
        wait_api(page, "tiger cat", timeout=30000)
        shot(page, DIRS[8] / "image-tabby-cat.png")
        page.set_input_files("#image-input", str(SAMPLES / "sunflower.jpg"))
        page.get_by_role("button", name="Classify image").click()
        wait_api(page, "daisy", timeout=30000)
        shot(page, DIRS[8] / "image-sunflower.png")
        page.goto(f"{BASE}/image", wait_until="networkidle")
        page.evaluate("() => document.getElementById('image-input').removeAttribute('accept')")
        page.set_input_files("#image-input", str(SAMPLES / "not-an-image.txt"))
        page.get_by_role("button", name="Classify image").click()
        page.get_by_text("Only JPEG, PNG, WEBP or GIF", exact=False).wait_for(timeout=10000)
        shot(page, DIRS[8] / "image-rejected.png")

        page.goto(f"{BASE}/", wait_until="networkidle")
        page.wait_for_timeout(700)
        shot(page, DIRS[12] / "dashboard.png")

        page.goto(f"{BASE}/history", wait_until="networkidle")
        page.wait_for_timeout(400)
        shot(page, DIRS[12] / "history.png")
        ctx.close()

        # mobile shots
        phone = context(browser, width=390, height=844)
        ppage = phone.new_page()
        for route, dest in [
            (f"{BASE}/sentiment", DIRS[6] / "sentiment-mobile.png"),
            (f"{BASE}/performance", DIRS[7] / "performance-mobile.png"),
            (f"{BASE}/image", DIRS[8] / "image-mobile.png"),
            (f"{BASE}/", DIRS[12] / "dashboard-mobile.png"),
        ]:
            ppage.goto(route, wait_until="networkidle")
            ppage.wait_for_timeout(500)
            shot(ppage, dest, full=True)
        phone.close()

        # ----- Exp 9: mocked speech success -----
        speech_ctx = context(browser, scripts=[SPEECH_MOCK])
        sp = speech_ctx.new_page()
        sp.goto(f"{BASE}/sentiment", wait_until="networkidle")
        # Click mic; mock will fill interim then final, which fills the textarea through onTranscript
        sp.get_by_title("Start voice input").click()
        sp.get_by_text("Listening", exact=False).first.wait_for(timeout=5000)
        shot(sp, DIRS[9] / "speech-listening.png")
        wait_api(sp, "Positive", timeout=15000)
        shot(sp, DIRS[9] / "speech-transcript-positive.png")
        # feature detect note
        flag = sp.evaluate("() => window.__speechMocked === true && !!(window.SpeechRecognition || window.webkitSpeechRecognition)")
        print("speech mock active:", flag)
        # also record whether Chromium exposes a real API without mock, in a clean page
        speech_ctx.close()

        native = context(browser)
        npage = native.new_page()
        npage.goto(f"{BASE}/sentiment", wait_until="networkidle")
        exposed = npage.evaluate("() => !!(window.SpeechRecognition || window.webkitSpeechRecognition)")
        print("native webkitSpeechRecognition present:", exposed)
        shot(npage, DIRS[9] / "speech-native-ui.png")
        native.close()

        denied = context(browser, scripts=[DENIED_MOCK])
        dp = denied.new_page()
        dp.goto(f"{BASE}/sentiment", wait_until="networkidle")
        dp.get_by_title("Start voice input").click()
        dp.get_by_text("Microphone permission was denied", exact=False).wait_for(timeout=5000)
        shot(dp, DIRS[9] / "speech-permission-denied.png")
        denied.close()

        uns = context(browser, scripts=[UNSUPPORTED])
        up = uns.new_page()
        up.goto(f"{BASE}/sentiment", wait_until="networkidle")
        up.get_by_text("Voice input is not supported", exact=False).wait_for(timeout=5000)
        shot(up, DIRS[9] / "speech-unsupported.png")
        uns.close()

        browser.close()
        print("done")


if __name__ == "__main__":
    main()
