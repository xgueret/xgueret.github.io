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

Faire travailler un agent de code sur un projet, ça va. Moi, j'en fais travailler plusieurs, sur plusieurs projets, et là c'est une autre histoire : copier des prompts d'un terminal à l'autre, relire de longs journaux pour savoir où en est chacun, me souvenir de quel agent travaille sur quoi.

<!-- À CONFIRMER (Xavier) : détail vécu proposé, à garder ou réécrire : « Je passais plus de temps à faire le facteur entre mes terminaux qu'à réfléchir à mes projets. Et chaque fois que je m'absentais, il fallait tout relire pour savoir où on en était. » -->

Alors j'ai construit Agent Mission Workflow : un dépôt open source de fichiers simples, avec un petit script et une mise en page pour Herdr, l'outil qui fait tourner les terminaux des agents. La question qui le guide tient en une ligne : **à quel moment un projet a-t-il vraiment besoin de moi ?**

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

Une mission, c'est une demande cadrée : un objectif, des critères de réussite et un verdict à la fin. Un agent **pilote** cadre chaque mission, la découpe en étapes vérifiables, les confie et organise les revues. Chaque étape est faite par un **exécutant** distinct, dans le dossier du projet. Un **relecteur** indépendant, d'un autre modèle, vérifie le résultat de façon contradictoire : Codex relit ce que Claude Code a écrit.

Et moi, le propriétaire, je ne garde que les décisions réservées, marquées ■ : un changement de périmètre, une fusion, une publication, une revue de plus que le nombre prévu. Pour le reste, je demande un point en une phrase.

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

Aucun pytest, aucun Redis. Le pilote a vérifié le constat dans le code, puis m'a posé une question : autoriser une correction et une revue de plus. Il avait joint sa recommandation, l'alternative et leurs conséquences. J'ai dit oui. L'exécutant a corrigé le validateur, et la revue suivante de Codex a confirmé que le problème était fermé.

Je n'ai ni trouvé ni corrigé le bug. J'ai décidé.

---

## Ce que ça change dans la gestion de mes projets

### Plusieurs projets en même temps

Au 28 novembre 2026, le registre compte 9 projets et 44 missions, dont 34 closes. Parmi ces projets : GitHub Action Labs, mes contes créoles ([contes-creole](/blog/contes_creole_pyebwa_a_konesans/)), [laptop-bootstrap](/blog/laptop_bootstrap/), ce blog, et Agent Mission Workflow lui-même. Je ne tiens plus cette liste dans ma tête : elle est dans un fichier que le pilote relit.

### Un point en une phrase

« Fais-moi le point » suffit. Le premier test du pilote l'a montré : une session neuve, sans aucun contexte de conversation, a retrouvé en deux minutes où en était chaque mission et ce qui m'attendait, à partir des seuls fichiers. Et quand une décision m'attend, elle arrive toujours avec une recommandation et une alternative : je peux trancher sans rouvrir le dossier.

### Une relecture qui trouve de vrais problèmes

Les deux `echo` en sont l'exemple. Codex ne croit pas le rapport de l'exécutant sur parole, et c'est pour ça qu'il trouve.

### Reprendre après un redémarrage

Pendant la mission de GitHub Action Labs, l'ordinateur a redémarré en plein milieu des tests. Herdr a restauré les terminaux, et le pilote a relancé l'exécutant pour refaire les tests ; la reprise m'a pris à peu près une minute.

### Travailler en parallèle sans collisions

Le 28 novembre, trois missions sur le même dépôt ont tourné en parallèle, chacune dans son propre worktree : un dossier de décisions d'architecture, un guide de démarrage rapide et un alias pour ouvrir Herdr App. Les deux premières, relues par Codex, ont été fusionnées comme [PR #3](https://github.com/TiPunchLabs/agent-workflow/pull/3) et [PR #4](https://github.com/TiPunchLabs/agent-workflow/pull/4). C'est au pilote, pas à moi, de ne lancer en parallèle que des missions qui ne touchent pas aux mêmes fichiers.

---

## Herdr : ce que je vois en revenant

Quand je reviens au terminal, Herdr App affiche les agents et leurs terminaux, et ma mise en page place la décision en attente au-dessus du terminal actif, pas dans son défilement. La mission, sa décision et ses critères viennent des fichiers du workflow : Herdr ne sait rien de mes missions.

![Herdr App avec la mise en page d'Agent Mission Workflow : à gauche l'équipe (pilote et exécutant), au centre la mission de cet article et sa décision PUBLISH en attente, à droite ses huit critères et le journal ; le terminal du pilote est masqué](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*La mission qui a produit cet article : la décision de publication attend au-dessus du terminal du pilote, masqué ici.*

---

## Ce que ça ne fait pas (encore)

- **Mon attention n'est pas encore mesurée.** La cible : que mon temps actif sur une mission reste sous 20 % de ce qu'il serait sans le workflow. Le pilote note mes interventions en minutes estimées, mais aucun ratio n'est mesuré pour l'instant.
- **La relecture dépend de l'environnement du relecteur.** Sur la mission de GitHub Action Labs, Codex n'avait pas Docker : l'exécution de bout en bout reposait sur l'exécutant, et la relecture sur ses preuves.
- **Les panneaux ne montrent que le travail en cours.** Une mission close n'y apparaît plus.
- **Fusionner n'est pas valider.** La mission de GitHub Action Labs est close sur un verdict partiel, avec dix points ouverts : j'ai autorisé la fusion en précisant qu'elle « ne transforme pas les parcours non vérifiés en parcours validés ».

---

## Le rôle du vibecoding dans ce projet

Agent Mission Workflow est construit avec des agents : au 28 novembre 2026, 20 des 24 commits du dépôt portent la signature d'un modèle Claude, les quatre autres sont des fusions. Cet article suit le même chemin : le pilote a choisi la mission et rassemblé les traces, un exécutant Claude Code a rédigé à partir de ces traces, et Codex a relu. La publication, elle, reste ma décision.

---

## Pour aller plus loin

Alors, à quel moment un projet a-t-il vraiment besoin de moi ? Quand il touche une limite que j'ai écrite, quand une recommandation ne couvre pas tous les cas, quand il faut décider d'un périmètre, d'une fusion ou d'une publication.
<!-- À CONFIRMER (Xavier) : ressenti proposé, à garder ou réécrire : « Aujourd'hui, je lance une mission, je fais autre chose, et quand je reviens, je sais en une phrase si on m'attend. » -->

Le code est ouvert, sous licence MIT : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). Sous le capot, des registres en TOML pour les projets et les missions, des fichiers Markdown pour chaque mission, et un script `bin/aw` en Python, sans dépendance externe, qui les valide et les résume.

Pour essayer, il vous faut Linux et git, Python 3.11 ou plus, Claude Code pour le pilote et les exécutants, Codex CLI pour le relecteur, et jq. Herdr est indispensable : c'est par lui que le pilote démarre les agents et leur parle, dans Herdr App ou dans sa version terminal. Le [guide de démarrage rapide](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/quickstart.fr.md) va du `git clone` au premier « Fais-moi le point ». Pour comprendre les choix, les [décisions d'architecture](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/adr/README.fr.md) expliquent pourquoi Claude Code pilote et Codex relit, pourquoi l'état vit dans des fichiers, et ce qui reste réservé au propriétaire.

Les prochains épisodes entreront dans le détail : la mission des deux `echo` de bout en bout, l'embarquement d'un dépôt existant, puis la reproduction de la mise en page Herdr. Si vous faites travailler plusieurs agents sur vos projets, je suis curieux de voir où vous placez vos propres décisions réservées : écrivez-moi, on compare nos installations.
