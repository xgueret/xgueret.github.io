import { detectCapabilities } from './scene/capabilities';
import { fallbackDOM } from './scene/fallback';
import { landHashOnce } from './ui/anchor';
import { initSplitText } from './ui/split-text';

const caps = detectCapabilities();

// The copy reveal owes nothing to WebGL: it starts with the page, before the
// three.js chunk is even requested.
initSplitText();

/**
 * Put the canvas away and read the projects as a list. Always says why in the
 * console: a scene that fails to start looks exactly like a scene that was
 * never meant to run, and a silent degrade leaves nothing to debug.
 */
function degrade(reason: string, error?: unknown): void {
  console.warn(`[home] static page — ${reason}`, error ?? '');
  fallbackDOM();
}

// Settles once the work section has its final height, scene or fallback.
let layout: Promise<void>;
if (caps.webgl) {
  // three.js is only fetched on machines that can draw with it.
  layout = import('./scene')
    .then(({ startScene }) => startScene(caps))
    .catch((e) => degrade('the WebGL scene failed to start', e));
} else {
  degrade('this browser reports no WebGL2 context');
  layout = Promise.resolve();
}

// `data-tp-ready` says the layout is final and a direct link has landed:
// `scripts/check-layout.py` waits for it rather than for a fixed delay.
void landHashOnce(layout).finally(() => {
  document.documentElement.dataset.tpReady = 'true';
});
