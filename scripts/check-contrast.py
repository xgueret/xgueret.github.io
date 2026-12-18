#!/usr/bin/env python3
"""Guard the static contrast of dimmed text and the project cards' ground in dist/.

Three checks, standard library only, on the built site:

1. Dimmed text. Every text run in a page sits under some inline `opacity`
   values; their product, applied to `--ink` over `--ground`, must reach 4.5:1
   in both themes (3:1 from 24px). The two triplets and `--tp-dim` are read
   from the built CSS; `var(--tp-dim, x)` resolves per theme. Only ink text is
   checked: runs under an inline `color`, `aria-hidden` (decorative) or
   `mix-blend-mode` are skipped. Opacity set by class rules is not seen.
2. Project cards. `.tp-projects-open article` must carry an opaque ground
   outside any media query: the backdrop runs behind the cells at every width.
3. `--tp-dim` stays light-only: the dark theme keeps each fallback opacity.

The ground is the static page ground: text over the live canvas can measure
lower, which this check does not model.
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

DIST_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")

RED = "\033[0;31m"
GREEN = "\033[0;32m"
NC = "\033[0m"

VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "source",
    "track",
    "wbr",
}
# Markup the page never shows as built: the plate HUD is hidden by the scene
# whenever `capabilities.plates` is false, which it is everywhere. Drop the
# entry if the plates come back — its "/03" counter is drawn at .35.
HIDDEN_IDS = {"tp-work-hud"}
OPACITY = re.compile(r"(?:^|;)\s*opacity\s*:\s*([^;]+)")
FONT_SIZE = re.compile(r"(?:^|;)\s*font-size\s*:\s*([\d.]+)(px|rem)\s*(?:;|$)")


def top_level_rules(css: str) -> list[tuple[str, str]]:
    """Return (selector, body) of the rules that apply at every width.

    `@layer` blocks are looked into (they order rules, they do not condition
    them); any other at-rule (`@media`, `@supports`…) is skipped whole.
    """
    rules: list[tuple[str, str]] = []
    depth = 0
    start = 0
    selector = ""
    body_start = 0
    for i, ch in enumerate(css):
        if ch == "{":
            if depth == 0:
                selector = css[start:i].strip()
                body_start = i + 1
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                if selector.startswith("@layer"):
                    rules.extend(top_level_rules(css[body_start:i]))
                elif not selector.startswith("@"):
                    rules.append((selector, css[body_start:i]))
                start = i + 1
        elif ch == ";" and depth == 0:
            start = i + 1
    return rules


def read_theme(css: str) -> dict[str, dict[str, str]]:
    """Collect the custom properties of `:root` (dark) and the light theme."""
    themes: dict[str, dict[str, str]] = {"dark": {}, "light": {}}
    for selector, body in top_level_rules(css):
        name = (
            "light"
            if selector == ":root[data-theme=light]"
            else "dark"
            if selector == ":root"
            else None
        )
        if not name:
            continue
        for prop, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body):
            themes[name][prop] = value.strip()
    themes["light"] = {**themes["dark"], **themes["light"]}
    return themes


OPAQUE = re.compile(
    r"rgb\(\s*var\(--ground\)\s*\)|#[0-9a-f]{3}|#[0-9a-f]{6}|rgb\(\s*\d+[\s,]+\d+[\s,]+\d+\s*\)",
    re.IGNORECASE,
)


def has_opaque_ground(css: str, selector: str = ".tp-projects-open article") -> bool:
    """Whether the rules outside any media query leave `selector` an opaque ground.

    Every matching rule is read in source order and the effective
    `background`/`background-color` wins as in the cascade: the last one, unless
    an earlier one is `!important` and the later one is not. It must be the
    ground variable or an opaque colour: `transparent`, `none`, an image or an
    alpha value do not count.
    """
    effective, important = None, False
    for sel, body in top_level_rules(css):
        if selector not in [s.strip() for s in sel.split(",")]:
            continue
        for decl in re.findall(r"(?:^|;)\s*background(?:-color)?\s*:\s*([^;]+)", body):
            is_important = "!important" in decl
            if is_important or not important:
                effective, important = (
                    decl.replace("!important", "").strip(),
                    is_important,
                )
    return effective is not None and OPAQUE.fullmatch(effective) is not None


def luminance(rgb: tuple[float, float, float]) -> float:
    """Relative luminance (WCAG 2) of an sRGB triplet in 0-255."""

    def lin(c: float) -> float:
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(ink: tuple[float, ...], ground: tuple[float, ...], alpha: float) -> float:
    """Contrast of `ink` at `alpha` composited over `ground`."""
    shown = tuple(i * alpha + g * (1 - alpha) for i, g in zip(ink, ground))
    a, b = luminance(shown), luminance(ground)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def resolve_opacity(value: str, theme: dict[str, str]) -> float:
    """Evaluate an inline opacity, `var(--x, fallback)` included."""
    value = value.replace("!important", "").strip()
    m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^)]+))?\)", value)
    if m:
        value = theme.get(m.group(1), m.group(2) or "1")
    return float(value.strip().rstrip("%")) / (
        100 if value.strip().endswith("%") else 1
    )


class TextWalker(HTMLParser):
    """Yield (text, inline opacity chain, font size px) for ink text runs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict] = []
        self.runs: list[tuple[str, list[str], float]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        style = a.get("style") or ""
        frame = {"tag": tag, "opacity": None, "skip": False, "size": None}
        m = OPACITY.search(style)
        if m:
            frame["opacity"] = m.group(1)
        if (
            a.get("aria-hidden") == "true"
            or a.get("id") in HIDDEN_IDS
            or tag in ("script", "style", "noscript", "svg")
            or re.search(r"(?:^|;)\s*(color|mix-blend-mode)\s*:", style)
            or "tp-arrow" in (a.get("class") or "")
        ):
            frame["skip"] = True
        fs = FONT_SIZE.search(style)
        if fs:
            frame["size"] = float(fs.group(1)) * (16 if fs.group(2) == "rem" else 1)
        if tag not in VOID:
            self.stack.append(frame)

    def handle_endtag(self, tag: str) -> None:
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if not text or any(f["skip"] for f in self.stack):
            return
        chain = [f["opacity"] for f in self.stack if f["opacity"] is not None]
        if not chain:
            return
        size = next((f["size"] for f in reversed(self.stack) if f["size"]), 16.0)
        self.runs.append((text, chain, size))


def main() -> None:
    """Run both checks over dist/ and exit non-zero on any failure."""
    if not DIST_DIR.exists():
        print(f"Error: {DIST_DIR} not found. Run build first.")
        sys.exit(1)
    css = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted(DIST_DIR.glob("_astro/*.css"))
    )
    themes = read_theme(css)
    if "--ink" not in themes["dark"] or "--ink" not in themes["light"]:
        print(f"  {RED}✗{NC} theme triplets not found in the built CSS")
        sys.exit(1)

    def triplet(theme: str, prop: str) -> tuple[float, ...]:
        """Read an `R G B` custom property of a theme."""
        return tuple(float(x) for x in themes[theme][prop].split())

    errors = 0

    print("=== Dimmed text contrast (both themes) ===")
    seen: dict[tuple, str] = {}
    pages = sorted(DIST_DIR.rglob("*.html"))
    for page in pages:
        walker = TextWalker()
        walker.feed(page.read_text(encoding="utf-8"))
        for text, chain, size in walker.runs:
            need = 3.0 if size >= 24 else 4.5
            for theme in ("dark", "light"):
                alpha = 1.0
                for value in chain:
                    alpha *= resolve_opacity(value, themes[theme])
                r = ratio(triplet(theme, "--ink"), triplet(theme, "--ground"), alpha)
                key = (text[:40], tuple(chain), theme)
                if r < need and key not in seen:
                    seen[key] = str(page.relative_to(DIST_DIR))
                    print(
                        f'  {RED}✗{NC} {theme}: {r:.2f}:1 < {need} — "{text[:40]}" (opacity {" × ".join(chain)}) in {seen[key]}'
                    )
                    errors += 1
    if not seen:
        print(
            f"  {GREEN}✓{NC} every inline-dimmed text run reaches its threshold in {len(pages)} pages"
        )

    print("=== Project cards ground ===")
    if has_opaque_ground(css):
        print(
            f"  {GREEN}✓{NC} .tp-projects-open article has an opaque ground at every width"
        )
    else:
        print(
            f"  {RED}✗{NC} .tp-projects-open article has no opaque ground outside a media query"
        )
        errors += 1

    print("=== --tp-dim scope ===")
    if "--tp-dim" in themes["dark"]:
        print(
            f"  {RED}✗{NC} --tp-dim is declared on :root: it is meant for the light theme only"
        )
        errors += 1
    else:
        print(f"  {GREEN}✓{NC} --tp-dim is declared for the light theme only")

    if errors:
        print(f"\n{RED}{errors} contrast check(s) failed{NC}")
        sys.exit(1)
    print(f"\n{GREEN}All contrast checks passed{NC}")


if __name__ == "__main__":
    main()
