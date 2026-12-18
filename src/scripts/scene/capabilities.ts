export interface Capabilities {
  mobile: boolean;
  reduced: boolean;
  webgl: boolean;
  /** Draw the projects as 3D plates. Off everywhere: every width reads them as a list. */
  plates: boolean;
}

function hasWebGL(): boolean {
  try {
    // three r186 only ever creates a webgl2 context: probing webgl1 would send
    // WebGL1-only browsers down the scene path and fail after the chunk loads.
    if (!window.WebGL2RenderingContext) return false;
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) return false;
    // Hand the context straight back. A browser caps how many can be alive at
    // once, and on a machine near that cap the probe would be the one holding
    // the slot the real canvas needs a moment later.
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return true;
  } catch {
    return false;
  }
}

/**
 * Touch-first devices get the light path. A narrow desktop window must not
 * latch it, so width alone never decides.
 */
export function detectCapabilities(): Capabilities {
  const mq = (q: string): boolean => window.matchMedia(q).matches;
  return {
    mobile: mq('(pointer: coarse)') || (mq('(max-width: 820px)') && mq('(hover: none)')),
    reduced: mq('(prefers-reduced-motion: reduce)'),
    webgl: hasWebGL(),
    plates: false,
  };
}

/**
 * Calls `cb` whenever the system reduced-motion setting changes while the page
 * is open. Returns the unsubscribe; the scene and the listings live as long as
 * the document and have no teardown, so nothing calls it today.
 */
export function onReducedMotionChange(cb: (reduced: boolean) => void): () => void {
  const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  const listener = (e: MediaQueryListEvent): void => cb(e.matches);
  mq.addEventListener('change', listener);
  return () => mq.removeEventListener('change', listener);
}
