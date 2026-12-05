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
imageAlt: "Illustration : une personne détendue à son bureau, au-dessus de trois missions de projets en parallèle, chacune une boucle pilote, exécutant, relecteur ; une seule décision remonte jusqu'à elle"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 1
---
*Épisode 1 de la série **« Agent Mission Workflow »** — confier une idée à un pilote, laisser les agents travailler, et reprendre la main quand une décision mérite mon attention.*

Un agent de code n'a pas besoin de moi pour trouver un bug. Il a besoin de moi pour décider quoi en faire.

## Ce que c'est

Agent Mission Workflow est un projet open source qui me sert à faire travailler des agents de code sur mes projets. Un agent pilote prépare et distribue le travail, d'autres agents l'exécutent, un agent d'un autre modèle le relit, et je ne garde que les décisions. L'ensemble tient dans des fichiers simples, un petit script et une mise en page pour Herdr, l'outil qui fait tourner les terminaux des agents.

Il répond à un problème concret : piloter plusieurs agents à la main, c'est copier des prompts d'un terminal à l'autre, relire de longs journaux pour savoir où en est chacun, et se souvenir de qui travaille sur quoi. La question qui le guide : **à quel moment un projet a-t-il vraiment besoin de moi ?**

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

Une mission ajoutait trois labs à **[GitHub Action Labs](https://github.com/TiPunchLabs/github-action-labs)**, mon environnement de formation local aux GitHub Actions. Le relecteur Codex a montré que le validateur du lab 4, censé prouver un vrai test d'intégration contre Redis, acceptait une étape qui se contentait d'imprimer les deux lignes attendues :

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

Quand j'ai écrit cet article, le registre comptait 9 projets et 46 missions, dont 35 closes. Parmi ces projets : GitHub Action Labs, mes contes créoles ([contes-creole](/blog/contes_creole_pyebwa_a_konesans/)), [laptop-bootstrap](/blog/laptop_bootstrap/), ce blog, et Agent Mission Workflow lui-même. Je ne tiens plus cette liste dans ma tête : elle est dans un fichier que le pilote relit.

### Travailler en parallèle sans collisions

Trois missions sur le même dépôt ont tourné en parallèle, chacune dans son propre worktree : un dossier de décisions d'architecture, un guide de démarrage rapide et un alias pour ouvrir Herdr App. Les deux premières, relues par Codex, ont été fusionnées comme [PR #3](https://github.com/TiPunchLabs/agent-workflow/pull/3) et [PR #4](https://github.com/TiPunchLabs/agent-workflow/pull/4). C'est au pilote, pas à moi, de garder leurs modifications séparées : chaque mission travaille dans son propre worktree, isolée des autres.

### Un point en une phrase

« Fais-moi le point » suffit. Le premier test du pilote l'a montré : une session neuve, sans aucun contexte de conversation, a retrouvé en deux minutes où en était chaque mission et ce qui m'attendait, à partir des seuls fichiers. Et quand une décision m'attend, elle arrive toujours avec une recommandation et une alternative : je peux trancher sans rouvrir le dossier.

### Une relecture qui trouve de vrais problèmes

Les deux `echo` en sont l'exemple. Codex ne croit pas le rapport de l'exécutant sur parole, et c'est pour ça qu'il trouve.

### Reprendre après un redémarrage

Pendant la mission de GitHub Action Labs, l'ordinateur a redémarré en plein milieu des tests. Herdr a restauré les terminaux, et le pilote a relancé l'exécutant pour refaire les tests ; la reprise m'a pris à peu près une minute.

---

## Herdr : ce que je vois en revenant

Quand je reviens au terminal, Herdr App affiche les agents et leurs terminaux. Ma mise en page ajoute en haut un compteur `ATTENTION · N` : un clic ouvre la liste de ce qui m'attend, au lieu de la chercher dans le défilement d'un terminal. À gauche, les missions en cours et l'équipe ; à droite, le contexte de la mission suivie et ses critères de validation. La mission, ses décisions et ses critères viennent des fichiers du workflow : Herdr ne sait rien de mes missions.

![Herdr App avec la mise en page d'Agent Mission Workflow : en haut le compteur ATTENTION et les compteurs de missions, à gauche les missions en cours et l'équipe (pilote, exécutant, agent éditorial, relecteur Codex), à droite le contexte d'une mission d'article et ses critères de validation encore à faire ; le terminal du pilote est masqué](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*La mise en page actuelle, sur la mission de l'épisode suivant : ce qui m'attend s'ouvre depuis le compteur en haut. Le terminal du pilote est masqué ici.*

---

## Ce que ça ne fait pas (encore)

- **Mon attention n'est pas encore mesurée.** La cible : que mon temps actif sur une mission reste sous 20 % de ce qu'il serait sans le workflow. Le pilote note mes interventions en minutes estimées, mais aucun ratio n'est mesuré pour l'instant.
- **La relecture dépend de l'environnement du relecteur.** Sur la mission de GitHub Action Labs, Codex n'avait pas Docker : l'exécution de bout en bout reposait sur l'exécutant, et la relecture sur ses preuves.
- **Les panneaux ne montrent que le travail en cours.** Une mission close quitte la liste des missions, l'attention et la validation ; seul le rapport des dix dernières closes reste lisible.
- **Fusionner n'est pas valider.** La mission de GitHub Action Labs est close sur un verdict partiel, avec dix points ouverts : j'ai autorisé la fusion en précisant qu'elle « ne transforme pas les parcours non vérifiés en parcours validés ».

---

## Le rôle du vibecoding dans ce projet

Agent Mission Workflow est construit avec des agents : à l'écriture de cet article, 20 des 24 commits du dépôt portaient la signature d'un modèle Claude, les quatre autres étaient des fusions. Cet article suit le même chemin : le pilote a choisi la mission et rassemblé les traces, un exécutant Claude Code a rédigé à partir de ces traces, et Codex a relu. La publication, elle, reste ma décision.

---

## Pour aller plus loin

Alors, à quel moment un projet a-t-il vraiment besoin de moi ? Quand il touche une limite que j'ai écrite, quand une recommandation ne couvre pas tous les cas, quand il faut décider d'un périmètre, d'une fusion ou d'une publication.

Le code est ouvert, sous licence MIT : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). Sous le capot, des registres en TOML pour les projets et les missions, des fichiers Markdown pour chaque mission, et un script `bin/aw` en Python, sans dépendance externe, qui les valide et les résume.

Pour essayer, il vous faut Linux et git, Python 3.11 ou plus, Claude Code pour le pilote et les exécutants, Codex CLI pour le relecteur, et jq si vous utilisez les commandes de Herdr en version terminal. Herdr est indispensable : c'est par lui que le pilote démarre les agents et leur parle, dans Herdr App ou dans sa version terminal. Le [guide de démarrage rapide](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/quickstart.fr.md) va du `git clone` au premier « Fais-moi le point ». Pour comprendre les choix, les [décisions d'architecture](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/adr/README.fr.md) expliquent pourquoi Claude Code pilote et Codex relit, pourquoi l'état vit dans des fichiers, et ce qui reste réservé au propriétaire.

Les prochains épisodes entreront dans le détail : la mission des deux `echo` de bout en bout, l'embarquement d'un dépôt existant, puis la reproduction de la mise en page Herdr. Si vous faites travailler plusieurs agents sur vos projets, je suis curieux de voir où vous placez vos propres décisions réservées : écrivez-moi, on compare nos installations.

Au fond, l'intérêt, c'est de pouvoir gérer plusieurs projets en même temps.
