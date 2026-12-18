/* A direct link to a home section (a shared `/#tp-cv`, the `/cv/` redirect) is
   jumped to by the browser at load, on the page as served. The work section
   then changes height above the target — `revealProjectList()` swaps the 100vh
   HUD for the project list once the scene chunk or the fallback has run — and
   the browser's scroll anchoring makes up for it only some of the time. So the
   target is landed again when the layout is final, and held there: a section
   above it that still changes size (late layout, a lazy image) lands it again,
   until the visitor acts.

   On reload and back/forward the browser restores the position it saved, and
   Chrome maps it through the layout as served, so a view that sat on the target
   comes back off it. Landing again is only right if the reader had not moved
   away, and the browser must then not restore on top of it. So `pagehide` sets
   the history entry's `scrollRestoration`: `manual` when the view still sits on
   the target, `auto` otherwise. Chrome keeps it on the entry, but Firefox
   applies a value set during `pagehide` one reload late (the next document
   reads the one before). So the answer is also kept in sessionStorage under
   the page's path and fragment, and that mark decides; the entry's mode is
   only read when storage is refused. A reload or a trip back then knows which:
   on the target is landed again, elsewhere is the browser's own restoration,
   untouched.

   The hold ends for good on the first wheel, touch, key or pointer press, and on
   any scroll the page did not make itself (a scrollbar drag): the visitor is on
   the move and nothing is landed after that. While it lasts the browser's
   scroll anchoring is off — it adjusted for the reveal after the landing and
   undid it — and it comes back when the hold ends. */

const INTENT = ['wheel', 'touchstart', 'keydown', 'pointerdown'] as const;

/** The URL's fragment as an element id, or null when there is none or it does not decode. */
function hashTarget(): string | null {
  try {
    return decodeURIComponent(location.hash.slice(1)) || null;
  } catch {
    return null;
  }
}

const nextFrame = (): Promise<void> => new Promise((resolve) => requestAnimationFrame(() => resolve()));

/**
 * Resolves once the web fonts are in and laid out. `document.fonts.ready` alone
 * resolves at once when nothing is loading yet, which is the case when a module
 * runs: wait for `load` first, which the font loads already started delay. Then
 * two frames: Chrome refreshes font-relative lengths on the frame after a face
 * loads, and the about copy is `62ch` wide — measured before that frame, the
 * column was 552px instead of 620 and #tp-cv landed 55px off.
 */
export function fontsSettled(): Promise<unknown> {
  const loaded =
    document.readyState === 'complete'
      ? Promise.resolve()
      : new Promise<void>((resolve) => window.addEventListener('load', () => resolve(), { once: true }));
  return loaded
    .then(() => document.fonts?.ready)
    .then(nextFrame)
    .then(nextFrame);
}

/**
 * Whether `el` sits where a jump to it stops: its top on its scroll margin, or
 * below it with the page scrolled to the end (the last section, #tp-contact at
 * 1024 px, cannot reach its margin).
 */
function onTarget(el: HTMLElement): boolean {
  const margin = parseFloat(getComputedStyle(el).scrollMarginTop) || 0;
  const top = el.getBoundingClientRect().top;
  const atEnd = window.scrollY >= document.documentElement.scrollHeight - window.innerHeight - 1;
  return Math.abs(top - margin) <= 2 || (top > margin && atEnd);
}

const leftOnTargetKey = (): string => `tp-anchor:${location.pathname}${location.hash}`;

/** On leaving, hand restoration to the page only if the view still sits on the fragment. */
function recordOnLeave(id: string): void {
  window.addEventListener('pagehide', () => {
    const el = document.getElementById(id);
    const on = !!el && hashTarget() === id && onTarget(el);
    history.scrollRestoration = on ? 'manual' : 'auto';
    try {
      sessionStorage.setItem(leftOnTargetKey(), on ? '1' : '0');
    } catch {
      // Storage refused: Chrome still has the entry's scrollRestoration.
    }
  });
}

/** Whether this page was last left sitting on its fragment: the stored mark, else the entry's mode. */
function leftOnTarget(): boolean {
  try {
    const mark = sessionStorage.getItem(leftOnTargetKey());
    if (mark !== null) return mark === '1';
  } catch {
    // Storage refused: fall back to the entry's scrollRestoration.
  }
  return history.scrollRestoration === 'manual';
}

/**
 * Land the URL's #fragment again once `layoutReady` has settled and the web
 * fonts are in, then hold it there until the visitor acts. Resolves after that
 * first landing, or as soon as it is called off; the hold outlives it. Without
 * a landing to make it still waits for both, so the readiness stamped after it
 * means the same on every page.
 */
export async function landHashOnce(layoutReady: Promise<unknown>): Promise<void> {
  const nav = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined;
  const id = hashTarget();
  if (id) recordOnLeave(id);
  const fresh = !nav || nav.type === 'navigate';
  if (!id || !(fresh || leftOnTarget())) {
    await Promise.all([layoutReady, fontsSettled()]);
    return;
  }
  const root = document.documentElement;
  root.style.overflowAnchor = 'none';
  let held = true;
  let observer: ResizeObserver | null = null;
  // The scrollY this module last set; null until the first landing.
  let ours: number | null = null;
  const release = (): void => {
    if (!held) return;
    held = false;
    INTENT.forEach((type) => window.removeEventListener(type, release, { capture: true }));
    window.removeEventListener('scroll', onScroll);
    observer?.disconnect();
    root.style.overflowAnchor = '';
  };
  const onScroll = (): void => {
    if (ours !== null && Math.abs(window.scrollY - ours) > 1) release();
  };
  INTENT.forEach((type) => window.addEventListener(type, release, { capture: true, passive: true }));
  window.addEventListener('scroll', onScroll, { passive: true });

  await Promise.all([layoutReady, fontsSettled()]);
  const el = document.getElementById(id);
  if (!held || !el || hashTarget() !== id) {
    release();
    return;
  }
  // Instant whatever the motion setting: this corrects a position, it is not a trip.
  const land = (): void => {
    if (!held) return;
    if (!onTarget(el)) el.scrollIntoView({ block: 'start', behavior: 'instant' });
    ours = window.scrollY;
  };
  land();
  observer = new ResizeObserver(land);
  for (let sib = el.previousElementSibling; sib; sib = sib.previousElementSibling) observer.observe(sib);
}
