# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.66.0"]
# ///
"""Guard the layout and motion-preference invariants of the built site in dist/.

Headless Chromium on a local server over dist/. Geometry, DOM state and
emulated media only, never pixels, so the result does not depend on the GPU
or on the animation frame:

1. Nav row. From 821 to 1600 px the desktop nav row stays inside the viewport
   and on one line, FR/EN, home and blog, at 100/115/130/150 % text, with the
   home's token counter forced to nine digits.
2. Nav band. Phones to 1920 px, no visible text or control of the page sits
   under the logo, wordmark, links or menu button at any scroll step.
3. Nav ground. Transparent at the top of the page, the page's opaque ground
   once scrolled, at 1025/1366/1920 px, both themes, home, blog, an article
   and the projects page.
4. Accessibility button. It covers no visible text or control of the page and
   no nav mark, phones to wide touch screens.
5. Keyboard. Tab reaches the accessibility button, Enter opens the panel,
   Escape closes it and gives the focus back.
6. Anchors. After a nav or menu click and after a hash URL, the section is on
   screen with its top at or under the nav's bottom edge.
7. Direct links. /#tp-about and /#tp-cv, FR and EN, 1024/1025/1366/1920 px,
   with and without reduced motion: on screen and clear of the nav once the
   page says it is ready, and again after a reload.
8. Project cards. The cells compute an opaque ground in both themes.
9. Reduced motion. The custom cursor dot is not displayed and smooth scroll
   is off; flipping the system setting while the page is open applies at
   once, both ways, and never releases `Pause animations`. This half needs the
   WebGL scene, and fails if it does not start.
10. Fallback. With WebGL2 taken away the home still reads: no canvas, the
   project list in the work section, the page ready, a direct link landed.

Every page is measured once it stamps `<html data-tp-ready="true">` (layout
final, direct link landed), not after a fixed delay. TP_LEGACY_WAIT=1 waits a
fixed 900 ms instead: only to run these checks against builds older than the
stamp, to show they catch those builds' defects.

Usage: uv run scripts/check-layout.py dist
"""

from __future__ import annotations

import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeout

DIST_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
LEGACY_WAIT = os.environ.get("TP_LEGACY_WAIT") == "1"
ARTICLE = "/blog/ckad-dojo/"
NO_WEBGL = (
    "Object.defineProperty(window, 'WebGL2RenderingContext', { value: undefined });"
)

RED = "\033[0;31m"
GREEN = "\033[0;32m"
NC = "\033[0m"

VIS_JS = """
window.__vis = (el) => { if (!el) return false; const cs = getComputedStyle(el);
  if (cs.display === 'none' || cs.visibility === 'hidden') return false;
  let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity);
  return o > 0.05; };
window.__hit = (a, c) => Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 1;
window.__content = () => {
  const root = document.getElementById('tp-main') || document.querySelector('main');
  const out = [];
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    if (!n.textContent.trim() || !__vis(n.parentElement) || n.parentElement.closest('.tp-sr-grid')) continue;
    const rg = document.createRange(); rg.selectNodeContents(n);
    for (const r of rg.getClientRects()) if (r.width >= 2 && r.height >= 4) out.push({ r, what: n.textContent.trim().slice(0, 30) });
  }
  root.querySelectorAll('a, button, input, textarea, select').forEach((el) => {
    if (__vis(el) && !el.closest('.tp-sr-grid')) out.push({ r: el.getBoundingClientRect(), what: (el.textContent || el.name || '').trim().slice(0, 30) });
  });
  return out.filter((x) => x.r.bottom > 0 && x.r.top < innerHeight && x.r.right > 0 && x.r.left < innerWidth);
};
window.__band = () => { const nav = document.getElementById('tp-nav');
  const bg = getComputedStyle(nav).backgroundColor.match(/[\\d.]+/g) || [];
  return bg.length === 3 || (bg.length > 3 && parseFloat(bg[3]) >= 0.95) ? nav.getBoundingClientRect().bottom : 0; };
window.__clip = (r, band) => ({ left: r.left, right: r.right, top: Math.max(r.top, band), bottom: r.bottom });
window.__marks = () => {
  const m = [document.getElementById('tp-logo-face'), document.getElementById('tp-menu-toggle'), ...document.querySelectorAll('#tp-nav-links > *')];
  const word = document.getElementById('tp-logo-word'); if (word && word.getBoundingClientRect().width > 4) m.push(word);
  return m.filter((e) => __vis(e) && e.getBoundingClientRect().width > 1).map((e) => ({ r: e.getBoundingClientRect(), id: e.id || e.textContent.trim().slice(0, 16) }));
};
"""

ROW_JS = """
(digits) => {
  const tk = document.getElementById('tp-tokens');
  if (tk) tk.textContent = Number(digits).toLocaleString(document.documentElement.lang);
  const links = document.getElementById('tp-nav-links');
  if (!__vis(links)) return null;
  const items = [...links.children].filter((c) => __vis(c) && c.getBoundingClientRect().width > 1).map((c) => c.getBoundingClientRect());
  const line = parseFloat(getComputedStyle(links).fontSize) * 2.2;
  const logo = document.getElementById('tp-logo').getBoundingClientRect();
  const right = Math.max(...items.map((r) => r.right));
  if (right > innerWidth + 0.5) return `last item ends at ${Math.round(right)} px`;
  if (items.some((r) => r.height > line)) return 'an item wraps';
  if (items.some((r) => __hit(r, logo))) return 'an item runs into the logo';
  return null;
}
"""

# Content under an opaque nav band is hidden by it, not overlapped: it is clipped first.
BAND_JS = """
() => {
  const band = __band();
  for (const m of __marks()) for (const c of __content()) {
    const r = __clip(c.r, band);
    if (r.bottom > r.top && __hit(m.r, r)) return `"${c.what}" under ${m.id}`;
  }
  return null;
}
"""

BUTTON_JS = """
() => {
  const b = document.querySelector('.tp-a11y-open'); if (!__vis(b)) return 'button not visible';
  const r = b.getBoundingClientRect();
  for (const m of __marks()) if (__hit(m.r, r)) return `button over nav mark ${m.id}`;
  const band = __band();
  for (const c of __content()) { const cr = __clip(c.r, band); if (cr.bottom > cr.top && __hit(cr, r)) return `button over "${c.what}"`; }
  return null;
}
"""

FAILS: list[str] = []


def report(ok: bool, msg: str) -> None:
    """Print one result line and remember failures."""
    print(f"  {GREEN}✓{NC} {msg}" if ok else f"  {RED}✗{NC} {msg}")
    if not ok:
        FAILS.append(msg)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Static file handler without the per-request log line."""

    def log_message(self, format: str, *args: object) -> None:
        """Drop the access log."""


def serve(root: Path) -> tuple[http.server.ThreadingHTTPServer, str]:
    """Serve dist/ on a free localhost port in a daemon thread."""
    httpd = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root))
    )
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def page_at(
    browser: Browser,
    base: str,
    path: str,
    w: int,
    h: int,
    *,
    touch: bool = False,
    reduced: bool = True,
    theme: str = "dark",
    font: str | None = None,
    webgl: bool = True,
) -> Page:
    """A fresh context on `path`, local requests only, theme and text size preset, once ready."""
    ctx = browser.new_context(
        viewport={"width": w, "height": h},
        device_scale_factor=2 if touch else 1,
        is_mobile=touch,
        has_touch=touch,
        reduced_motion="reduce" if reduced else "no-preference",
    )
    init = f"try {{ localStorage.clear(); localStorage.setItem('tp-theme', '{theme}');"
    init += (
        f" localStorage.setItem('tp-a11y-font', '{font}'); }} catch (e) {{}}"
        if font
        else " } catch (e) {}"
    )
    ctx.add_init_script(init)
    if not webgl:
        ctx.add_init_script(NO_WEBGL)
    page = ctx.new_page()
    page.route(
        "**/*",
        lambda r: (
            r.continue_()
            if r.request.url.startswith(base) or r.request.url.startswith("data:")
            else r.abort()
        ),
    )
    page.goto(base + path, wait_until="load")
    page.add_script_tag(content=VIS_JS)
    wait_ready(page)
    return page


def wait_ready(page: Page) -> bool:
    """Wait for the page's own readiness stamp; record a failure if it never comes."""
    if LEGACY_WAIT:
        page.wait_for_timeout(900)
        return True
    try:
        page.wait_for_function(
            "document.documentElement.dataset.tpReady === 'true'", timeout=15000
        )
        return True
    except PlaywrightTimeout:
        report(False, f"{page.url}: no data-tp-ready after 15 s")
        return False


def settle(page: Page) -> None:
    """Wait until a glide or jump has stopped: the same scrollY twice, 100 ms apart."""
    last = None
    for _ in range(40):
        y = page.evaluate("scrollY")
        if y == last:
            return
        last = y
        page.wait_for_timeout(100)


ON_SCREEN_JS = """(id) => { const r = document.getElementById(id).getBoundingClientRect();
  const nav = document.getElementById('tp-nav').getBoundingClientRect().bottom;
  return r.top >= nav - 1 && r.top < innerHeight - 40 ? null : `top ${Math.round(r.top)} (nav ends ${Math.round(nav)}, viewport ${innerHeight})`; }"""


def scroll_scan(page: Page, js: str, step: int = 80) -> tuple[int, str | None]:
    """Run `js` at every scroll step; return the steps taken and the first problem."""
    total = page.evaluate("document.documentElement.scrollHeight - innerHeight")
    y, steps = 0, 0
    while y <= total:
        page.evaluate("(y) => window.scrollTo({ top: y, behavior: 'instant' })", y)
        page.wait_for_timeout(40)
        steps += 1
        problem = page.evaluate(js)
        if problem:
            return steps, f"{problem} at scroll {y}"
        y += step
    return steps, None


def check_nav_row(browser: Browser, base: str) -> None:
    """1. The desktop nav row fits from 821 to 1600 px at every text size."""
    print("=== Nav row fits (821-1600 px, text 100-150 %) ===")
    for path in ("/", "/en/", "/blog/", "/en/blog/"):
        for font in (None, "115", "130", "150"):
            page = page_at(browser, base, path, 1600, 800, font=font)
            bad = []
            for w in range(821, 1601, 16):
                page.set_viewport_size({"width": w, "height": 800})
                problem = page.evaluate(ROW_JS, 999999999)
                if problem:
                    bad.append(f"{w} px: {problem}")
            report(
                not bad,
                f"{path} text {font or 100} %"
                + (f": {bad[0]} (+{len(bad) - 1} more)" if bad else ""),
            )
            page.context.close()


def check_nav_band(browser: Browser, base: str) -> None:
    """2. No page content scrolls under the nav marks, phones to 1920 px."""
    print("=== Nav band ===")
    for name, w, h, touch, path, font in [
        ("390", 390, 844, True, "/", None),
        ("390 EN", 390, 844, True, "/en/", None),
        ("320", 320, 568, True, "/", None),
        ("768", 768, 1024, True, "/", None),
        ("1024", 1024, 768, False, "/", None),
        ("390 text 150 %", 390, 844, True, "/", "150"),
        ("390 /blog/", 390, 844, True, "/blog/", None),
        ("1025", 1025, 768, False, "/", None),
        ("1366", 1366, 768, False, "/", None),
        ("1366 EN", 1366, 768, False, "/en/", None),
        ("1920", 1920, 1080, False, "/", None),
        ("1366 article", 1366, 768, False, ARTICLE, None),
    ]:
        page = page_at(browser, base, path, w, h, touch=touch, font=font)
        steps, problem = scroll_scan(page, BAND_JS)
        report(problem is None, f"{name}: {problem or f'{steps} scroll steps clear'}")
        page.context.close()


def check_nav_ground(browser: Browser, base: str) -> None:
    """3. The nav is transparent at the top and takes the page's ground once scrolled."""
    print("=== Nav ground (>= 1025 px) ===")
    js = """() => { const nav = document.getElementById('tp-nav');
      const bg = (getComputedStyle(nav).backgroundColor.match(/[\\d.]+/g) || []).map(Number);
      const ground = getComputedStyle(document.documentElement).getPropertyValue('--ground').trim().split(/[\\s,]+/).map(Number);
      return { alpha: bg.length === 3 ? 1 : (bg[3] ?? 0), same: ground.length === 3 && ground.every((v, i) => v === bg[i]),
        bg: getComputedStyle(nav).backgroundColor }; }"""
    for theme in ("dark", "light"):
        for path in ("/", "/en/", "/blog/", ARTICLE, "/projects/"):
            bad = []
            for w, h in ((1025, 768), (1366, 768), (1920, 1080)):
                page = page_at(browser, base, path, w, h, theme=theme)
                top = page.evaluate(js)
                if top["alpha"] > 0.05:
                    bad.append(f"{w} px opaque at the top ({top['bg']})")
                page.evaluate("window.scrollTo({ top: 400, behavior: 'instant' })")
                try:
                    page.wait_for_function(
                        "document.getElementById('tp-nav').classList.contains('is-scrolled')",
                        timeout=3000,
                    )
                except PlaywrightTimeout:
                    bad.append(f"{w} px never marked scrolled")
                down = page.evaluate(js)
                if down["alpha"] < 1 or not down["same"]:
                    bad.append(f"{w} px scrolled ground {down['bg']}")
                page.context.close()
            report(
                not bad,
                f"{theme} {path}: "
                + (
                    bad[0]
                    if bad
                    else "transparent at the top, page ground once scrolled"
                ),
            )


def check_button(browser: Browser, base: str) -> None:
    """4. The accessibility button covers neither content nor nav marks."""
    print("=== Accessibility button placement ===")
    for name, w, h, touch, path in [
        ("390", 390, 844, True, "/"),
        ("768", 768, 1024, True, "/"),
        ("1024 touch", 1024, 768, True, "/"),
        ("1024 touch EN", 1024, 768, True, "/en/"),
        ("1024x1366 touch", 1024, 1366, True, "/"),
        ("1366x1024 touch", 1366, 1024, True, "/"),
        ("1366", 1366, 768, False, "/"),
    ]:
        page = page_at(browser, base, path, w, h, touch=touch)
        steps, problem = scroll_scan(page, BUTTON_JS)
        report(problem is None, f"{name}: {problem or f'{steps} scroll steps clear'}")
        page.context.close()


def check_keyboard(browser: Browser, base: str) -> None:
    """5. Tab, Enter and Escape on the accessibility button."""
    print("=== Keyboard path to the accessibility panel ===")
    for name, w, h, touch in [
        ("390", 390, 844, True),
        ("1024 touch", 1024, 768, True),
        ("1366", 1366, 768, False),
    ]:
        page = page_at(browser, base, "/", w, h, touch=touch)
        reached = False
        for _ in range(40):
            page.keyboard.press("Tab")
            if page.evaluate("!!document.activeElement.closest('.tp-a11y-open')"):
                reached = True
                break
        opened = closed = back = False
        if reached:
            page.keyboard.press("Enter")
            page.wait_for_timeout(300)
            opened = page.evaluate("!document.getElementById('tp-a11y-panel').hidden")
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            closed = page.evaluate("document.getElementById('tp-a11y-panel').hidden")
            back = page.evaluate("!!document.activeElement.closest('.tp-a11y-open')")
        report(
            reached and opened and closed and back,
            f"{name}: reached {reached}, Enter opens {opened}, Escape closes {closed}, focus back {back}",
        )
        page.context.close()


def check_anchors(browser: Browser, base: str) -> None:
    """6. A hash URL or a nav/menu click puts the section on screen, clear of the nav."""
    print("=== Anchor jumps land on screen, clear of the nav ===")
    for name, w, h, touch in [
        ("390", 390, 844, True),
        ("768", 768, 1024, True),
        ("1024", 1024, 768, False),
    ]:
        bad = []
        for target in ("tp-about", "tp-cv", "tp-contact"):
            page = page_at(browser, base, f"/#{target}", w, h, touch=touch)
            problem = page.evaluate(ON_SCREEN_JS, target)
            if problem:
                bad.append(f"hash #{target} {problem}")
            page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
            if page.is_visible("#tp-menu-toggle"):
                page.click("#tp-menu-toggle")
                page.wait_for_timeout(700)
                page.click(f'#tp-menu a[href$="#{target}"]')
            else:
                page.click(f'#tp-nav-links a[href$="#{target}"]')
            page.wait_for_timeout(300)
            settle(page)
            problem = page.evaluate(ON_SCREEN_JS, target)
            if problem:
                bad.append(f"click #{target} {problem}")
            page.context.close()
        report(not bad, f"{name}: " + (bad[0] if bad else "6 jumps on screen"))


def check_direct_links(browser: Browser, base: str) -> None:
    """7. A shared /#tp-about or /#tp-cv lands on screen, clear of the nav, and again on reload."""
    print("=== Direct links (1024/1025/1366/1920 px) ===")
    for reduced in (True, False):
        for loc in ("/", "/en/"):
            bad = []
            for w, h in ((1024, 768), (1025, 768), (1366, 768), (1920, 1080)):
                for target in ("tp-about", "tp-cv"):
                    page = page_at(
                        browser, base, f"{loc}#{target}", w, h, reduced=reduced
                    )
                    settle(page)
                    problem = page.evaluate(ON_SCREEN_JS, target)
                    if problem:
                        bad.append(f"{w} px #{target} {problem}")
                    page.reload(wait_until="load")
                    wait_ready(page)
                    settle(page)
                    problem = page.evaluate(ON_SCREEN_JS, target)
                    if problem:
                        bad.append(f"{w} px #{target} after reload {problem}")
                    page.context.close()
            mode = "reduced motion" if reduced else "motion"
            report(
                not bad,
                f"{loc} {mode}: "
                + (
                    f"{bad[0]} (+{len(bad) - 1} more)"
                    if bad
                    else "16 landings on screen"
                ),
            )


def check_cards(browser: Browser, base: str) -> None:
    """8. The project cells compute an opaque ground."""
    print("=== Project cards ground ===")
    js = """() => { const a = [...document.querySelectorAll('.tp-projects-open article')];
      if (!a.length) return 'no open project cells';
      const bad = a.filter((e) => { const m = getComputedStyle(e).backgroundColor.match(/[\\d.]+/g) || [];
        return !(m.length === 3 || (m.length > 3 && parseFloat(m[3]) === 1)); });
      return bad.length ? `${bad.length}/${a.length} cells see-through (${getComputedStyle(bad[0]).backgroundColor})` : null; }"""
    for theme in ("dark", "light"):
        for w, h, touch in [(390, 844, True), (1024, 768, False), (1366, 768, False)]:
            page = page_at(browser, base, "/", w, h, touch=touch, theme=theme)
            page.evaluate("document.getElementById('tp-work').scrollIntoView()")
            page.wait_for_timeout(300)
            problem = page.evaluate(js)
            report(problem is None, f"{theme} {w} px: {problem or 'opaque'}")
            page.context.close()


def check_reduced_motion(browser: Browser, base: str) -> None:
    """9. Reduced motion at load and flipped live, against Pause animations."""
    print("=== Reduced motion ===")
    state = """() => ({ dot: getComputedStyle(document.getElementById('tp-cursor')).display,
      lenis: document.documentElement.classList.contains('lenis'),
      paused: document.documentElement.classList.contains('tp-a11y-pause') })"""
    for path in ("/", "/blog/"):
        page = page_at(browser, base, path, 1366, 768, reduced=True)
        s = page.evaluate(state)
        report(
            s["dot"] == "none" and not s["lenis"],
            f"{path} reduce at load: cursor dot {s['dot']}, smooth scroll {s['lenis']}",
        )
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_timeout(300)
        s = page.evaluate(state)
        report(
            s["dot"] != "none",
            f"{path} live flip to no-preference: cursor dot {s['dot']}",
        )
        page.context.close()
    page = page_at(browser, base, "/", 1366, 768, reduced=False)
    scene = page.evaluate(
        "document.documentElement.classList.contains('lenis') && getComputedStyle(document.getElementById('tp-gl')).display !== 'none'"
    )
    report(scene, "/ the WebGL scene started (smooth scroll on, canvas shown)")
    if scene:
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(300)
        s = page.evaluate(state)
        report(
            not s["lenis"] and s["dot"] == "none",
            f"/ live flip to reduce: smooth scroll {s['lenis']}, cursor dot {s['dot']}",
        )
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_timeout(300)
        report(
            page.evaluate(state)["lenis"], "/ live flip back: smooth scroll restored"
        )
        page.click(".tp-a11y-open")
        page.click('[data-a11y-feature="pause"]')
        page.click("#tp-a11y-close")
        for pref in ("reduce", "no-preference"):
            page.emulate_media(reduced_motion=pref)
            page.wait_for_timeout(300)
        s = page.evaluate(state)
        report(
            s["paused"] and s["dot"] == "none",
            f"/ Pause survives two flips: paused {s['paused']}, cursor dot {s['dot']}",
        )
    page.context.close()


def check_fallback(browser: Browser, base: str) -> None:
    """10. Without WebGL2 the home reads as a page: list shown, ready, link landed."""
    print("=== Fallback without WebGL2 ===")
    state = """() => { const g = document.getElementById('tp-projects');
      return { lenis: document.documentElement.classList.contains('lenis'),
        canvas: getComputedStyle(document.getElementById('tp-gl')).display,
        list: !!(g && g.classList.contains('tp-projects-open') && g.closest('#tp-work')),
        cells: g ? g.querySelectorAll('article').length : 0 }; }"""
    for loc in ("/", "/en/"):
        page = page_at(
            browser, base, f"{loc}#tp-cv", 1366, 768, reduced=False, webgl=False
        )
        s = page.evaluate(state)
        landed = page.evaluate(ON_SCREEN_JS, "tp-cv")
        report(
            not s["lenis"]
            and s["canvas"] == "none"
            and s["list"]
            and s["cells"] > 0
            and landed is None,
            f"{loc}: smooth scroll {s['lenis']}, canvas {s['canvas']}, list in #tp-work {s['list']} "
            f"({s['cells']} cells), #tp-cv {landed or 'on screen'}",
        )
        page.context.close()


def main() -> None:
    """Serve dist/, run every check in one browser, exit non-zero on any failure."""
    if not DIST_DIR.is_dir():
        print(f"Error: {DIST_DIR} not found. Run build first.")
        sys.exit(1)
    httpd, base = serve(DIST_DIR)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
            for check in (
                check_nav_row,
                check_nav_band,
                check_nav_ground,
                check_button,
                check_keyboard,
                check_anchors,
                check_direct_links,
                check_cards,
                check_reduced_motion,
                check_fallback,
            ):
                check(browser, base)
            browser.close()
    finally:
        httpd.shutdown()
    print()
    if FAILS:
        print(f"{RED}{len(FAILS)} layout check(s) failed{NC}")
        sys.exit(1)
    print(f"{GREEN}All layout checks passed{NC}")


if __name__ == "__main__":
    main()
