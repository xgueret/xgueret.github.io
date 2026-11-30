---
title: "Pyébwa a Konesans: Guadeloupean tales in 3D, in Kréyòl and French"
date: "2026-11-20"
updatedDate: "2026-11-30"
author: "Xavier GUERET"
description: "Part one of the 'Culture and AI' series: a site of Guadeloupean tales, with its Three.js tree where each book opens its own world, page by page, in Kréyòl, French or both — and how AI agents built it without ever being trusted alone with the language."
tags:
  - "Three.js"
  - "TypeScript"
  - "Kréyòl"
  - "ai"
  - "claude-code"
  - "Open Source"
categories:
  - "Culture and AI"
  - "vibecoding"
  - "Personal Projects"
image: "/images/posts/contes_creole_pyebwa_a_konesans.png"
imageAlt: "The Pyébwa a Konesans tree of tales as it is live: a flamboyant tree on a hill, three book cards hanging from its branches, the Konteur sitting in the foreground, a rabbit and an elephant among the heliconias"
draft: false
toc: true
series: "Culture and AI"
seriesOrder: 1
---
*Episode 1 of the **"Culture and AI"** series — what AI can do for a culture and a language, and above all what it must not do in their place.*

*Updated on 30 November 2026: the site now has a home page, a library, a lexicon and a page for classrooms; the 3D tree has its own page, and a third tale is live.*

## Yé krik! — Yé krak!

In Guadeloupe, a tale starts with a call and a response. The storyteller calls "Yé krik!", the audience answers "Yé krak!", and the story can begin. These tales travel by word of mouth first, and Guadeloupean **Kréyòl** travels with them.

I wanted a place where a child could find that ritual on a screen: hear the call, pick a story, read it in Creole, in French, or in both. Not a page of text with three pictures, but a world you step into.

The result is [Pyébwa a Konesans](https://contes-creoles.tipunchlabs.fr/) — *the tree of knowledge*. The code is open, under the MIT license: [TiPunchLabs/contes-creole](https://github.com/TiPunchLabs/contes-creole).

---

## A home page, then the tree

The site opens on a home page. In large type, the project's motto:

> **Chak fèy sé on kont.** — *Every leaf is a tale.*

Below it, a frame shows the flamboyant tree on its hill. On a computer, that is already the 3D scene, turning slowly; on a phone, it is a still picture of the same scene, so the 3D isn't loaded before you ask for it. Click the frame or **Explorer l'arbre en 3D** (explore the tree in 3D), and the scene grows until it fills the screen: you are in the tree, at `/arbre/`.

![The Pyébwa a Konesans home page: the menu (Bibliothèque, Lexique, En classe) and the Kréyòl / Français switch, the motto "Chak fèy sé on kont." in large type with its translation, then the flamboyant tree in a frame and the "Explorer l'arbre en 3D" button](/images/posts/contes_creole_pyebwa_a_konesans-accueil.png)

Further down, the home page leads to the library, whose cards open each tale, and to the lexicon, then a band invites classrooms in. The menu and the footer give access to the sections, each with its own page:

- the **Library** (`/contes/`): the tales as a list, with a search box, to pick a tale without having to walk around the tree; **Lire le conte** (read the tale) opens the book in the tree, **Dans l'arbre** (in the tree) shows its card;
- **Lexicon and proverbs** (`/lexique/`): the Kréyòl words met in the tales, and proverbs with their word-for-word translation and their moral;
- **In class** (`/en-classe/`): the invitation to teachers, more on that below;
- **About** (`/a-propos/`): the project, and how to report a correction or offer a contribution.

A **Kréyòl / Français** switch at the top of every page changes the language of the whole interface. French is the default, and the browser remembers the choice.

### The new design

The site's pages have their own look, separate from the 3D scene: cream paper, navy ink for text and outlines, a crimson accent, peach and light-blue panels. Headings use a heavy, condensed display face (**Bricolage Grotesque**), body text **Figtree**. Cards have a crisp outline and a hard offset shadow, like paper cut-outs laid on the page.

Motion stays quiet: blocks rise slightly into view as you scroll to them. Picking a tale from the home page or the library grows the tree scene out of the card you clicked, then opens the book, without changing page. Under `prefers-reduced-motion`, no rising blocks and no growing scene: links simply lead to their page.

This redesign started from my mockups and a written specification; what is described here is what is live, not the mockups.

### The tree

Once in the tree, nothing has changed in principle. You go round the tree by scrolling. On a smartphone, you turn the scene by swiping right to left or left to right, and the same gesture turns a tale's pages. Book cards hang from its branches; one click and the camera dives into the tale's world. `Esc` or the back button takes you back to the tree.

At the foot of the trunk sits the **Konteur**, the storyteller, his lantern beside him. Hover over him: the lantern lights up and he calls "Yé krik!…". Click: he opens a random tale for you.

The scene got leaner: the bar of tales along the bottom of the screen is gone, and the tree now carries only the published tales. The list still exists for screen readers and the keyboard: `Tab` moves from one tale to the next, the tree turns to the focused one, `Enter` opens it.

Three books are published today:

- **Ti Kannot é Gwo Rako** (*Larivyè-la té swèf*, theme *Dlo · L'eau*) — a tiny bird who knows how to listen, a huge crab who always wants more water, and a river running dry. Twelve pages, on a watercolour island.
- **Mila et le lambi qui avait perdu son chant** (*Mila and the conch that lost its song*) — a silent conch shell and a dive under the sea. Twelve pages too.
- **Mila et le calebassier magique** (*Mila and the magic calabash tree*, theme *Le jardin*, the garden) — night falls over the garden, Man Ninon can no longer find the path to her house, and Mila goes to the old calabash tree for a light. Twelve pages, in a watercolour garden where the characters walk from one page to the next.

![The card for "Mila et le calebassier magique" up front in the tree, theme "Le jardin": Mila in a yellow dress holds a glowing calabash under the calabash tree, in front of a house, at night](/images/posts/contes_creole_pyebwa_a_konesans-calebassier.png)

---

## Three ways to read

Every tale reads in **Kréyòl**, **Français** or **Bileng**. In bilingual mode, the Kréyòl text shows with the French translation underneath. The language choice carries over from one book to the next as long as the tree page stays open. This reading switch is separate from the interface one: you can browse in French and read a tale in Kréyòl.

The first paragraph of Ti Kannot, in both languages:

> *On lè, adan on ti bouk ki té ant gwo pyébwa, flè wouj é montangn vè, té ni on bèl larivyè ki té ka travèsé bwa-la avan i té ka alé jwenn lanmè.*
>
> Il était une fois, dans un petit village entouré de grands arbres, de fleurs rouges et de collines vertes, une rivière qui traversait la forêt avant de rejoindre la mer.

(Once upon a time, in a small village among tall trees, red flowers and green hills, there was a river that ran through the forest before it reached the sea.)

On accessibility, the cards on the tree are not just 3D objects: each one has a keyboard entry point, the text card is announced to screen readers (`aria-live`), and if WebGL stays unavailable, a message explains what to do instead of a black screen. Under `prefers-reduced-motion`, Ti Kannot's camera cuts from shot to shot instead of gliding.

For the classroom, there is a **Scène seule** (scene only) option: it hides the text card and leaves the scenery, the page buttons and the language. The teacher tells the story, the pupils look at the world.

---

## Under the hood

### One universe per book

The site is strict **TypeScript**, built with **Vite**, and all the 3D goes through **Three.js** (r186), with no UI framework: the site's pages are HTML produced by TypeScript functions. The architecture boils down to one idea: **the tree and every book are isolated universes**.

```
src/
├── site/           # the site's pages: home, library, lexicon,
│                   # in class, about; menu, footer, language
├── app/            # the shell: tree | dive | book | rise state machine,
│                   # book registry, Markdown parser, reading UI
├── shared/         # toolbox: seeded RNG, maths, Three.js helpers
├── tree/           # the tree universe: landscape, flamboyant, Konteur, cards
└── books/
    ├── ti-kannot/         # book.ts, story/{gcf,fr}.md, cover, staging, world/
    ├── mila/              # book.ts, story/{gcf,fr}.md, cover, world/
    └── mila-calebassier/  # book.ts, story/{gcf,fr}.md, cover, world/, assets/
```

A book is a folder with a `book.ts` manifest:

```typescript
export default defineBook({
  id: "ti-kannot",
  order: 1,
  ready: true,
  card: { title: "Ti Kannot é Gwo Rako", sub: "Larivyè-la té swèf", theme: "Dlo · L’eau" },
  cover: paintCover,
  world: () => import("./world/index"),
});
```

The registry discovers the folders, sorts them by `order`, and only loads a book's world when you dive into it. The isolation is not a convention: **ESLint** (`no-restricted-imports`) forbids a universe from importing anything but its own files, `@shared/*` and the shell's contract. Adding a tale means adding a folder, without touching the others.

Mila's first tale goes further: it is an **immersive** book that brings its own reading interface, its own soundscape and its own controls. The shell steps aside and keeps only the card on the tree, the dive, the way back and the language switch.

### Text stays text

The tales are not hard-coded into the scenes. Each language is a Markdown file, `story/gcf.md` (required) and `story/fr.md`, split into pages:

```markdown
---
lang: gcf
title: Ti Kannot é Gwo Rako
---

## Larivyè Klè {#ye-krik}
```

`gcf` is the language code for Guadeloupean Creole. Kréyòl is a tale's reference language, and French lines up with it page by page.

### Nothing is modelled by hand

The flamboyant, the palm trees, the island, the river and the sky are **generated in code**, with a seeded pseudo-random generator owned by each universe. Same seed, same build order: the same tree on every visit. The Konteur is a cut-out photo facing the camera, and the cover illustrations are cropped in a 2D canvas.

The calabash tree's garden changes tools, not principle. The set, the tree and the props are 3D models (`.glb`) built by **Blender** scripts, and the watercolour washes are painted by a Python script. Everything can be regenerated: rebuilding from the scripts gives files identical to the ones in the repository. Nothing is downloaded, nothing is modelled with a mouse. Man Ninon herself is built in code, on the same plan as Mila's figure.

It is all tested with **Vitest** (60 test files at commit `2c38960`, on 30 November 2026), checked by GitHub Actions CI, and served as static files from **Netlify**, with no backend and no secrets.

---

## The language is not an implementation detail

This is the part of the project I'm happiest with, and the one where caution matters most. A language model will happily write "Creole". It will just as happily blend Guadeloupean with Martinican or Haitian, or turn a phrase into French without noticing.

So the repository has a language reference in `docs/kreyol/`: spelling (**GEREC** conventions), grammar notes, a project glossary, accepted and excluded variants, and a source hierarchy from A to E. Above all, it has a rules file for agents, `AGENT_RULES.md`, which they must read before touching a single sentence of Kréyòl. A few of the rules, as written:

- **never mix creoles**: a form attested in Martinican or Haitian Creole is not a valid correction in Guadeloupean;
- **never "fix" Kréyòl without a source**: a case the sources cannot settle goes into `variants.md`, flagged *À VALIDER PAR UN LOCUTEUR / RÉVISEUR CRÉOLOPHONE* (to be checked by a Creole speaker), and the text stays as it is;
- **never treat a regional variant as a mistake** (Grande-Terre, Basse-Terre, Marie-Galante, Les Saintes, La Désirade).

Language decisions stay human. The project's own name shows it: *Pyébwa a Konesans* was settled by an editorial decision after a language audit, not by an agent.

Until late November, Kréyòl texts not yet reviewed by a Creole speaker carried a "bwouyon — à valider" (draft, to be checked) label. On 25 November 2026, I decided to remove it: the Kréyòl is published with no draft marker, I take responsibility for it and correct it as I go. The agents' rules did not move: an uncertain case still goes into `variants.md`, never into the text a child reads. The two Kréyòl labels added to the lexicon, "Mo pou mo" and "Sans a-y", are listed there, awaiting a speaker.

---

## Tales from the classroom

The **In class** section has a page of its own: [Les contes des classes](https://contes-creoles.tipunchlabs.fr/en-classe/) (tales from the classroom), also announced by a band at the bottom of the home page. It is an invitation to primary school teachers: their pupils imagine a story, in French, in Guadeloupean Creole or in both, and the project gives it a life in the Pyébwa a Konesans, with its own cover, characters and world.

The page spells out who does what: in class, pupils imagine and write their tale; Contes Créoles studies it with the teacher, then gives it its cover, illustrations and world, and adds it to the site. The architecture is ready for it: a class tale is a book folder like any other. The page collects nothing itself; it points to a contact form.

---

## The role of vibecoding in this project

Pyébwa a Konesans was largely built through vibecoding with **Claude Code**, in a way that grew more structured week after week.

The starting point was a mockup made with **Claude Design**: a 2.1 MB self-contained export, with React and Babel loaded from a CDN and the whole Three.js scene in a single file. It served as the visual reference, then was ported to Vite + TypeScript, split into universes, and stripped of its CDN dependencies. The first big steps each got a written spec and plan before any code (`docs/superpowers/`).

Recent changes go through **missions**, run from **agent-workflow**, my control room for driving several AI agents across several projects at once (it now has [its own article](/en/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/)): a pilot Claude Code session frames the request, another one runs it on a dedicated branch, **Codex** reviews it, and the mission ends with a report carrying a verdict and evidence: screenshots, frame-rate measurements, test results. For Mila's underwater atmosphere, for instance, the executor studied an open source project ([Abyssal Garden](https://github.com/Noniv/abyssal-garden), MIT license) cloned read-only, wrote down what it took from it, and measured performance before and after.

The new home page went down the same road. I wrote a specification and drew mockups; the executor built them, page by page, with screenshots at each step. Then I stepped back in several times after seeing the result: remove the bar of tales from the tree, open a tale in a single click, grow the scene out of the chosen card, add the proverbs. Each of those became a written revision, added to the mission's folder.

What the agents don't do: decide. Merging, going live, artistic sign-off and anything touching the language are mine. As of 30 November 2026 (commit `2c38960`), the main branch holds 401 commits; 345 carry a Claude model's signature, and none of the 34 pull requests was merged without me. For a project this size (three tale worlds, an animated tree, three reading modes, a five-section site) in two months, I could never have done it alone in my spare time.

---

## What's next

Two more books are already waiting in the repository, with their manifest but no world. They stay hidden until they are ready. The lexicon starts small: three words and three proverbs, in YAML files I edit by hand. The real next milestone is a tale written by a class.

The site is live at [contes-creoles.tipunchlabs.fr](https://contes-creoles.tipunchlabs.fr/) and the code is on [GitHub](https://github.com/TiPunchLabs/contes-creole). If you teach in Guadeloupe, or speak Creole and are willing to proofread some Kréyòl, you know where to knock.
