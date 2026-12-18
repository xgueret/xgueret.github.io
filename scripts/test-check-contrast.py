#!/usr/bin/env python3
"""Self-test of scripts/check-contrast.py on synthetic CSS, standard library only.

The card guard must accept an opaque ground and refuse everything that lets
the backdrop through (transparent, none, an image, an alpha value, a later
rule or declaration that takes the ground away, a media query alone). The
theme reader must keep `--tp-dim` light-only and resolve each fallback.

Usage: python3 scripts/test-check-contrast.py
"""

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "check_contrast", Path(__file__).with_name("check-contrast.py")
)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

SEL = ".tp-projects-open article"
cases = [
    ("ground var", f"{SEL}{{background:rgb(var(--ground));gap:20px}}", True),
    (
        "ground var !important",
        f"{SEL}{{background:rgb(var(--ground))!important}}",
        True,
    ),
    ("background-color hex", f"{SEL}{{background-color:#000}}", True),
    ("rgb opaque", f"{SEL}{{background:rgb(0, 0, 0)}}", True),
    ("in @layer", f"@layer base{{{SEL}{{background:rgb(var(--ground))}}}}", True),
    ("transparent", f"{SEL}{{background:transparent}}", False),
    ("none", f"{SEL}{{background:none}}", False),
    ("background-image none", f"{SEL}{{background-image:none}}", False),
    ("image url", f"{SEL}{{background:url(a.png)}}", False),
    ("ground with alpha", f"{SEL}{{background:rgb(var(--ground) / .5)}}", False),
    ("rgba", f"{SEL}{{background:rgba(0,0,0,.5)}}", False),
    (
        "overridden later",
        f"{SEL}{{background:rgb(var(--ground));background:transparent}}",
        False,
    ),
    (
        "only in media query",
        f"@media (min-width:1025px){{{SEL}{{background:rgb(var(--ground))}}}}",
        False,
    ),
    ("other selector", ".x article{background:#000}", False),
    (
        "F4: later rule removes",
        f"{SEL}{{background:#000}}{SEL}{{background:transparent}}",
        False,
    ),
    (
        "F4: later rule restores",
        f"{SEL}{{background:transparent}}{SEL}{{background:#000}}",
        True,
    ),
    ("F4: later rule no bg", f"{SEL}{{background:#000}}{SEL}{{gap:2px}}", True),
    (
        "F4: earlier !important",
        f"{SEL}{{background:#000!important}}{SEL}{{background:transparent}}",
        True,
    ),
    (
        "F4: later !important",
        f"{SEL}{{background:#000}}{SEL}{{background:none!important}}",
        False,
    ),
]
fails = 0
for name, css, want in cases:
    got = cc.has_opaque_ground(css)
    ok = got == want
    fails += not ok
    print(
        f"{'ok  ' if ok else 'FAIL'} card guard  {name:24} expect {want!s:5} got {got}"
    )

base = ":root{--ink:255 255 255;--ground:0 0 0}:root[data-theme=light]{--ink:17 17 17;--ground:244 242 237;--tp-dim:.7}"
th = cc.read_theme(base)
checks = [
    ("light-only: dark lacks --tp-dim", "--tp-dim" not in th["dark"], True),
    (
        "light resolves var to .7",
        cc.resolve_opacity("var(--tp-dim, .58)", th["light"]) == 0.7,
        True,
    ),
    (
        "dark resolves fallback .58",
        cc.resolve_opacity("var(--tp-dim, .58)", th["dark"]) == 0.58,
        True,
    ),
]
th2 = cc.read_theme(":root{--ink:255 255 255;--ground:0 0 0;--tp-dim:.1}")
checks += [
    ("F3: dark root --tp-dim is seen", "--tp-dim" in th2["dark"], True),
    (
        "F3: dark resolves declared .1",
        cc.resolve_opacity("var(--tp-dim, .58)", th2["dark"]) == 0.1,
        True,
    ),
]
for name, got, want in checks:
    ok = got == want
    fails += not ok
    print(f"{'ok  ' if ok else 'FAIL'} theme       {name}")
print(f"{fails} failure(s)")
sys.exit(1 if fails else 0)
