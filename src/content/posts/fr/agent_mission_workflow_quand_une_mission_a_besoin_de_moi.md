---
title: "Agent Mission Workflow : laisser des agents mener mes projets, et ne garder que les décisions"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Premier épisode de la série « Agent Mission Workflow » : le problème qu'il résout quand on fait travailler plusieurs agents de code, l'idée d'un pilote et d'un relecteur indépendant, et ce que ça a changé dans la gestion de mes projets."
tags:
  - "claude-code"
  - "Codex"
  - "Herdr"
  - "GitHub Actions"
  - "ia"
  - "Open Source"
categories:
  - "Intelligence Artificielle"
  - "DevOps"
  - "vibecoding"
image: "/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi.png"
imageAlt: "Recadrage de Herdr App pendant la mission de cet article : l'équipe à gauche, la décision PUBLISH en attente au-dessus du terminal"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 1
---
<!-- À CONFIRMER (Xavier) : en-tête provisoire recadré depuis la capture Herdr ; à remplacer par l'image générée depuis le prompt si tu le souhaites -->
*Épisode 1 de la série **« Agent Mission Workflow »** — confier une idée à un pilote, laisser les agents travailler, et reprendre la main quand une décision mérite mon attention.*

## Le problème : piloter des agents à la main

Faire travailler un agent de code sur un projet, ça va. Plusieurs agents, sur plusieurs projets, c'est une autre histoire : on copie des prompts d'un terminal à l'autre, on relit de longs journaux pour savoir où en est chacun, et on doit se souvenir de quel agent travaille sur quoi.

<!-- À CONFIRMER (Xavier) : détail vécu proposé, à garder ou réécrire : « Je passais plus de temps à faire le facteur entre mes terminaux qu'à réfléchir à mes projets. Et chaque fois que je m'absentais, il fallait tout relire pour savoir où on en était. » -->

Agent Mission Workflow est ma réponse à ce problème. C'est un dépôt open source de fichiers simples : des registres en TOML pour les projets et les missions, des artefacts Markdown pour chaque mission, un script `bin/aw` qui les valide et les résume, et une mise en page pour Herdr, l'outil qui fait tourner les terminaux des agents. La question qui le guide tient en une ligne : **à quel moment un projet a-t-il vraiment besoin de moi ?**

---

## L'idée en une image

```text
moi ── idée, brief ──────► pilote (Claude Code)
 ▲                           ├── étape ──► exécutant (Claude Code)
 │                           └── revue ──► relecteur (Codex, autre modèle)
 │
 └── ■ décision réservée ◄── question + recommandation + alternative
       (périmètre, fusion, publication, revue en plus)
```

Un agent **pilote** cadre chaque mission, la découpe en étapes vérifiables, les confie et organise les revues. Chaque étape est faite par un **exécutant** distinct, dans le dossier du projet, ou dans son propre worktree git quand plusieurs étapes touchent le même dépôt. Un **relecteur** indépendant, d'un autre modèle, vérifie le résultat de façon contradictoire : Codex relit ce que Claude Code a écrit. Et moi, le propriétaire, je ne garde que les décisions réservées, marquées ■ : un changement de périmètre, une fusion, une publication, un cycle de revue au-delà du plafond. Pour le reste, je demande un point en une phrase.

Tout ce qu'il faut pour reprendre vit dans des fichiers. Un agent redémarré, ou un autre agent, repart de là où le précédent s'est arrêté.

---

## Une mission, vue de mon côté

Le 14 novembre, une mission ajoutait trois labs à **GitHub Action Labs**, mon environnement de formation local aux GitHub Actions. Le relecteur Codex a montré que le validateur du lab 4, censé prouver un vrai test d'intégration contre Redis, acceptait une étape qui se contentait d'imprimer les deux lignes attendues :

```yaml
- name: Run the integration test
  run: |
    echo 'Connexion à Redis : localhost:6379'
    echo '1 passed'
```

Aucun pytest, aucun Redis. Le pilote a vérifié le constat dans le code, puis m'a posé une question : autoriser une correction et une revue de plus, avec sa recommandation, l'alternative et les conséquences de chaque choix. J'ai dit oui, en ajoutant un cas qu'il n'avait pas prévu : si Codex ne pouvait pas lancer Docker, l'exécutant produirait les preuves et Codex les vérifierait. C'est ce qui s'est passé. L'exécutant a cassé volontairement l'assertion du test dans une copie du lab, montré que le validateur rejetait désormais la variante aux deux `echo`, et la revue suivante a fermé le problème.

Je n'ai ni trouvé ni corrigé le bug. J'ai décidé.

---

## Ce que ça change dans la gestion de mes projets

### Plusieurs projets en même temps

Au 28 novembre 2026, le registre compte 9 projets et 44 missions, dont 36 enregistrées depuis la mise en service du pilote le 14 novembre, et 34 sont closes. Parmi ces projets : GitHub Action Labs, mes contes créoles ([contes-creole](/blog/contes_creole_pyebwa_a_konesans/)), [laptop-bootstrap](/blog/laptop_bootstrap/), ce blog, et Agent Mission Workflow lui-même. Je ne tiens plus cette liste dans ma tête : elle est dans un fichier que le pilote relit.

### Un point en une phrase

« Fais-moi le point » suffit. Le premier test du pilote l'a montré : une session neuve, sans aucun contexte de conversation, a retrouvé en deux minutes les missions actives, leurs dernières versions, les prochaines actions et cinq décisions en attente, à partir des seuls fichiers. Quand une décision m'attend, elle arrive toujours sous la même forme : une question, une recommandation, une alternative, les conséquences et le chemin de la preuve. Je peux trancher sans rouvrir le dossier.

### Une relecture qui trouve de vrais problèmes

Les deux `echo` en sont l'exemple. Cet article aussi est passé par là : sa propre relecture a relevé que j'avais présenté une reprise comme faite sans moi, alors qu'elle m'avait coûté une minute. Un relecteur d'un autre modèle, qui ne croit pas le rapport de l'exécutant, voit ce qu'on ne voit plus.

### Reprendre après un redémarrage

Pendant la mission de GitHub Action Labs, l'ordinateur a redémarré en plein rejeu des tests. Herdr a restauré les terminaux et les noms des agents, et le pilote a relancé l'exécutant avec une consigne précise : refaire le rejeu complet et garder le rejeu interrompu comme preuve. De mon côté, la reprise a coûté une minute estimée.

### Travailler en parallèle sans collisions

Le 28 novembre, trois missions sur le même dépôt ont tourné en parallèle, chacune dans son propre worktree : un dossier de décisions d'architecture, un guide de démarrage rapide et un alias pour ouvrir Herdr App. Les deux premières, relues par Codex, ont été fusionnées comme [PR #3](https://github.com/TiPunchLabs/agent-workflow/pull/3) et [PR #4](https://github.com/TiPunchLabs/agent-workflow/pull/4). La troisième est encore en cours.

### Mon attention, comme cible

Le workflow a une cible de conception : que mon temps actif sur une mission reste sous 20 % de ce qu'il serait sans lui. Le pilote note chacune de mes interventions avec une estimation en minutes ; sur la mission de GitHub Action Labs, six interventions, estimées à une minute chacune et deux pour la fusion. Ce sont des estimations, et aucun ratio n'est encore mesuré.

---

## Herdr : ce que je vois en revenant

Quand je reviens au terminal, Herdr App affiche les agents et leurs terminaux, et ma mise en page place la décision en attente au-dessus du terminal actif, pas dans son défilement. La mission, sa décision et ses critères viennent des fichiers du workflow : Herdr ne sait rien de mes missions.

![Herdr App avec la mise en page d'Agent Mission Workflow : à gauche l'équipe (pilote et exécutant), au centre la mission de cet article et sa décision PUBLISH en attente, à droite ses huit critères et le journal ; le terminal du pilote est masqué](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*La mission qui a produit cet article : la décision de publication attend au-dessus du terminal du pilote, masqué ici.*

---

## Ce que ça ne fait pas (encore)

- **L'attention n'est pas mesurée.** La cible des 20 % reste une cible : `bin/aw attention summary` affiche `ratio n/a`.
- **La relecture dépend de l'environnement du relecteur.** Sur la mission de GitHub Action Labs, Codex n'avait pas Docker : l'exécution de bout en bout reposait sur l'exécutant, et la relecture sur ses preuves.
- **Les panneaux ont des angles morts.** Une mission close n'y apparaît plus, et ils sont restés figés une fois plus de trente minutes, débloqués en changeant de mise en page ; la cause n'est pas établie.
- **Les validateurs lisent des journaux.** Des journaux délibérément forgés restent hors de leur portée.
- **Fusionner n'est pas valider.** La mission de GitHub Action Labs est close sur un verdict partiel, avec dix points ouverts : j'ai autorisé la fusion en précisant qu'elle « ne transforme pas les parcours non vérifiés en parcours validés ».

---

## Le rôle du vibecoding dans ce projet

Agent Mission Workflow est construit avec des agents : au 28 novembre 2026, 20 des 24 commits du dépôt portent la signature d'un modèle Claude, les quatre autres sont des fusions. Cet article suit le même chemin : le pilote a choisi la mission et rassemblé les traces, un exécutant Claude Code a rédigé à partir de ces traces, et Codex a relu. La publication, elle, reste ma décision.

---

## Pour aller plus loin

Alors, à quel moment un projet a-t-il vraiment besoin de moi ? Quand il touche une limite que j'ai écrite, quand une recommandation ne couvre pas tous les cas, quand il faut décider d'un périmètre, d'une fusion ou d'une publication. Le reste avance, et je le retrouve dans des fichiers.

<!-- À CONFIRMER (Xavier) : ressenti proposé, à garder ou réécrire : « Aujourd'hui, je lance une mission, je fais autre chose, et quand je reviens, je sais en une phrase si on m'attend. » -->

Le code est ouvert, sous licence MIT : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). Pour essayer, le [guide de démarrage rapide](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/quickstart.fr.md) va du `git clone` au premier « Fais-moi le point ». Pour comprendre les choix, les [décisions d'architecture](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/adr/README.fr.md) expliquent pourquoi Claude Code pilote et Codex relit, pourquoi l'état vit dans des fichiers, et ce qui reste réservé au propriétaire.

Les prochains épisodes entreront dans le détail : la mission des deux `echo` de bout en bout, l'embarquement d'un dépôt existant, puis la reproduction de la mise en page Herdr. Si vous faites travailler plusieurs agents sur vos projets, je suis curieux de voir où vous placez vos propres portes : écrivez-moi, on compare nos installations.
