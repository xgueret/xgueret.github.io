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
2. Nav band. Up to 1024 px, no visible text or control of the page sits under
   the logo, wordmark or menu button at any scroll step.
3. Accessibility button. It covers no visible text or control of the page and
   no nav mark, phones to wide touch screens.
4. Keyboard. Tab reaches the accessibility button, Enter opens the panel,
   Escape closes it and gives the focus back.
5. Anchors. After a nav or menu click and after a hash URL, the section label
   sits below the nav (reduced motion: native jumps).
6. Project cards. The cells compute an opaque ground in both themes.
7. Reduced motion. The custom cursor dot is not displayed and smooth scroll
   is off; flipping the system setting while the page is open applies at
   once, both ways, and never releases `Pause animations`. The smooth-scroll
   half needs the WebGL scene: on the fallback path it is reported, not run.

Usage: uv run scripts/check-layout.py dist
"""

from __future__ import annotations

import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright

DIST_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")

RED = "\033[0;31m"
GREEN = "\033[0;32m"
YELLOW = "\033[0;33m"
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
) -> Page:
    """A fresh context on `path`, local requests only, theme and text size preset."""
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
    page.wait_for_timeout(900)
    return page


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
    """2. Up to 1024 px no page content scrolls under the nav marks."""
    print("=== Nav band (<= 1024 px) ===")
    for name, w, h, touch, path, font in [
        ("390", 390, 844, True, "/", None),
        ("390 EN", 390, 844, True, "/en/", None),
        ("320", 320, 568, True, "/", None),
        ("768", 768, 1024, True, "/", None),
        ("1024", 1024, 768, False, "/", None),
        ("390 text 150 %", 390, 844, True, "/", "150"),
        ("390 /blog/", 390, 844, True, "/blog/", None),
    ]:
        page = page_at(browser, base, path, w, h, touch=touch, font=font)
        steps, problem = scroll_scan(page, BAND_JS)
        report(problem is None, f"{name}: {problem or f'{steps} scroll steps clear'}")
        page.context.close()


def check_button(browser: Browser, base: str) -> None:
    """3. The accessibility button covers neither content nor nav marks."""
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
    """4. Tab, Enter and Escape on the accessibility button."""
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
    """5. Section labels land below the nav after a jump."""
    print("=== Anchor jumps clear the nav ===")
    label = """(id) => { const l = document.getElementById(id).querySelector('.tp-label').getBoundingClientRect();
      return l.top >= document.getElementById('tp-nav').getBoundingClientRect().bottom - 1; }"""
    for name, w, h, touch in [
        ("390", 390, 844, True),
        ("768", 768, 1024, True),
        ("1024", 1024, 768, False),
    ]:
        bad = []
        for target in ("tp-about", "tp-cv", "tp-contact"):
            page = page_at(browser, base, f"/#{target}", w, h, touch=touch)
            page.wait_for_timeout(600)
            if not page.evaluate(label, target):
                bad.append(f"hash #{target}")
            page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
            if page.is_visible("#tp-menu-toggle"):
                page.click("#tp-menu-toggle")
                page.wait_for_timeout(700)
                page.click(f'#tp-menu a[href$="#{target}"]')
            else:
                page.click(f'#tp-nav-links a[href$="#{target}"]')
            page.wait_for_timeout(700)
            if not page.evaluate(label, target):
                bad.append(f"click #{target}")
            page.context.close()
        report(
            not bad,
            f"{name}: "
            + (", ".join(bad) + " under the nav" if bad else "6 jumps clear"),
        )


def check_cards(browser: Browser, base: str) -> None:
    """6. The project cells compute an opaque ground."""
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
    """7. Reduced motion at load and flipped live, against Pause animations."""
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
    scene = page.evaluate("document.documentElement.classList.contains('lenis')")
    if not scene:
        print(
            f"  {YELLOW}-{NC} / smooth-scroll flips not run: the WebGL scene did not start (fallback path)"
        )
    else:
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
                check_button,
                check_keyboard,
                check_anchors,
                check_cards,
                check_reduced_motion,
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
