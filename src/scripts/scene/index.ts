import Lenis from 'lenis';
import {
  PerspectiveCamera, Raycaster, Scene, Vector2, Vector3, WebGLRenderer,
} from 'three';
import { initCursor, type Cursor } from '../ui/cursor';
import { onA11yChange } from '../ui/a11y';
import { getTheme, onThemeChange } from '../ui/theme';
import { createBackdrop, type Backdrop } from './backdrop';
import { onReducedMotionChange, type Capabilities } from './capabilities';
import { createCards, readProjects, rethemeCards, selectPlates, type Card } from './cards';
import { hideProjectList, revealProjectList } from './fallback';
import { CAMERA_START_Z, cameraTravelZ, MAX_PLATES, SCENE, SCENE_THEME } from './config';
import { fbm } from './noise';
import { createPost, type Post } from './post';

const byId = (id: string): HTMLElement | null => document.getElementById(id);

interface State {
  progress: number;
  progressTarget: number;
  workP: number;
  workTarget: number;
  textCover: number;
  /** 0→3 through the backdrop's four shapes, eased behind the scroll. */
  stage: number;
  focused: Card | null;
  hovered: Card | null;
  lastIdx: number;
  last: number;
}

/**
 * Eased 0→1 focus tween (expo.inOut, 0.8 s) driven by the frame loop. `t` must
 * be the scene's own offset clock (`state.last`), not raw `performance.now()`
 * — `updateCards` compares `u.ft` against that same clock, and the two drift
 * apart by however long the scene has spent paused otherwise, pinning the
 * tween at `f0` (or, on the other transition, skipping it to `f1` instantly).
 */
function setFocus(card: Card, to: number, t: number): void {
  const u = card.userData;
  u.f0 = u.focus;
  u.f1 = to;
  u.ft = t;
}

/**
 * Boot the whole home-page experience: renderer, token backdrop, project
 * plates, post-processing, smooth scroll, overlay and the frame loop. The
 * cursor is initialized here too so the page has exactly one owner of the
 * pointer state.
 */
export function startScene(caps: Capabilities): void {
  const canvas = byId('tp-gl') as HTMLCanvasElement | null;
  if (!canvas) return;

  const cursor: Cursor = initCursor();
  const state: State = {
    progress: 0, progressTarget: 0, workP: 0, workTarget: 0, textCover: 0, stage: 0,
    focused: null, hovered: null, lastIdx: -1, last: 0,
  };

  // --- renderer, camera ---------------------------------------------------
  const renderer = new WebGLRenderer({
    canvas, antialias: !caps.mobile, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, caps.mobile ? 1.5 : 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.autoClear = false;

  const scene = new Scene();
  const camera = new PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 0, CAMERA_START_Z);
  const raycaster = new Raycaster();
  const pointer = new Vector2();

  // --- layers -------------------------------------------------------------
  let theme = SCENE_THEME[getTheme()];
  renderer.setClearColor(theme.clear, 1);
  // Reduced motion: the field does not answer the pointer (see `tick` too).
  const backdrop: Backdrop = createBackdrop(
    caps.mobile ? SCENE.tokensLight : SCENE.tokens, renderer.getPixelRatio(), !caps.mobile, theme,
  );
  backdrop.setPointer(!caps.reduced);
  const data = caps.plates ? selectPlates(readProjects(), MAX_PLATES) : [];
  const cards: Card[] = caps.plates ? createCards(scene, data, theme, caps.mobile) : [];
  // Without plates the camera has nothing to fly through, so it holds still.
  const travelZ = cards.length ? cameraTravelZ(cards.length) : 0;
  if (!caps.plates) revealProjectList();
  const post: Post | null = SCENE.postFx && !caps.mobile ? createPost(renderer, SCENE.grain, theme.vignette) : null;

  /* Every drawn surface is baked at startup — clear colour, backdrop blending, plate
     canvases, vignette — so the toggle has to walk them all. Skipping the very
     first call keeps it from repainting what was just painted. */
  let themed = true;
  onThemeChange((next) => {
    if (themed) { themed = false; return; }
    theme = SCENE_THEME[next];
    renderer.setClearColor(theme.clear, 1);
    backdrop.setTheme(theme);
    post?.setVignette(theme.vignette);
    rethemeCards(cards, data, theme, caps.mobile);
  });

  const onResize = (): void => {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    post?.resize(w, h, renderer.getPixelRatio());
  };
  window.addEventListener('resize', onResize);

  // --- scroll -------------------------------------------------------------
  const setProgress = (): void => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    state.progressTarget = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
  };
  /* Reduced motion is followed live, not only at load: the system setting can
     change while the page is open. It and `Pause animations` are two separate
     flags; neither ever writes the other, and each place that cares reads both. */
  let reduced = caps.reduced;
  let lenis: Lenis | null = null;
  // Captured before pausing ever touches them, so releasing the toggle
  // restores exactly what Lenis was constructed with.
  let lenisSmoothWheel = true;
  let lenisSyncTouch = false;
  // Lenis only exists without reduced motion; the native listener stands in for it.
  const syncScroll = (): void => {
    if (!reduced && !lenis) {
      window.removeEventListener('scroll', setProgress);
      lenis = new Lenis({ duration: 1.15, smoothWheel: true, lerp: 0.085 });
      lenis.on('scroll', setProgress);
      lenisSmoothWheel = lenis.options.smoothWheel;
      lenisSyncTouch = lenis.options.syncTouch;
      if (paused) {
        lenis.options.smoothWheel = false;
        lenis.options.syncTouch = false;
      }
    } else if (reduced && lenis) {
      lenis.destroy();
      lenis = null;
    }
    if (!lenis) window.addEventListener('scroll', setProgress, { passive: true });
  };

  /* The reader can freeze the scene from the accessibility panel. It is frozen,
     not torn down: the RAF loop and Lenis both keep running so releasing the
     toggle resumes without a reload.

     `lenis.stop()` is NOT used for this — it is a hard scroll lock (wheel and
     touch listeners stay bound and call `preventDefault` unconditionally,
     the same mechanism `openCard` uses to trap scroll behind the modal),
     which would leave the reader unable to scroll the page at all. Instead,
     pausing drops Lenis out of smooth mode: with `smoothWheel`/`syncTouch`
     false, Lenis' own `onVirtualScroll` takes its native-scroll branch and
     gets out of the way, so wheel/touch scroll the page exactly as an
     unstyled page would. `lenis.raf` and its 'scroll' → `setProgress` feed
     keep running throughout (see `tick`), paused or not.

     `pausedOffset` accumulates how long the scene has spent paused, and is
     subtracted from `now` when deriving `tick`'s clock: the noise-driven
     camera drift and token stream resume from where they stopped instead of
     jumping ahead by the paused duration the instant the toggle is released. */
  let paused = false;
  let pausedAt = 0;
  let pausedOffset = 0;
  syncScroll();
  setProgress();
  onReducedMotionChange((next) => {
    reduced = next;
    syncScroll();
    backdrop.setPointer(!reduced);
  });
  onA11yChange((s) => {
    if (paused === s.pause) return;
    paused = s.pause;
    if (lenis) {
      lenis.options.smoothWheel = paused ? false : lenisSmoothWheel;
      lenis.options.syncTouch = paused ? false : lenisSyncTouch;
    }
    cursor.setPaused(paused);
    if (paused) pausedAt = performance.now();
    else pausedOffset += performance.now() - pausedAt;
  });

  /* `Masquer les images` takes the canvas away in CSS, which on its own would
     leave the work section empty: the projects on this page are plates, not
     <img>. Reuse the no-WebGL path rather than restyling the grid from
     `a11y.css` — it is what trims the list to `MAX_PLATES`, paints the cells
     and puts the grid back inside `#tp-work`, and `.tp-projects-open` carries
     the layout rules the CSS-only version was missing. Without `caps.plates`
     the list is already revealed for good, so there is nothing to toggle. */
  if (caps.plates) {
    let listed = false;
    onA11yChange((s) => {
      if (listed === s.hideImages) return;
      listed = s.hideImages;
      if (listed) revealProjectList();
      else hideProjectList();
    });
  }

  document.querySelectorAll<HTMLAnchorElement>('nav a[href^="#"], #tp-menu a[href^="#"]').forEach((a) => {
    a.addEventListener('click', (e) => {
      const el = document.querySelector<HTMLElement>(a.getAttribute('href') ?? '');
      if (!el) return;
      e.preventDefault();
      // Lenis is only absent under reduced motion (see `syncScroll`): jump, do
      // not glide. Both paths honour the section's scroll-margin (the nav's
      // ground on phones).
      if (lenis) lenis.scrollTo(el, { offset: 0 });
      else el.scrollIntoView({ block: 'start', behavior: 'auto' });
    });
  });

  // --- overlay ------------------------------------------------------------
  const detail = byId('tp-detail');
  const main = byId('tp-main');
  const nav = byId('tp-nav');
  const projects = byId('tp-projects');
  const cue = byId('tp-scrollcue');
  const closeBtn = byId('tp-detail-close');
  const a11yPanel = byId('tp-a11y-panel');
  const a11yWidget = document.querySelector<HTMLElement>('.tp-a11y');
  let lastFocus: HTMLElement | null = null;

  const openCard = (card: Card): void => {
    const d = card.userData.data;
    if (d.kind === 'all') {
      window.location.assign(d.url);
      return;
    }
    state.focused = card;
    lastFocus = document.activeElement as HTMLElement | null;
    const title = byId('tp-detail-title');
    const desc = byId('tp-detail-desc');
    const meta = byId('tp-detail-meta');
    const link = byId('tp-detail-link') as HTMLAnchorElement | null;
    if (title) title.textContent = d.title;
    if (desc) desc.textContent = d.desc;
    if (meta) meta.textContent = `${String(card.userData.i + 1).padStart(2, '0')} — ${d.tag} / ${d.year}`;
    if (link) {
      if (d.url) { link.href = d.url; link.style.display = 'inline-block'; } else { link.style.display = 'none'; }
    }
    if (detail) {
      detail.style.pointerEvents = 'auto';
      detail.style.opacity = '1';
      detail.style.transform = 'translateY(0)';
      detail.setAttribute('aria-hidden', 'false');
      detail.removeAttribute('inert');
    }
    lenis?.stop();
    setFocus(card, 1, state.last);
    // The dialog is aria-modal: take the page behind it out of the tab order.
    if (main) { main.style.opacity = '0'; main.setAttribute('inert', ''); }
    if (nav) { nav.style.opacity = '0'; nav.setAttribute('inert', ''); }
    projects?.setAttribute('inert', '');
    // The toolbar is a sibling of all three, so it needs naming separately —
    // otherwise the reader can open it over the dialog and tab straight out.
    a11yWidget?.setAttribute('inert', '');
    if (cue) cue.style.opacity = '0';
    closeBtn?.focus();
  };

  const closeCard = (): void => {
    if (!state.focused) return;
    const card = state.focused;
    state.focused = null;
    if (detail) {
      detail.style.pointerEvents = 'none';
      detail.style.opacity = '0';
      detail.style.transform = 'translateY(24px)';
      detail.setAttribute('aria-hidden', 'true');
      detail.setAttribute('inert', '');
    }
    lenis?.start();
    setFocus(card, 0, state.last);
    if (main) { main.style.opacity = '1'; main.removeAttribute('inert'); }
    if (nav) { nav.style.opacity = '1'; nav.removeAttribute('inert'); }
    projects?.removeAttribute('inert');
    a11yWidget?.removeAttribute('inert');
    lastFocus?.focus();
  };

  byId('tp-idx-open')?.addEventListener('click', () => {
    const card = cards[state.lastIdx];
    if (card) openCard(card);
  });

  closeBtn?.addEventListener('click', closeCard);
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCard(); });
  /* The accessibility panel and its full-viewport overlay are bare divs, as are
     the panel's own head, body and section titles — all of which this handler
     would otherwise read as page background and answer by opening whatever
     plate happens to be hovered underneath. Two `aria-modal` dialogs would be
     live at once and `closeBtn.focus()` would pull focus out of the panel.

     Both checks earn their place. `closest` catches the click that DISMISSES
     the panel: the overlay's own listener has already hidden it by the time
     the event bubbles to `window`, so the hidden check alone would be false
     exactly when it matters. The hidden check covers a click that reaches the
     window from outside the widget while the panel is open. */
  const a11yBusy = (target: Element | null): boolean =>
    !!target?.closest?.('.tp-a11y') || !(a11yPanel?.hidden ?? true);

  window.addEventListener('click', (e) => {
    if (state.focused) return;
    const target = e.target as Element | null;
    if (target?.closest && target.closest('a,button,form,input,textarea,label')) return;
    if (a11yBusy(target)) return;
    if (state.hovered?.visible) openCard(state.hovered);
  });

  // --- per-frame updates --------------------------------------------------
  const veil = byId('tp-veil');
  const scrim = byId('tp-scrim');
  const scrimR = byId('tp-scrim-r');
  const tokens = byId('tp-tokens');
  const numberLocale = document.documentElement.lang || 'fr';
  let tokensAt = -1;
  // Where the reduced-motion hold stands: see the backdrop call in `tick`.
  const held = { reduced: caps.reduced, clock: 0, spent: 0, sx: 0, sy: 0 };
  // Each one opens the next backdrop shape as its top comes into view.
  const stageStarts = ['tp-work', 'tp-about', 'tp-cv'];
  const work = byId('tp-work');
  const idxNum = byId('tp-idx-num');
  const idxTitle = byId('tp-idx-title');
  const idxTag = byId('tp-idx-tag');
  const total = String(cards.length).padStart(2, '0');
  const dir = new Vector3();
  const front = new Vector3();
  // The drift runs on its own clock, which stands still while the plates are
  // on screen: the camera holds where it was instead of snapping back to zero,
  // and picks the drift up again from there once the projects range is left.
  let driftT = 0;
  let driftLast = 0;

  const updateCamera = (now: number): void => {
    const drift = SCENE.drift;
    const p = cursor.pointer;
    const w = state.workP;
    const inWork = Math.min(1, w / 0.015) * (1 - Math.min(1, Math.max(0, (w - 0.99) / 0.01)));
    driftT += (now - driftLast) * (1 - inWork);
    driftLast = now;
    const t = driftT;
    const baseZ = CAMERA_START_Z - w * travelZ;
    camera.position.x = p.sx * 1.15 + fbm(t * 0.07) * 0.55 * drift;
    camera.position.y = p.sy * 0.75 + fbm(t * 0.06 + 31.7) * 0.42 * drift;
    camera.position.z = baseZ + fbm(t * 0.05 + 77.3) * 0.30 * drift;
    camera.rotation.x = -p.sy * 0.055 + fbm(t * 0.045 + 12.1) * 0.018 * drift;
    camera.rotation.y = -p.sx * 0.075 + fbm(t * 0.04 + 5.4) * 0.022 * drift;
    camera.rotation.z = fbm(t * 0.03 + 90.2) * 0.012 * drift;
  };

  const updateCards = (t: number): void => {
    if (!cards.length) return;
    const p = cursor.pointer;
    pointer.set(p.nx, p.ny);
    raycaster.setFromCamera(pointer, camera);
    // Raycaster ignores Mesh.visible, so hidden plates would still be hit from
    // the hero: only ever test the ones actually drawn.
    const hits = state.focused ? [] : raycaster.intersectObjects(cards.filter((c) => c.visible), false);
    state.hovered = hits.length ? (hits[0].object as Card) : null;
    cursor.setBoost(!!state.hovered);

    const focal = camera.position.z - 6.5;
    // cards only exist inside the work range: fade in as it starts, out as it ends
    const w = state.workP;
    const appear = Math.min(1, Math.max(0, (w - 0.015) / 0.05)) * (1 - Math.min(1, Math.max(0, (w - 0.94) / 0.05)));
    let nearest = 0;
    let nearestD = 1e9;

    cards.forEach((m, i) => {
      const u = m.userData;
      const hov = state.hovered === m && !state.focused ? 1 : 0;
      u.hover += (hov - u.hover) * 0.10;
      const uni = m.material.uniforms;
      uni.uHover.value = u.hover;

      // depth of field: sharpness peaks at the focal plane
      const dz = Math.abs(u.base.z - focal);
      const blur = Math.min(1, Math.max(0, (dz - 3.0) / 13)) * SCENE.cardBlur;
      uni.uBlur.value = blur * (1 - u.focus);
      m.visible = appear > 0.002 || u.focus > 0.002;

      if (u.ft !== undefined) {
        const k = Math.min(1, (t - u.ft) / 0.8);
        const e = k >= 1 ? 1 : (k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2);
        u.focus = u.f0 + (u.f1 - u.f0) * e;
      }
      const f = u.focus;
      if (f > 0.0001) {
        dir.set(0, 0, -1).applyQuaternion(camera.quaternion);
        front.copy(camera.position).addScaledVector(dir, 4.6);
        m.position.lerpVectors(u.base, front, f);
        m.quaternion.slerp(camera.quaternion, f);
        m.scale.setScalar(1 + (2.0 - 1) * f);
      } else {
        m.position.copy(u.base);
        m.rotation.set(0, u.rotY, 0);
        m.scale.setScalar(1);
      }
      const other = state.focused && state.focused !== m ? Math.max(0, 1 - state.focused.userData.focus) : 1;
      uni.uOpacity.value = other * Math.max(appear, u.focus);

      if (dz < nearestD) { nearestD = dz; nearest = i; }
    });

    if (state.lastIdx !== nearest) {
      state.lastIdx = nearest;
      const d = data[nearest];
      if (idxNum) idxNum.innerHTML = `${String(nearest + 1).padStart(2, '0')}<span style="opacity:.35;font-size:.4em">/${total}</span>`;
      if (idxTitle) idxTitle.textContent = d.title;
      if (idxTag) idxTag.textContent = `${d.tag} — ${d.year}`;
    }
  };

  const drawLayers = (): void => {
    renderer.clear();
    renderer.render(backdrop.scene, backdrop.camera);
    renderer.clearDepth();
    renderer.render(scene, camera);
  };

  const tick = (now: number): void => {
    requestAnimationFrame(tick);
    // Lenis keeps ticking whether or not the scene is paused — see the pause
    // subscription above.
    lenis?.raf(now);
    state.progress += (state.progressTarget - state.progress) * 0.08;

    // work-section-local progress: the card sweep is driven by #tp-work's own
    // scroll range, so the columns never bleed into About / CV / Contact.
    if (work) {
      const r = work.getBoundingClientRect();
      const span = r.height - window.innerHeight;
      const raw = span > 0 ? -r.top / span : (r.top < 0 ? 1 : 0);
      state.workTarget = Math.min(1, Math.max(0, raw));
    }
    state.workP += (state.workTarget - state.workP) * 0.09;

    // Text-section veil: copy-heavy sections get a black veil over the canvas.
    // Driven by scroll position, which the reader controls, not by autonomous
    // motion — it has to keep responding while paused or copy sitting over a
    // frozen frame loses its scrim.
    let cover = 0;
    ['tp-about', 'tp-blog', 'tp-cv', 'tp-contact'].forEach((id) => {
      const el = byId(id);
      if (!el) return;
      const r = el.getBoundingClientRect();
      const vis = Math.min(r.bottom, window.innerHeight) - Math.max(r.top, 0);
      cover += Math.max(0, vis) / window.innerHeight;
    });
    state.textCover = Math.min(1, cover);
    // Light enough that the backdrop's shape still reads behind the copy; the
    // side scrims carry the rest of the contrast.
    if (veil) veil.style.opacity = (state.textCover * 0.4).toFixed(2);

    // Backdrop stage and the scrim that follows it: scroll-driven as well.
    let stage = 0;
    stageStarts.forEach((id) => {
      const el = byId(id);
      if (!el) return;
      stage += Math.min(1, Math.max(0, (window.innerHeight - el.getBoundingClientRect().top) / window.innerHeight));
    });
    state.stage = reduced ? stage : state.stage + (stage - state.stage) * 0.06;
    // The layers stage parks the field on the left: the scrim swaps sides.
    const wR = Math.max(0, 1 - Math.abs(state.stage - 2) * 1.6);
    if (scrim) scrim.style.opacity = (1 - wR).toFixed(3);
    if (scrimR) scrimR.style.opacity = wR.toFixed(3);

    // Everything below is either autonomous motion (camera drift, cursor
    // trailing, card focus tweens, the token stream) or the draw call
    // itself — this is the "animation" Pause animations means to stop, so
    // it stops here. The custom cursor is hidden by CSS while paused (see
    // `a11y.css`), which is what makes freezing it here correct instead of a
    // regression: there is nothing left on screen for it to drive.
    if (paused) return;

    const t = (now - pausedOffset) * 0.001;
    state.last = t;
    cursor.update();
    updateCamera(t);
    updateCards(t);
    // Outside `updateCards`: without plates it returns early, and the cue
    // would then sit over every section down to the footer.
    if (cue) cue.style.opacity = state.focused || state.progress > 0.05 ? '0' : '1';
    const p = cursor.pointer;
    /* Reduced motion keeps the shapes, which follow the scroll, and holds
       everything that would move on its own or with the pointer: the stream,
       the pointer-driven turn, the grain and the token counter. Turned on
       mid-visit, they hold where they stand rather than snap back to their
       start; turned off, the clock resumes from there and the turn eases back
       toward the pointer from the held angle. */
    if (reduced !== held.reduced) {
      if (reduced) {
        held.clock = t - held.spent;
        held.sx = p.sx;
        held.sy = p.sy;
      } else {
        held.spent = t - held.clock;
        p.sx = held.sx;
        p.sy = held.sy;
      }
      held.reduced = reduced;
    }
    const clock = reduced ? held.clock : t - held.spent;
    backdrop.update(clock, state.stage, p.nx, p.ny, reduced ? held.sx : p.sx, reduced ? held.sy : p.sy);
    if (tokens && (tokensAt < 0 || clock - tokensAt > 0.08)) {
      tokensAt = clock;
      tokens.textContent = Math.floor(1834217 + clock * 1240000 + state.stage * 9e5).toLocaleString(numberLocale);
    }
    if (post) post.render(drawLayers, clock); else drawLayers();
  };

  requestAnimationFrame(tick);
}
