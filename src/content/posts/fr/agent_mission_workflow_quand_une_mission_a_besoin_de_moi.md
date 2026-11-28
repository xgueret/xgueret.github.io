---
title: "Agent Mission Workflow : à quel moment une mission a-t-elle vraiment besoin de moi ?"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Premier épisode de la série « Agent Mission Workflow » : une vraie mission, deux echo qui validaient un lab à tort, et ce qui a permis aux agents d'avancer sans moi jusqu'aux décisions qui me revenaient."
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
imageAlt: "Recadrage de Herdr App pendant la mission de cet article : la décision PUBLISH en attente et les critères de réussite"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 1
---
<!-- À CONFIRMER (Xavier) : en-tête provisoire recadré depuis la capture Herdr ; à remplacer par l'image générée depuis le prompt si tu le souhaites -->
*Épisode 1 de la série **« Agent Mission Workflow »** — confier une idée à un pilote, laisser les agents travailler, et reprendre la main quand une décision mérite mon attention.*

## Deux echo qui validaient un lab

Le 14 novembre 2026, **Codex** rend sa quatrième revue sur une mission de **GitHub Action Labs**, mon environnement de formation local aux GitHub Actions. Verdict : `CHANGES_REQUESTED`, sur le commit `555a230`. Un seul problème majeur, F1 :

> Printed messages are accepted as proof of a real integration test against Redis.

Le lab 4, « Réutiliser la configuration », demande à l'apprenant de faire tourner un vrai test d'intégration contre Redis. Le validateur du lab cherchait deux lignes dans la sortie du job :

```python
exchanged = any(
    "Connexion à Redis : localhost:6379" in o and "1 passed" in o
    for o in outputs
)
```

Codex a écrit le contre-exemple. Dans une copie de la solution, il a remplacé l'étape d'intégration par ceci :

```yaml
- name: Run the integration test
  run: |
    echo 'Connexion à Redis : localhost:6379'
    echo '1 passed'
```

Aucun pytest, aucun client Redis. Les contrôles de configuration acceptaient cette variante, et la fonction `check_run()` concluait « échange avec Redis prouvé ». Le contre-test existant ne rattrapait rien : il ne cassait que les tests unitaires.

Codex ne pouvait pas lancer Docker dans son bac à sable. Il ne l'a pas caché. Il a appelé la fonction de validation, sans la modifier, sur une sortie synthétique : `OK`. En retirant les deux `echo` de la même entrée : échec. Et il précise lui-même : « an end-to-end act exit 0 was not observed ».

Ce n'est pas moi qui ai trouvé le trou, ni moi qui l'ai vérifié en premier. Le pilote l'a recoupé dans le code, puis m'a posé une question avec une recommandation, une alternative et leurs conséquences. Ma part, c'était la décision. C'est tout le sujet de cet article : comment une mission arrive à ce point-là sans moi, et ce qui se passe quand elle y arrive.

---

## Le cadre : une mission, quatre rôles

La mission s'appelle `2026-11-13-dynamic-workflows-labs`. Le brief du 13 novembre : ajouter trois labs à GitHub Action Labs (« Piloter la CI », « Tester sur plusieurs environnements », « Réutiliser la configuration »), deux guides, `gh` dans l'image, des validateurs, des preuves, une revue Codex et une PR en brouillon. Quinze critères d'acceptation, AC1 à AC15. AC12 dit comment la validation doit prouver ce qu'elle affirme.

Quatre rôles se partagent le travail :

- **moi**, le propriétaire : le brief et les décisions réservées ;
- **le pilote**, une session **Claude Code** nommée `pilotage` : il tient le registre, écrit les briefs, dispatche, recoupe les constats et me prépare les décisions ;
- **l'exécutant**, une autre session Claude Code (agent `exec-gal`), qui travaille dans le dépôt du projet ;
- **le relecteur**, Codex (agent `review`), réseau coupé, qui relit de façon contradictoire.

Un détail de chronologie compte : cette mission a traversé la naissance du pilote. Les revues 1 à 3 ont eu lieu le 13 novembre, avant que le poste de pilotage existe. C'était alors l'exécutant qui lançait le relecteur Codex, selon la procédure de mon dépôt `laptop-bootstrap`. Le poste a été installé le matin du 14, et les rôles ont été revus en cours d'installation : d'abord Codex comme pilote, puis Claude Code `pilotage` aux commandes et Codex en relecture. Tout ce que je raconte à partir de la revue 4 a été piloté par cette session.

Premier test du pilote, à 11 h 31 : une session `pilotage` toute neuve, sans aucun contexte de conversation, reçoit « Fais-moi le point ». Deux minutes plus tard, elle a retrouvé les missions actives, les dernières versions vérifiables (`555a230` pour celle-ci), les prochaines actions et cinq décisions en attente, **à partir des seuls fichiers**.

---

## Embarquer un dépôt existant

Le pilote ne devine rien. Il lit deux registres en TOML : un pour les projets, un pour les missions. `bin/aw check` valide leur cohérence, `bin/aw point` donne l'état en lecture seule.

GitHub Action Labs a été inscrit à la main par la session d'installation, le 14 novembre, comme unique projet désigné. Les dépôts suivants, dont ce blog le 20 novembre, sont passés par `project-init onboard`, à partir d'un contrôle en lecture seule. Voici l'entrée du projet, chemins anonymisés :

```toml
[[projects]]
id = "github-action-labs"
path = "<workspace>/github-action-labs"
missions_dir = "docs/missions"
family = "course"
workflow_doc = "<workspace>/laptop-bootstrap/docs/agent-workflow.md"
artifact_convention = "laptop-bootstrap-v1"
max_reviews = 3                   # = 2 correction cycles; a 4th needs Xavier's explicit authorization
notes = [
  "Owner lab session: Compose project github-action-labs on 127.0.0.1:8380/8381, volume github-action-labs_home — never touch it from an agent.",
]
```

Le critère de vérification du projet est déjà dans le dépôt : chaque lab livre son `tools/validate.py`, des contrôles statiques puis des scénarios rejoués avec **act**. Le pilote n'a pas à l'inventer, il le reprend.

Si je ne devais garder qu'une ligne, ce serait `max_reviews = 3`, avec son commentaire. C'est l'information que je n'ai plus à répéter à chaque mission : combien de revues les agents peuvent enchaîner seuls, et qui lève la limite. Le plafond était atteint après la revue 3. Les revues 4, 5 et 6 sont donc toutes passées par moi, sous les noms D3, D4 et D5. La note sur ma session de lab en cours joue le même rôle : une règle « ne jamais toucher » écrite une fois, pas rappelée dans chaque brief.

---

## Le passage de relais entre Claude Code et Codex

Je suis une seule décision, F1, du constat jusqu'à la preuve qui l'a fermé.

### La demande de décision

Avec D3, j'avais autorisé la quatrième revue. Sur F1, le pilote ne s'est pas contenté de transmettre : il a recoupé le constat dans `validate.py`, puis m'a présenté la décision D4 sous une forme fixe. La question : autoriser un cycle de correction et une cinquième revue. La recommandation : « F1 is a real AC12 hole […] Fix is small and named by the reviewer ». L'alternative : « accept 555a230 with F1 as a documented limitation ». Les conséquences : un tour d'exécutant et une revue, « ~1 min of Xavier ». Et le chemin de la preuve, `review-4.md#findings`.

Ma réponse, telle qu'elle est consignée dans la mission :

> « D4 oui. J’autorise un cycle de correction de F1 sur AC12 par le même exécutant, puis une cinquième revue Codex du commit corrigé. Je veux les preuves des deux essais de bout en bout avec act : échec attendu sur l’assertion d’intégration et rejet par le validateur, puis réussite après restauration. Si Codex ne peut pas lancer Docker, fais produire les preuves dans l’environnement de test autorisé et demande-lui de vérifier le diff et ces preuves. Précise qui a exécuté chaque essai et fais mettre report.md à jour par l’exécutant. La fusion reste à ma décision. »

### La correction

Le pilote a écrit un brief de correction et l'a envoyé à **la même session d'exécutant**, reprise avec tout son contexte. La correction suit ce que Codex avait proposé : casser l'assertion de référence du test d'intégration dans une copie fraîche, relancer act, et exiger que le job d'intégration échoue **sur cette assertion-là**. Codex l'avait dit clairement : « Merely adding another fixed log marker leaves the same defect. »

Le commit `de6073b` ajoute `check_integration_really_runs()`. Le cœur du changement :

```python
INTEGRATION_ASSERT = "    assert float(client.get(KEY)) == 212\n"
INTEGRATION_BROKEN = "    assert float(client.get(KEY)) == 213\n"
INTEGRATION_EVIDENCE = "assert 212.0 == 213"
```

```python
        result.check(
            outcome == "failure"
            and INTEGRATION_EVIDENCE in output
            and INTEGRATION_NODE in output,
```

Un `echo` peut imprimer « 1 passed ». Il ne peut pas faire échouer pytest sur `assert 212.0 == 213`.

### Les trois essais

Puis l'ordinateur a redémarré, à 15 h 50, en plein rejeu. J'y reviens plus bas. Le rejeu complet a été relancé et l'exécutant a enchaîné trois essais de bout en bout avec act :

- **A**, la variante avec les deux `echo` : le validateur sort en code 1. Extrait exact de son diagnostic :

  ```text
  job success sans `assert 212.0 == 213` sur integration/test_redis_store.py::test_conversion_round_trip_through_redis : le test d'intégration n'est pas réellement exécuté
  ```

- **B**, l'assertion cassée dans le lab : le job d'intégration échoue sur `AssertionError: assert 212.0 == 213`, le validateur rejette ;
- **C**, tout restauré : code 0.

Avec la non-régression des revues précédentes : 31 cas sur 31 conformes.

### La revue qui ferme, et celle qui ouvre

Codex n'avait toujours pas Docker. Comme demandé dans D4, il a vérifié le diff, les résultats statiques et l'interprétation des journaux archivés, sans lancer act. Sa revue 5 attribue chaque essai à l'exécutant Claude Code, horodatage UTC à l'appui, et conclut : « The original echo-only false positive is closed. »

Verdict `PASS_WITH_RESERVATIONS`. Mais la même revue ouvre une réserve, O1 : le lab 3 a le même trou dans son job sur runner, constaté à la lecture du code, hors du périmètre de D4. Codex ne s'en sert pas pour demander des changements : il le signale pour que je décide du périmètre. J'ai répondu D5 : un cycle ciblé sur O1 et deux constats mineurs, puis une sixième revue. Correction `5a208e7`, 36 cas sur 36 conformes, revue 6 sans nouveau constat.

---

## Ce que Herdr m'a évité de construire

Le geste qui m'intéresse ici est simple : je reviens au terminal après une absence. Je veux retrouver la mission, lire son état, et savoir si une décision m'attend.

Pendant la mission de novembre, j'utilisais **Herdr 0.9.1**, en mode TUI. Aujourd'hui, le poste tourne dans **Herdr App 0.1.18**. Il faut séparer trois contributions.

**Ce que Herdr fournit nativement :**

- des terminaux et des agents nommés, pilotés en ligne de commande (`herdr agent start`, `prompt`, `read`, `get`) ;
- après le redémarrage du 14 novembre, les volets de terminal, leurs étiquettes et les noms d'agents restaurés ;
- dans Herdr App, des layouts en JSON avec des blocs intégrés (`spaces`, `tabs`, `pane`, `workspace-status`) et des mods JavaScript rechargés à chaud.

**Ce que j'ai configuré :**

- le layout `tipunch-mission` : une barre latérale de 232 px (01 — Équipe), une colonne centrale, une colonne de 320 px (03 — Validation) ;
- le bloc 02 — Mission, fixé à 168 px, placé **au-dessus** des onglets et du terminal actif ;
- le thème et les polices : Space Grotesk pour l'interface, JetBrains Mono 14 pour les terminaux.

**Ce que fait le code d'Agent Mission Workflow :**

- `bin/aw herdr` écrit des étiquettes sur les terminaux : `amw.role`, `amw.name`, `amw.mission` ;
- `bin/aw` publie `.amw-herdr.json` à partir du registre des missions ;
- quatre mods se partagent l'écran : `tp-brand` affiche la barre du haut, statique ; `tp-team` compose l'équipe à partir des étiquettes des terminaux ; `tp-decision` et `tp-evidence` chargent `.amw-herdr.json` et le journal de la mission via `shared/amw.js`. Aucun ne devine un rôle.

Un seul choix de mise en page répond à ma question « une décision m'attend-elle ? » : le bloc des décisions est au-dessus du terminal, à hauteur fixe. Quand je reviens, la décision en attente est au-dessus de ce que fait l'agent, pas dans son défilement.

```json
{
  "id": "decision",
  "type": "block",
  "content": {
    "mod": "tp-decision"
  },
  "size": {
    "px": 168
  }
}
```

Côté code, un critère suit un chemin précis jusqu'à l'écran. Le pilote l'écrit dans le registre (`[[missions.criteria]]`), la fonction `herdr_payload()` de `bin/aw` le recopie dans `.amw-herdr.json` à chaque `bin/aw check` (ou `ack`, ou `herdr publish`), et le mod `tp-evidence` l'affiche avec ✓, ○ ou ×. Herdr ne sait rien de mes missions. Tout ce qui est « mission » vient des fichiers du workflow.

### Ce que les panneaux ne montrent pas

Il faut être honnête sur les limites observées le 28 novembre.

La première : `herdr_payload()` ignore les missions au statut `done`. Une mission close n'apparaît jamais. Quand le pilote est positionné sur une mission close, la colonne 02 affiche « Mission absente de …/.amw-herdr.json (close ou non publiée : bin/aw herdr publish). » et la colonne 03 « Aucune mission active. »

La seconde : il faut que les critères soient publiés. Ce jour-là, aucune des huit missions publiées n'en avait. La colonne 03 aurait affiché « Aucun critère publié : le pilote les ajoute au registre ([[missions.criteria]]) puis lance bin/aw check. »

Une troisième limite est apparue en préparant cette capture. Après un changement de mission affichée, les colonnes 02 et 03 sont restées plus de trente minutes sur « Lecture de la mission… » et « Lecture du dossier de mission… », pendant que la colonne 01 continuait de se mettre à jour. Recharger le même layout n'a rien changé ; passer à un autre layout puis revenir à `tipunch-mission` a débloqué les panneaux. La cause n'est pas établie.

La mission de GitHub Action Labs cumule les deux : elle est close, elle n'a pas de critères, et elle a tourné dans la TUI. Elle ne peut pas apparaître dans ces panneaux. La capture ci-dessous montre donc autre chose, en direct : **la mission qui a produit cet article**, inscrite au registre avec ses critères.

![Herdr App avec le layout tipunch-mission : à gauche l'équipe (pilote et exécutant), au centre la mission de cet article et sa décision PUBLISH en attente, à droite ses huit critères et le journal ; le terminal du pilote est masqué](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*La mission qui a produit cet article, en direct dans Herdr App 0.1.18. Colonne 01 — Équipe : le pilote et l'exécutant de l'article, marqué « Terminé ». Colonne 02 : le titre de la mission et la décision ouverte PUBLISH. Colonne 03 : les huit critères, tous en attente, puis le journal. Le terminal du pilote est masqué. Ce n'est pas la mission de GitHub Action Labs, close et donc absente des panneaux.*

![Détail de la colonne 02 : la mission de l'article et la décision attendue PUBLISH, « Publier l'article (push, PR, merge = mise en ligne) ? », avec sa recommandation](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-mission.png)

![Détail de la colonne 03 : les huit critères de réussite de la mission de l'article (AC1 à AC6, AC8, AC9), chacun en attente avec sa preuve attendue, puis le début du journal](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-validation.png)

*Les deux détails sont des recadrages de la même capture, sans autre retouche, pour que le texte des colonnes 02 et 03 reste lisible.*

---

## Calibrer mes interventions

Le poste a une cible : que mon temps actif sur une mission reste sous **20 %** de ce qu'il serait sans le workflow. C'est une cible de conception, pas un résultat. Je n'ai pas de mesure : `bin/aw attention summary` affiche `ratio n/a`, et la référence elle-même est une estimation, faute de chiffre de ma part.

Ce que j'ai, ce sont des interventions attestées. Sur cette mission, le 14 novembre, le pilote en a consigné six : un point d'état, D3, D4, la reprise après le redémarrage, D5, et la fusion. Il les a estimées à une minute chacune, deux pour la dernière. Ce sont des estimations du pilote, pas des minutes chronométrées.

### Une décision prise seul

Le redémarrage de 15 h 50 a tué le rejeu en cours. Herdr a restauré les volets de terminal, leurs étiquettes et les noms d'agents. Le pilote a ensuite relancé l'exécutant avec une consigne précise : refaire le rejeu complet, garder le rejeu partiel sous un nom `-interrupted.txt`, et ne supprimer que les deux conteneurs act arrêtés. Rien d'autre. De mon côté, la reprise a compté pour une intervention, relayée par la session d'installation ; la consigne, elle, vient du pilote, et les règles du poste lui permettent de renvoyer du travail au même exécutant sans me redemander. Le fichier `replay-review4-de6073b-interrupted.txt` est toujours dans les preuves de la mission.

### Un moment qui demandait mon jugement

Dans sa demande D4, le pilote recommandait de donner à Codex l'accès à Docker, pour que la cinquième revue lance act elle-même. Ma réponse a ajouté ce que la recommandation ne prévoyait pas : si Codex ne peut pas lancer Docker, l'exécutant produit les preuves dans l'environnement de test autorisé, Codex vérifie le diff et ces preuves, et on précise qui a exécuté chaque essai. Codex n'a finalement pas eu Docker, et c'est ce repli qui a servi. C'est pour ça que la revue 5 attribue chaque essai à son exécutant.
<!-- À CONFIRMER (Xavier) : pourquoi as-tu préféré ce protocole à l'accès Docker pour Codex ? -->

Même chose à la clôture. J'ai autorisé une fusion locale, sans remote ni push, avec cette phrase : « la fusion ne transforme pas les parcours non vérifiés en parcours validés ». Le verdict global de la mission reste `PARTIAL`, avec dix points ouverts.

### Une friction qui reste

Le relecteur n'a eu Docker ni en revue 4 ni en revue 5. Sur la revue 4, ça veut dire que Codex a établi le défaut par inspection et par un appel isolé, sans exécution act de bout en bout. La solution passe par une division du travail (l'exécutant exécute, le relecteur recoupe), pas par une preuve unique et complète. Et une limite reste écrite noir sur blanc : les validateurs lisent la sortie des jobs, des journaux délibérément forgés restent hors périmètre.

---

## Le rôle du vibecoding dans ce projet

Agent Mission Workflow est lui-même construit avec des agents : au 28 novembre 2026, 17 des 19 commits du dépôt portent la signature d'un modèle Claude. Le poste est fait de fichiers simples (registres TOML, artefacts Markdown, un script `bin/aw`, des mods Herdr App), justement pour qu'un agent redémarré, ou un autre agent, reprenne là où le précédent s'est arrêté.

Cet article suit le même chemin. Le pilote a choisi la mission et rassemblé les traces, un exécutant Claude Code a rédigé à partir de ces seules traces, et Codex relit avant que je décide de la publication. Ce que les agents ne font pas ici, comme dans GitHub Action Labs : décider d'une revue en plus, d'une fusion ou d'une publication.

---

## Alors, à quel moment ?

Une mission a besoin de moi quand elle touche une limite que j'ai écrite moi-même : une revue de plus que prévu, un périmètre à élargir, une fusion. Le reste, constat, recoupement, correction, preuve, peut avancer sans moi, à condition que tout soit dans des fichiers que le pilote sait relire.

Ce qui reste ouvert : la cible des 20 % n'est pas mesurée, et la mission racontée ici est close sur un verdict `PARTIAL`. Les prochains épisodes iront plus loin dans le poste.

Le code est ouvert, sous licence MIT : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow).
