import { initCursor } from './ui/cursor';
import { initSplitText } from './ui/split-text';

initCursor({ autoLoop: true });
initSplitText();

// Same readiness stamp as the home (see `home.ts`): no section changes height
// after load here, so the web fonts are the last thing to settle.
void document.fonts.ready.then(() => {
  document.documentElement.dataset.tpReady = 'true';
});
