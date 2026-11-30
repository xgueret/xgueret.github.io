---
title: "Pyébwa a Konesans : des contes guadeloupéens en 3D, en kréyòl et en français"
date: "2026-11-20"
updatedDate: "2026-11-30"
author: "Xavier GUERET"
description: "Premier volet de la série « Culture et IA » : un site de contes guadeloupéens, avec son arbre en Three.js où chaque livre ouvre son propre monde, page par page, en kréyòl, en français ou en bilingue — et comment des agents IA l'ont construit sans jamais toucher seuls à la langue."
tags:
  - "Three.js"
  - "TypeScript"
  - "Kréyòl"
  - "ia"
  - "claude-code"
  - "Open Source"
categories:
  - "Culture et IA"
  - "vibecoding"
  - "Projets Personnels"
image: "/images/posts/contes_creole_pyebwa_a_konesans.png"
imageAlt: "L'arbre de contes Pyébwa a Konesans tel qu'il est en ligne : un flamboyant sur un morne, trois cartes-livres suspendues à ses branches, le Konteur assis au premier plan, un lapin et un éléphant au milieu des héliconias"
draft: false
toc: true
series: "Culture et IA"
seriesOrder: 1
---
*Épisode 1 de la série **« Culture et IA »** — ce que l'IA peut faire pour une culture et une langue, et surtout ce qu'elle ne doit pas faire à leur place.*

*Mis à jour le 30 novembre 2026 : le site a maintenant une page d'accueil, une bibliothèque, un lexique et une page pour les classes ; l'arbre en 3D a sa propre page, et un troisième conte est en ligne.*

## Yé krik ! — Yé krak !

En Guadeloupe, un conte commence par un appel et une réponse. Le conteur lance « Yé krik ! », l'assistance répond « Yé krak ! », et l'histoire peut démarrer. Ces contes se transmettent d'abord à l'oral, et le **kréyòl** guadeloupéen avec eux.

Je voulais un endroit où un enfant puisse retrouver ce rituel sur un écran : entendre l'appel, choisir une histoire, la lire en créole, en français ou dans les deux. Pas une page de texte avec trois illustrations, mais un monde dans lequel on entre.

Le résultat, c'est [Pyébwa a Konesans](https://contes-creoles.tipunchlabs.fr/) — *l'arbre des connaissances*. Le code est ouvert, sous licence MIT : [TiPunchLabs/contes-creole](https://github.com/TiPunchLabs/contes-creole).

---

## Une page d'entrée, puis l'arbre

Le site s'ouvre sur une page d'accueil. En gros caractères, la devise du projet :

> **Chak fèy sé on kont.** — *Chaque feuille est un conte.*

En dessous, un cadre montre le flamboyant sur son morne. Sur ordinateur, c'est déjà la scène 3D qui tourne doucement ; sur téléphone, c'est une image fixe de la même scène, pour ne pas charger la 3D avant qu'on la demande. Un clic sur le cadre ou sur **Explorer l'arbre en 3D**, et la scène grandit jusqu'à remplir l'écran : on est dans l'arbre, à l'adresse `/arbre/`.

![La page d'accueil de Pyébwa a Konesans : le menu Bibliothèque, Lexique, En classe et le sélecteur Kréyòl / Français, la devise « Chak fèy sé on kont. » en grands caractères avec sa traduction, puis le flamboyant dans un cadre et le bouton « Explorer l'arbre en 3D »](/images/posts/contes_creole_pyebwa_a_konesans-accueil.png)

Plus bas, l'accueil mène à la bibliothèque, dont les cartes ouvrent chaque conte, et au lexique, puis un bandeau invite les classes. Le menu et le pied de page donnent accès aux rubriques, chacune avec sa propre page :

- la **Bibliothèque** (`/contes/`) : les contes en liste, avec une recherche, pour choisir un conte sans avoir à tourner autour de l'arbre ; **Lire le conte** ouvre le livre dans l'arbre, **Dans l'arbre** montre sa carte ;
- le **Lexique et proverbes** (`/lexique/`) : les mots kréyòl croisés dans les contes, et des proverbes avec leur traduction mot à mot et leur morale ;
- **En classe** (`/en-classe/`) : l'invitation aux enseignants, j'y reviens plus bas ;
- **À propos** (`/a-propos/`) : le projet, et comment signaler une correction ou proposer une contribution.

Un sélecteur **Kréyòl / Français**, en haut de chaque page, change la langue de toute l'interface. Le français est la langue par défaut, et le choix est mémorisé par le navigateur.

### Le nouveau design

Les pages du site ont leur propre charte, distincte de la scène 3D : papier crème, encre bleu nuit pour le texte et les contours, un rouge cramoisi pour l'accent, des panneaux pêche et bleu clair. Les titres sont dans une police d'affichage épaisse et condensée (**Bricolage Grotesque**), le texte courant en **Figtree**. Les cartes ont un contour net et une ombre dure décalée, comme des cartes découpées et posées sur la page.

Le mouvement reste discret : les blocs montent légèrement à l'écran quand on y arrive en faisant défiler. Choisir un conte depuis l'accueil ou la bibliothèque fait grandir la scène de l'arbre depuis la carte cliquée, puis ouvre le livre, sans changer de page. Sous `prefers-reduced-motion`, ni montée des blocs ni scène qui grandit : les liens mènent simplement à leur page.

Cette refonte part de mes maquettes et d'une spécification écrite ; ce qui est décrit ici est ce qui est en ligne, pas les maquettes.

### L'arbre

Une fois dans l'arbre, rien n'a changé dans le principe. On tourne autour du flamboyant en faisant défiler la page. Sur smartphone, on fait tourner la scène en glissant le doigt de droite à gauche ou de gauche à droite, et le même geste tourne les pages d'un conte. Des cartes-livres pendent aux branches ; un clic, et la caméra plonge dans le monde du conte. `Échap` ou le bouton retour, et on revient à l'arbre.

Au pied du tronc est assis le **Konteur**, sa lanterne posée à côté de lui. Survolez-le : la lanterne s'allume et il lance « Yé krik !… ». Cliquez : il vous ouvre un conte au hasard.

La scène s'est épurée : la barre de contes affichée en bas de l'écran a disparu, et l'arbre ne porte plus que les contes publiés. La liste existe toujours pour les lecteurs d'écran et le clavier : `Tab` passe d'un conte à l'autre, l'arbre tourne vers celui qui a le focus, `Entrée` l'ouvre.

Aujourd'hui, trois livres sont publiés :

- **Ti Kannot é Gwo Rako** (*Larivyè-la té swèf*, thème *Dlo · L'eau*) — un tout petit oiseau qui sait écouter, un énorme crabe qui veut toujours plus d'eau, et une rivière qui s'assèche. Douze pages, sur une île peinte à l'aquarelle.
- **Mila et le lambi qui avait perdu son chant** (*Un soir, au bord de la mer*) — un lambi resté muet, et une plongée sous la mer. Douze pages elles aussi.
- **Mila et le calebassier magique** (*Une lumière confiée, une promesse*, thème *Le jardin*) — la nuit tombe sur le jardin, Man Ninon ne retrouve plus le chemin de sa maison, et Mila va chercher une lumière au vieux calebassier. Douze pages, dans un jardin à l'aquarelle où les personnages marchent d'une page à l'autre.

![La carte de « Mila et le calebassier magique » au premier plan dans l'arbre, thème « Le jardin » : Mila en robe jaune tient une calebasse lumineuse sous le calebassier, devant une maison, la nuit](/images/posts/contes_creole_pyebwa_a_konesans-calebassier.png)

---

## Trois façons de lire

Chaque conte se lit en **Kréyòl**, en **Français** ou en **Bileng**. En mode bilingue, le texte kréyòl s'affiche avec la traduction française en dessous. Le choix de langue est conservé d'un livre à l'autre tant que la page de l'arbre reste ouverte. Ce sélecteur de lecture est distinct de celui de l'interface : on peut naviguer en français et lire un conte en kréyòl.

Le premier paragraphe de Ti Kannot, dans les deux langues :

> *On lè, adan on ti bouk ki té ant gwo pyébwa, flè wouj é montangn vè, té ni on bèl larivyè ki té ka travèsé bwa-la avan i té ka alé jwenn lanmè.*
>
> Il était une fois, dans un petit village entouré de grands arbres, de fleurs rouges et de collines vertes, une rivière qui traversait la forêt avant de rejoindre la mer.

Côté accessibilité, les cartes de l'arbre ne sont pas que des objets 3D : chacune a un point d'entrée accessible au clavier, la carte de texte est annoncée aux lecteurs d'écran (`aria-live`), et si WebGL reste indisponible, un message explique quoi faire au lieu d'un écran noir. Sous `prefers-reduced-motion`, la caméra de Ti Kannot coupe d'un plan à l'autre au lieu de glisser.

Pour la classe, il existe une option **Scène seule** : elle masque la carte de texte et ne laisse que le décor, les boutons de page et la langue. L'enseignant raconte, les élèves regardent le monde.

---

## Sous le capot

### Un univers par livre

Le site est en **TypeScript** strict, construit avec **Vite**, et toute la 3D passe par **Three.js** (r186), sans framework d'interface : les pages du site sont du HTML produit par des fonctions TypeScript. L'architecture tient en une idée : **l'arbre et chaque livre sont des univers isolés**.

```
src/
├── site/           # les pages du site : accueil, bibliothèque, lexique,
│                   # en classe, à propos ; menu, pied de page, langue
├── app/            # le shell : machine à états tree | dive | book | rise,
│                   # registre des livres, parseur Markdown, interface de lecture
├── shared/         # boîte à outils : RNG à graine, maths, helpers Three.js
├── tree/           # l'univers de l'arbre : paysage, flamboyant, Konteur, cartes
└── books/
    ├── ti-kannot/         # book.ts, story/{gcf,fr}.md, cover, staging, world/
    ├── mila/              # book.ts, story/{gcf,fr}.md, cover, world/
    └── mila-calebassier/  # book.ts, story/{gcf,fr}.md, cover, world/, assets/
```

Un livre, c'est un dossier avec un manifeste `book.ts` :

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

Le registre découvre les dossiers, les trie par `order` et ne charge le monde d'un livre qu'au moment où on y plonge. L'isolation n'est pas une convention : **ESLint** (`no-restricted-imports`) interdit à un univers d'importer autre chose que ses propres fichiers, `@shared/*` et le contrat du shell. Ajouter un conte, c'est ajouter un dossier, sans toucher aux autres.

Le premier conte de Mila va plus loin : c'est un livre **immersif**, qui apporte sa propre interface de lecture, son ambiance sonore et ses contrôles. Le shell lui laisse la main et ne garde que la carte dans l'arbre, la plongée, le retour et le sélecteur de langue.

### Le texte reste du texte

Les contes ne sont pas codés en dur dans les scènes. Chaque langue est un fichier Markdown, `story/gcf.md` (obligatoire) et `story/fr.md`, découpé en pages :

```markdown
---
lang: gcf
title: Ti Kannot é Gwo Rako
---

## Larivyè Klè {#ye-krik}
```

Le mot-clé `gcf` est le code du créole guadeloupéen. Le kréyòl est la langue de référence d'un conte, et le français vient s'y aligner page par page.

### Rien n'est modélisé à la main

Le flamboyant, les palmiers, l'île, la rivière et le ciel sont **générés par le code**, avec un générateur pseudo-aléatoire à graine propre à chaque univers. Même graine, même ordre de construction : le même arbre à chaque visite. Le Konteur est une photo détourée affichée face à la caméra, et les illustrations des couvertures sont recadrées dans un canvas 2D.

Le jardin du calebassier change d'outil, pas de principe. Le décor, le calebassier et les accessoires sont des modèles 3D (`.glb`) construits par des scripts **Blender**, et les lavis d'aquarelle sont peints par un script Python. Tout est régénérable : reconstruire depuis les scripts redonne des fichiers identiques à ceux du dépôt. Rien n'est téléchargé, rien n'est modélisé à la souris. Man Ninon, elle, est construite par le code, sur le même modèle que la figure de Mila.

Le tout est testé par **Vitest** (60 fichiers de tests au commit `2c38960`, le 30 novembre 2026), vérifié par la CI GitHub Actions et publié en statique sur **Netlify**, sans backend ni secret.

---

## La langue n'est pas un détail d'implémentation

C'est la partie du projet dont je suis le plus content, et celle où la prudence compte le plus. Un modèle de langage écrit volontiers « du créole ». Il mélange aussi volontiers le guadeloupéen avec le martiniquais ou l'haïtien, ou francise une tournure sans s'en rendre compte.

Le dépôt a donc un référentiel linguistique, dans `docs/kreyol/` : orthographe (conventions du **GEREC**), notes de grammaire, glossaire du projet, variantes acceptées et exclues, hiérarchie des sources de A à E. Et surtout un fichier de règles pour les agents, `AGENT_RULES.md`, qu'ils doivent lire avant de toucher la moindre phrase en kréyòl. Quelques règles, telles qu'écrites :

- ne **jamais mélanger les créoles** : une forme attestée en martiniquais ou en haïtien n'est pas une correction valable en guadeloupéen ;
- ne **jamais « corriger » le kréyòl sans source** : un cas que les sources ne tranchent pas va dans `variants.md`, marqué *À VALIDER PAR UN LOCUTEUR / RÉVISEUR CRÉOLOPHONE*, et le texte ne bouge pas ;
- ne **jamais traiter une variante régionale comme une faute** (Grande-Terre, Basse-Terre, Marie-Galante, Les Saintes, La Désirade).

Les décisions de langue restent humaines. Le nom même du projet en témoigne : *Pyébwa a Konesans* a été fixé par une décision éditoriale, après un audit linguistique, et non par un agent.

Jusqu'à fin novembre, les textes kréyòl non relus par un créolophone portaient une mention « bwouyon — à valider ». Le 25 novembre 2026, j'ai décidé de la retirer : le kréyòl est publié sans marque de brouillon, j'en prends la responsabilité et je le corrige au fil de l'eau. Les règles des agents n'ont pas bougé pour autant : un cas incertain va toujours dans `variants.md`, jamais dans le texte que lit l'enfant. Les deux libellés kréyòl ajoutés au lexique, « Mo pou mo » et « Sans a-y », y sont inscrits en attente d'un locuteur.

---

## Les contes des classes

La rubrique **En classe** porte une page à part : [Les contes des classes](https://contes-creoles.tipunchlabs.fr/en-classe/), annoncée aussi par un bandeau en bas de l'accueil. C'est une invitation aux enseignants du primaire :

> Vos élèves imaginent une histoire, en français, en créole guadeloupéen ou dans les deux langues. Contes Créoles peut lui donner vie dans le Pyébwa a Konesans, avec sa propre couverture, ses personnages et son univers.

La page détaille la part de chacun : en classe, les élèves imaginent et écrivent leur conte ; Contes Créoles l'étudie avec l'enseignant, puis lui donne sa couverture, ses illustrations et son univers, et l'intègre au site. L'architecture est prête pour ça : un conte de classe est un dossier de livre comme les autres. La page ne collecte rien elle-même, elle renvoie vers un formulaire de contact.

---

## Le rôle du vibecoding dans ce projet

Pyébwa a Konesans a été construit en grande partie en vibecoding avec **Claude Code**, et de manière de plus en plus structurée au fil des semaines.

Le point de départ est une maquette faite avec **Claude Design** : un export autonome de 2,1 Mo, avec React et Babel chargés depuis un CDN et toute la scène Three.js dans un seul fichier. Elle a servi de référence visuelle, puis a été portée en Vite + TypeScript, découpée en univers, débarrassée de ses dépendances CDN. Les premières grandes étapes ont chacune une spécification et un plan écrits avant le code (`docs/superpowers/`).

Les évolutions récentes passent par des **missions**, orchestrées par **agent-workflow**, mon poste de pilotage pour faire travailler plusieurs agents IA sur plusieurs projets à la fois (il a maintenant [son propre article](/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/)) : une session Claude Code pilote cadre la demande, une autre l'exécute sur une branche dédiée, **Codex** la relit, et la mission se termine sur un rapport avec un verdict et des preuves : captures, mesures de fréquence d'images, résultats de tests. Pour l'ambiance sous-marine de Mila, par exemple, l'exécutant a étudié un projet open source ([Abyssal Garden](https://github.com/Noniv/abyssal-garden), licence MIT) cloné en lecture seule, documenté ce qu'il en retenait, et mesuré l'impact sur les performances avant et après.

La nouvelle page d'accueil est passée par le même chemin. J'ai écrit une spécification et dessiné des maquettes ; l'exécutant les a portées, page par page, avec des captures à chaque étape. Puis j'ai repris la main plusieurs fois après avoir vu le résultat : retirer la barre de contes de l'arbre, ouvrir un conte en un seul clic, faire grandir la scène depuis la carte choisie, ajouter les proverbes. Chaque reprise est devenue une révision écrite, ajoutée au dossier de la mission.

Ce que les agents ne font pas : décider. Le merge, la mise en production, l'acceptation artistique et tout ce qui touche à la langue me reviennent. Au 30 novembre 2026 (commit `2c38960`), la branche principale compte 401 commits ; 345 portent la signature d'un modèle Claude, et aucune des 34 pull requests n'a été fusionnée sans moi. Pour un projet de cette taille (trois mondes de contes, un arbre animé, trois modes de lecture, un site de cinq rubriques) en deux mois, je n'aurais jamais pu le faire seul sur mon temps libre.

---

## Et la suite

Deux autres livres attendent déjà dans le dépôt, avec leur manifeste mais sans monde. Ils ne sont pas affichés tant qu'ils ne sont pas prêts. Le lexique, lui, commence petit : trois mots et trois proverbes, dans des fichiers YAML que j'édite à la main. Le vrai prochain jalon, c'est un conte écrit par une classe.

Le site est en ligne sur [contes-creoles.tipunchlabs.fr](https://contes-creoles.tipunchlabs.fr/) et le code sur [GitHub](https://github.com/TiPunchLabs/contes-creole). Si vous êtes enseignant en Guadeloupe, ou créolophone et prêt à relire du kréyòl, vous savez où frapper.
