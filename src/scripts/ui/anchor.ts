/* A direct link to a home section (a shared `/#tp-cv`, the `/cv/` redirect) is
   jumped to by the browser at load, on the page as served. The work section
   then changes height above the target — `revealProjectList()` swaps the 100vh
   HUD for the project list once the scene chunk or the fallback has run — and
   the browser's scroll anchoring makes up for it only some of the time. So the
   target is landed again, once, when the layout is final.

   On reload and back/forward the browser restores the position it saved, and
   Chrome maps it through the layout as served, so a view that sat on the target
   comes back off it. Landing again then is only right if the reader had not
   moved away: `pagehide` records whether the view still sat on the target, and
   only that page, at that URL, is landed again. Otherwise the browser's own
   restoration stands. A wheel, touch, key or pointer press before the layout is
   final cancels it all: the visitor is already on the move. */

const INTENT = ['wheel', 'touchstart', 'keydown', 'pointerdown'] as const;
const LANDED = 'tp-anchor-landed';

/** The URL's fragment as an element id, or null when there is none or it does not decode. */
function hashTarget(): string | null {
  try {
    return decodeURIComponent(location.hash.slice(1)) || null;
  } catch {
    return null;
  }
}

/** Whether `el` sits where a jump to it stops: its top on its scroll margin. */
function onTarget(el: HTMLElement): boolean {
  const margin = parseFloat(getComputedStyle(el).scrollMarginTop) || 0;
  return Math.abs(el.getBoundingClientRect().top - margin) <= 2;
}

/** The URL `pagehide` last left on its fragment in this tab, if storage allows. */
function readLanded(): string | null {
  try {
    return sessionStorage.getItem(LANDED);
  } catch {
    return null;
  }
}

/** Remember, for this tab, whether the page is left with the view on its fragment. */
function recordOnLeave(id: string): void {
  window.addEventListener('pagehide', () => {
    const el = document.getElementById(id);
    try {
      if (el && hashTarget() === id && onTarget(el)) sessionStorage.setItem(LANDED, location.href);
      else sessionStorage.removeItem(LANDED);
    } catch {
      /* storage refused: the browser's restoration stands */
    }
  });
}

/**
 * Land the URL's #fragment again once `layoutReady` has settled and the web
 * fonts are in, unless the visitor moved first. Resolves when done either way.
 */
export async function landHashOnce(layoutReady: Promise<unknown>): Promise<void> {
  const nav = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined;
  const id = hashTarget();
  if (id) recordOnLeave(id);
  const fresh = !nav || nav.type === 'navigate';
  if (!id || !(fresh || readLanded() === location.href)) {
    await layoutReady;
    return;
  }
  let moved = false;
  const stop = (): void => {
    moved = true;
  };
  INTENT.forEach((type) => window.addEventListener(type, stop, { capture: true, passive: true }));
  try {
    await Promise.all([layoutReady, document.fonts?.ready]);
  } finally {
    INTENT.forEach((type) => window.removeEventListener(type, stop, { capture: true }));
  }
  const el = document.getElementById(id);
  if (moved || !el || hashTarget() !== id) return;
  // Instant whatever the motion setting: this corrects a position, it is not a trip.
  el.scrollIntoView({ block: 'start', behavior: 'instant' });
}
