---
title: "Agent Mission Workflow : à quel moment une mission a-t-elle vraiment besoin de moi ?"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Premier épisode de la série « Agent Mission Workflow » : deux echo qui validaient un lab à tort, ce qui a avancé sans moi, et les trois moments où la mission a vraiment eu besoin de moi."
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

## Deux echo qui validaient un lab

Le 14 novembre 2026, **Codex** rend sa quatrième revue sur une mission de **GitHub Action Labs**, mon environnement de formation local aux GitHub Actions. Verdict : `CHANGES_REQUESTED`. Un seul problème majeur, F1 :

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

Ce n'est pas moi qui ai trouvé le trou, ni moi qui l'ai vérifié en premier. Le pilote l'a recoupé dans le code, puis m'a posé une question avec une recommandation, une alternative et leurs conséquences. Ma part, c'était la décision.

Je vous donne la réponse tout de suite : sur cette mission, j'ai eu à décider à trois sortes de moments, et jamais pour trouver ou corriger le bug. La suite montre lesquels, et ce qui a avancé sans moi entre deux.

---

## Agent Mission Workflow en une minute

<!-- À CONFIRMER (Xavier) : une ou deux phrases sur ce qui était pénible avant (ce que tu répétais, ce que tu surveillais) ; aucune trace ne le dit -->

Agent Mission Workflow, c'est un dépôt de fichiers simples : deux registres en TOML (projets et missions), des artefacts Markdown par mission (brief, rapport, revue), un script `bin/aw` qui valide et résume, et des mods pour Herdr App. Quatre rôles s'y partagent le travail :

- **moi**, le propriétaire : le brief et les décisions réservées ;
- **le pilote**, une session **Claude Code** nommée `pilotage` : il tient le registre, écrit les briefs, dispatche, recoupe et me prépare les décisions ;
- **l'exécutant**, une autre session Claude Code, qui travaille dans le dépôt du projet ;
- **le relecteur**, **Codex**, réseau coupé, qui relit de façon contradictoire.

```text
moi ──── brief ────────────► pilote (Claude Code « pilotage »)
 ▲                             │  registres TOML, bin/aw
 │                             ├── brief ──► exécutant (Claude Code)
 │                             │                └─► commit + report.md
 │                             └── brief ──► relecteur (Codex, réseau coupé)
 │                                              └─► review-N.md
 └── ■ décision réservée ◄──── question, recommandation,
       (revue en plus,          alternative, conséquences
        périmètre, fusion)
```

Le ■ marque les portes humaines. Tout le reste circule par des fichiers. Le premier test du pilote l'a montré, le 14 novembre à 11 h 31 : une session `pilotage` toute neuve, sans aucun contexte de conversation, reçoit « Fais-moi le point ». Deux minutes plus tard, elle a retrouvé les missions actives, leurs dernières versions vérifiables, les prochaines actions et cinq décisions en attente, **à partir des seuls fichiers**.

---

## Ce qui avance sans moi

La mission s'appelle `2026-11-13-dynamic-workflows-labs` : trois nouveaux labs pour GitHub Action Labs, avec leurs validateurs, leurs preuves et une revue Codex. Parmi ses quinze critères d'acceptation, un seul compte pour la suite : AC12, qui dit comment la validation doit prouver ce qu'elle affirme. Les trois premières revues ont eu lieu le 13 novembre, avant que le pilote existe ; à partir de la revue 4, le 14, c'est lui qui a tout piloté.

### Un registre que le pilote relit

Le pilote ne devine rien. Il lit l'entrée du projet dans le registre. Voici celle de GitHub Action Labs, chemins anonymisés :

```toml
[[projects]]
id = "github-action-labs"
path = "<workspace>/github-action-labs"
missions_dir = "docs/missions"
family = "course"
max_reviews = 3                   # = 2 correction cycles; a 4th needs Xavier's explicit authorization
notes = [
  "Owner lab session: Compose project github-action-labs on 127.0.0.1:8380/8381, volume github-action-labs_home — never touch it from an agent.",
]
```

Deux lignes me servent tous les jours. `max_reviews = 3` dit combien de revues les agents peuvent enchaîner seuls, et qui lève la limite. La note interdit à tout agent de toucher à ma session de lab en cours. Je les ai écrites une fois ; je ne les répète plus dans chaque brief.

Le critère de vérification, lui, était déjà dans le dépôt : chaque lab livre son `tools/validate.py`, des contrôles statiques puis des scénarios rejoués avec **act**. Le pilote le reprend tel quel. Ce projet a été inscrit à la main ; ceux qui ont suivi sont passés par une commande d'embarquement, `project-init onboard`, qui aura son propre épisode.

### Un constat recoupé, une correction renvoyée

Le pilote n'a pas transmis F1 tel quel : il a relu `validate.py` et confirmé le trou à la ligne indiquée par Codex. Une fois ma réponse obtenue (j'y viens plus bas), il a écrit un brief de correction et l'a envoyé à **la même session d'exécutant**, reprise avec tout son contexte. L'envoi passe par Herdr, avec `herdr agent prompt`, et le registre garde la trace de l'envoi : l'étape porte `dispatched_at`, l'heure, et `dispatched_to`, l'agent et la session reprise.

La correction suit l'idée de Codex : ajouter un marqueur de plus dans les journaux ne changerait rien. Il faut casser l'assertion de référence du test d'intégration dans une copie fraîche, relancer act, et exiger que le job échoue **sur cette assertion-là**. Le commit de correction ajoute `check_integration_really_runs()`, construit autour de trois constantes :

```python
INTEGRATION_ASSERT = "    assert float(client.get(KEY)) == 212\n"
INTEGRATION_BROKEN = "    assert float(client.get(KEY)) == 213\n"
INTEGRATION_EVIDENCE = "assert 212.0 == 213"
```

Un `echo` peut imprimer « 1 passed ». Il ne peut pas faire échouer pytest sur `assert 212.0 == 213`.

### Un redémarrage absorbé

Puis l'ordinateur a redémarré, à 15 h 50, en plein rejeu. Herdr a restauré les volets de terminal, leurs étiquettes et les noms d'agents. La reprise m'a quand même coûté une intervention, consignée à 15 h 53 et relayée par la session d'installation. La consigne précise, elle, vient du pilote, sans nouvelle autorisation de ma part : refaire le rejeu complet, garder le rejeu partiel sous un nom `-interrupted.txt`, et ne supprimer que les deux conteneurs act arrêtés. Ce fichier interrompu est toujours dans les preuves de la mission.

L'exécutant a ensuite enchaîné trois essais de bout en bout avec act. **A**, la variante aux deux `echo` : le validateur la rejette, en expliquant que le test d'intégration n'est pas réellement exécuté. **B**, l'assertion cassée dans le lab : le job échoue sur `AssertionError: assert 212.0 == 213`, le validateur rejette. **C**, tout restauré : code 0. Avec la non-régression des revues précédentes, 31 cas sur 31 conformes.

### Une relecture indépendante

Pourquoi Codex en relecture ? Parce que ce n'est ni le modèle qui a écrit le code, ni celui qui pilote. Ses consignes lui demandent d'être contradictoire : ne pas croire le rapport de l'exécutant, et revérifier ce qui compte sur la version nommée. Il démarre avec l'accès réseau coupé (`network_access=false` dans ses arguments de lancement) et n'écrit que son fichier de revue.

Ce qui avance sans moi tient donc en cinq mécanismes :

- un registre qui porte les règles du projet, écrites une fois ;
- un critère de vérification que le dépôt fournit déjà ;
- un pilote qui recoupe chaque constat avant de le faire remonter ;
- des briefs envoyés à la même session, avec la trace de l'envoi dans le registre ;
- un relecteur indépendant, sans réseau, qui ne croit pas le rapport.

---

## Quand la mission a besoin de moi

### Une limite que j'ai écrite

Le plafond de trois revues était atteint après la revue 3. Chaque revue de plus est donc passée par moi : j'avais autorisé la quatrième, celle qui a trouvé F1. Pour la cinquième, le pilote m'a présenté sa demande sous une forme fixe, consignée telle quelle dans le registre des missions :

```toml
[[missions.decisions]]
id = "D4"
question = "Authorize a correction cycle for review-4 F1 plus a fifth Codex review of the fix (authorized budget 4/4 used)?"
recommendation = "Yes: F1 is a real AC12 hole […] Give the fifth reviewer Docker access so act runs end to end (review 4 could not)."
alternative = "No: accept 555a230 with F1 as a documented limitation in report.md and the README, then decide the merge."
consequences = "Yes: one executor turn + one review (~30-45 min agent time, ~1 min of Xavier, plus approving Docker access for the reviewer). No: lab 4 can be validated without running the integration test; AC12 stays failed."
evidence = "docs/missions/2026-11-13-dynamic-workflows-labs/review-4.md#findings"
```

Une question, une recommandation, une alternative, les conséquences de chaque option, et le chemin de la preuve. C'est le modèle le plus réutilisable du workflow : je peux décider sans rouvrir la revue, et je sais où regarder si je veux le faire. Ma réponse est ensuite recopiée mot pour mot dans le champ `status` de la décision et dans la mission.

### Une recommandation à corriger

Relisez la recommandation : donner à Codex l'accès à Docker, pour que la cinquième revue lance act elle-même. Elle ne disait pas quoi faire si cet accès n'aboutissait pas. Ma réponse a ajouté ce cas :

> « Si Codex ne peut pas lancer Docker, fais produire les preuves dans l’environnement de test autorisé et demande-lui de vérifier le diff et ces preuves. Précise qui a exécuté chaque essai et fais mettre report.md à jour par l’exécutant. La fusion reste à ma décision. »

Codex n'a finalement pas eu Docker, et c'est ce repli qui a servi. Il a vérifié le diff, les résultats statiques et les journaux archivés de l'exécutant, sans lancer act. Sa cinquième revue attribue chaque essai à l'exécutant Claude Code, horodatage UTC à l'appui, et conclut que le faux positif des deux `echo` est fermé.

Ici, je n'ai pas seulement ouvert une porte. J'ai complété un plan.

### Un périmètre ou une fusion

La même revue 5 a rendu `PASS_WITH_RESERVATIONS` et ouvert une réserve : le lab 3 avait le même trou dans son job sur runner, constaté à la lecture du code. C'était hors du périmètre que j'avais autorisé. Codex ne s'en est pas servi pour demander des changements ; il l'a signalé pour que je décide. J'ai autorisé un cycle ciblé sur ce point et deux constats mineurs, puis une sixième revue. Après la correction, 36 cas sur 36 conformes, et la revue 6 n'a rien trouvé de nouveau.

Restait la fusion. Je l'ai autorisée en local, sans remote ni push, avec cette phrase : « la fusion ne transforme pas les parcours non vérifiés en parcours validés ». Le verdict global de la mission reste `PARTIAL`, avec dix points ouverts. Intégrer le code et déclarer le travail validé sont deux décisions différentes, et je n'ai signé que la première.

---

## Revenir au terminal : ce que Herdr me montre

Le geste qui m'intéresse est simple : je reviens au terminal après une absence. Je veux retrouver la mission, lire son état, et savoir si une décision m'attend.

En novembre, la mission tournait dans **Herdr 0.9.1**, en mode TUI ; aujourd'hui, j'utilise **Herdr App 0.1.18**. Ce que je vois à l'écran vient de trois sources :

| Source | Ce qu'elle apporte |
| --- | --- |
| Herdr, nativement | des terminaux et des agents nommés, pilotés en ligne de commande ; des layouts JSON avec des blocs intégrés ; des mods JavaScript |
| Mon layout `tipunch-mission` | trois colonnes : équipe, mission, validation ; le bloc des décisions fixé **au-dessus** du terminal |
| Le code d'Agent Mission Workflow | les étiquettes des terminaux posées par `bin/aw herdr`, le fichier `.amw-herdr.json` publié depuis le registre, et quatre mods : `tp-brand` affiche un logo et un texte statiques, `tp-team` lit les étiquettes des terminaux, `tp-decision` et `tp-evidence` chargent `.amw-herdr.json` via `shared/amw.js` (et le journal, pour `tp-evidence` seulement) |

Un seul choix de mise en page répond à « une décision m'attend-elle ? ». Le bloc des décisions a une hauteur fixe et il est placé avant les onglets et le terminal :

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

Quand je reviens, la décision en attente est au-dessus de ce que fait l'agent, pas noyée dans son défilement.

La colonne de validation suit un chemin aussi direct. Le pilote écrit les critères dans le registre, par exemple celui-ci, tiré de la mission qui a produit cet article :

```toml
[[missions.criteria]]
id = "AC1"
label = "Article FR + EN, frontmatter conforme, épisode 1"
status = "pending"
evidence = "scripts/check-articles.py"
```

`bin/aw` les recopie dans `.amw-herdr.json`, et le mod `tp-evidence` les affiche avec ✓, ○ ou ×. Herdr ne sait rien de mes missions : tout ce qui est « mission » vient des fichiers du workflow.

Ces panneaux ont deux limites. Une mission close n'y apparaît jamais, et tant que le pilote n'a pas publié de critères, la colonne de validation n'affiche que son titre, le message « Aucun critère publié : … » et le journal s'il existe, sans aucune carte de critère. La mission de GitHub Action Labs est close et n'avait pas de critères ; la capture montre donc la mission de cet article, en direct. En la préparant, les colonnes de mission et de validation sont aussi restées figées plus de trente minutes après un changement de mission ; passer à un autre layout puis revenir les a débloquées, et la cause n'est pas établie.

![Herdr App avec le layout tipunch-mission : à gauche l'équipe (pilote et exécutant), au centre la mission de cet article et sa décision PUBLISH en attente, à droite ses huit critères et le journal ; le terminal du pilote est masqué](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*La mission qui a produit cet article, dans Herdr App 0.1.18 : la décision de publication attend au-dessus du terminal du pilote, masqué ici.*

![Détail de la colonne 02 : la mission de l'article et la décision attendue PUBLISH, « Publier l'article (push, PR, merge = mise en ligne) ? », avec sa recommandation](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-mission.png)

---

## Calibrer, sans prétendre mesurer

Agent Mission Workflow a une cible de conception : que mon temps actif sur une mission reste sous **20 %** de ce qu'il serait sans lui. Je n'ai pas de mesure pour la vérifier : `bin/aw attention summary` affiche `ratio n/a`.

Ce que j'ai, ce sont des interventions consignées. Sur cette mission, le 14 novembre, le pilote en a noté six : un point d'état, l'autorisation de la revue 4, celle de la revue 5, la reprise après le redémarrage (relayée par la session d'installation), le cycle sur le lab 3, et la fusion. Il les a estimées à une minute chacune, deux pour la fusion ; ce sont ses estimations, je ne les ai pas chronométrées.

Une friction reste : le relecteur n'a eu Docker ni en revue 4 ni en revue 5, donc l'exécution de bout en bout reposait sur l'exécutant, et la relecture sur ses preuves. Et les validateurs lisent la sortie des jobs : des journaux délibérément forgés restent hors de leur portée, et la mission l'écrit noir sur blanc.

---

## Le rôle du vibecoding dans ce projet

Agent Mission Workflow est lui-même construit avec des agents : au 28 novembre 2026, 17 des 19 commits du dépôt portent la signature d'un modèle Claude. Il est fait de fichiers simples justement pour qu'un agent redémarré, ou un autre agent, reprenne là où le précédent s'est arrêté.

Cet article suit le même chemin. Le pilote a choisi la mission et rassemblé les traces, un exécutant Claude Code a rédigé à partir de ces seules traces, et Codex relit avant que je décide de la publication. Ce que les agents ne font pas ici, comme dans GitHub Action Labs : décider d'une revue en plus, d'une fusion ou d'une publication.

---

## Alors, à quel moment ?

Sur cette mission, j'ai eu à décider à trois sortes de moments :

- quand une limite que j'avais écrite était atteinte : une revue de plus que prévu ;
- quand la recommandation du pilote ne couvrait pas tous les cas : le repli si Codex n'avait pas Docker ;
- quand il fallait décider d'un périmètre ou d'une fusion : le lab 3, puis l'intégration locale sur un verdict `PARTIAL`.

Le reste, constat, recoupement, correction et preuve, a avancé sans décision de ma part, parce que tout était dans des fichiers que le pilote sait relire. Ces trois sortes de moments sont des décisions, pas mes seules interventions : la reprise après le redémarrage m'a demandé une minute, même si la consigne envoyée à l'exécutant venait du pilote.

Ce qui reste ouvert : la cible des 20 % n'est pas mesurée, et la mission racontée ici est close sur un verdict `PARTIAL`. Les deux prochains épisodes sont plus concrets : embarquer un dépôt existant avec `project-init`, puis reproduire le layout Herdr App de cet article.

Le code est ouvert, sous licence MIT : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). Si vous faites travailler plusieurs agents sur un même dépôt, je suis curieux de voir où vous placez vos propres portes : écrivez-moi, on compare nos installations.
