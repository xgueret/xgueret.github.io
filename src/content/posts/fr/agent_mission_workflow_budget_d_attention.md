---
title: "Agents de code : et si le goulot d'étranglement, c'était mon attention ?"
date: "2026-12-04"
author: "Xavier GUERET"
description: "Épisode 2 : où part mon attention quand des agents codent sur plusieurs projets, ce qu'Agent Mission Workflow en reprend, ce que je ne sais pas encore mesurer."
tags:
  - "claude-code"
  - "Codex"
  - "Herdr"
  - "ia"
  - "Open Source"
categories:
  - "Intelligence Artificielle"
  - "DevOps"
  - "vibecoding"
image: "/images/posts/agent_mission_workflow_budget_d_attention.png"
imageAlt: "Illustration : plusieurs projets en cours autour d'un poste de travail, et une seule file de décisions qui remonte jusqu'à la personne"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 2
---
*Épisode 2 de la série **« Agent Mission Workflow »** — ce que coûte, en attention, de faire travailler des agents sur plusieurs projets, et ce que j'essaie d'y faire.*

Des agents de code peuvent travailler en parallèle sur plusieurs projets. Moi, je ne peux regarder qu'une chose à la fois.

Quand j'ai installé mon poste de pilotage, le 14 novembre 2026, son premier commit contenait déjà une règle : mon temps actif sur une mission doit rester sous 20 % de ce qu'il serait sans le workflow. Je faisais déjà travailler Claude Code avec une relecture par Codex depuis le 10 novembre ; ce qui a changé ce jour-là, c'est qu'un agent pilote s'est mis à cadrer et distribuer les missions, et que cette limite est devenue une contrainte écrite. <!-- À CONFIRMER (Xavier) : as-tu fixé toi-même cette règle des 20 %, et pourquoi 20 % ? -->

Trois semaines plus tard, au 4 décembre 2026, le registre compte 12 projets, 82 missions, dont 74 depuis l'installation du pilote, et 142 décisions enregistrées. La règle a façonné l'outil. Je ne sais toujours pas si elle est tenue : je n'ai qu'une seule mesure de référence.

La question de cet épisode : quand des agents travaillent en parallèle sur plusieurs projets, où part mon attention, et quelle part un workflow peut-il en reprendre sans que je perde la main ? Je la traite comme une hypothèse, pas comme un résultat. Pour ce qu'est Agent Mission Workflow (AMW) et ses rôles, l'[épisode 1](/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/) suffit.

## Où part mon attention

Quand un agent produit du code, mon travail ne disparaît pas, il change de forme. Je le découpe en cinq coûts.

- **Cadrer.** Dire ce que je veux assez précisément pour qu'un agent puisse le faire, et savoir à quoi je reconnaîtrai que c'est fait.
- **Surveiller.** Savoir qui travaille sur quoi, qui est bloqué, qui attend une réponse.
- **Être interrompu.** Chaque question d'un agent me fait quitter ce que je faisais, et revenir ensuite coûte aussi.
- **Vérifier.** Relire, tester, regarder le résultat sur un téléphone.
- **Décider.** Fusionner ou pas, publier ou pas, changer de périmètre ou pas.

<!-- À CONFIRMER (Xavier) : une ou deux situations réelles d'avant AMW (surveiller les terminaux, copier des prompts d'un terminal à l'autre, perdre le fil de qui fait quoi), avec tes mots. -->

Je ne suis pas le seul à le formuler ainsi. Simon Willison, qui fait tourner plusieurs agents en parallèle, écrit que [« the natural bottleneck on all of this is how fast I can review the results »](https://simonwillison.net/2025/Oct/5/parallel-coding-agents/) : le goulot, c'est la vitesse à laquelle il relit. Kief Morris, sur le site de Martin Fowler, décrit des humains qui inspectent chaque sortie et qui [« become a bottleneck »](https://www.martinfowler.com/articles/exploring-gen-ai/humans-and-agents.html), parce que les agents produisent plus vite qu'on ne peut relire ; il propose de se placer *sur* la boucle plutôt que *dans* la boucle, en entretenant ce qui l'encadre : les spécifications, les vérifications, le workflow.

L'autre face, c'est la qualité de l'attention. Dans une étude récente (une prépublication, avec 12 puis 36 participants), Dissanayake et ses co-auteurs observent que les participants [« were often highly confident while missing silent defects »](https://arxiv.org/abs/2610.27801) : sûrs d'eux, ils passaient à côté de défauts silencieux. Et Parasuraman et Manzey montrent, dans une [revue de 2010](https://pubmed.ncbi.nlm.nih.gov/21077562/), que la complaisance envers l'automatisation touche aussi les experts, et ne se corrige pas par la formation ou les consignes. Bainbridge le rappelait dès 1983 dans [« Ironies of Automation »](https://doi.org/10.1016/0005-1098(83)90046-8) : même très motivé, un humain ne garde pas une attention efficace plus d'environ une demi-heure sur une source où il ne se passe presque rien.

Économiser mon attention ne suffit donc pas. Il faut aussi la placer au bon endroit.

Ce qu'un workflow peut reprendre : surveiller, router les messages, relire le contexte, retrouver l'état de chaque mission. Ce que je garde exprès : les décisions de périmètre, les fusions, les publications, et le goût, ce qui fait qu'un écran me plaît ou non. AMW l'écrit noir sur blanc : ces décisions me sont réservées, et le pilote ne doit jamais me demander de copier un rapport, de transmettre un prompt ou de lire un journal en entier. Le reste de l'article décrit comment cette séparation tient, et où elle fuit.

---

## D'autres y travaillent aussi

Avant d'aller plus loin, j'ai regardé ce qui existe. AMW s'appuie sur [Herdr](https://herdr.dev), un gestionnaire de terminaux pour agents de code, et plusieurs projets construits sur Herdr visent le même but que moi : ne me solliciter que pour ce qui a besoin de moi.

- [herdr-orchestrate](https://github.com/alexhooi/herdr-orchestrate) promet d'être sollicité deux fois : pour une décision que vous seul pouvez prendre, et quand c'est fini.
- [herdr-orchestrator](https://github.com/maulik13/herdr-orchestrator), de maulik13, fait arriver ce qui demande l'humain sous forme de carte plutôt que d'interruption dans la conversation.
- [coordinator](https://github.com/petekp/coordinator) regroupe ses questions par lots de cinq au plus, chacune avec une recommandation.
- [herdr-radar](https://github.com/hhdebb/herdr-radar) ne fait qu'une chose : montrer qui vous attend.
- Herdr lui-même affiche si chaque agent travaille, attend ou est bloqué.

Que plusieurs personnes arrivent au même endroit sans se concerter, c'est un indice que le problème de l'attention est réel. Ça ne prouve pas que c'est le principal.

Le multiprojet n'est pas propre à AMW non plus : [agtx](https://github.com/fynnfluegge/agtx) a un tableau de bord multiprojet, maulik13 un seul tableau pour tous les dépôts, et d'autres outils documentent la même idée.

| Outil | Plusieurs projets | Relecture indépendante | Décisions humaines | Attention |
|---|---|---|---|---|
| coordinator (Herdr) | en partie : un coordinateur par domaine | en partie : relecteur séparé non documenté | documenté : questions par lots, avec recommandation | documenté : questions groupées |
| herdr-orchestrate (Herdr) | non documenté | documenté : relecture croisée entre modèles | documenté : l'orchestrateur fusionne lui-même | documenté : deux sollicitations |
| herdr-orchestrator de maulik13 (Herdr) | documenté : un tableau pour tous les dépôts | documenté : relecture adversariale | documenté : cartes d'approbation, ne fusionne jamais | documenté : des cartes, pas d'interruptions |
| agtx (tmux) | documenté : tableau multiprojet | documenté : Codex en relecture | documenté : mode sans automatisation | non documenté |
| AMW | 12 projets, un registre | un autre modèle, plafond par mission | décisions réservées, une approbation par action | journal d'attention, estimé |

*README lus le 4 décembre 2026, outils non testés. « Non documenté » veut dire que le README n'en parle pas, pas que la fonction n'existe pas.*

Ce tableau n'est pas un banc d'essai : je n'ai lu que les README, et l'auteur de maulik13 précise lui-même que sa boucle complète n'a pas encore tourné avec de vrais agents. Ce qui place AMW, d'après ces lectures : un pilote qui cadre chaque mission, un relecteur d'un autre modèle avec un nombre de relectures plafonné par mission, des approbations qui couvrent une seule action, et un journal de mon attention. Ces deux derniers points ne sont documentés dans aucun des README lus.

---

## Ce que je n'ai pas construit

AMW s'est donné une règle, écrite le 4 décembre après avoir été appliquée sans être écrite : d'abord le natif, ensuite l'extension, construire en dernier. Face à un besoin, le pilote cherche si Herdr, Claude Code ou Codex le couvrent déjà, vérifie que ça marche dans la version installée, le réutilise, l'adapte légèrement si besoin, et ne construit que ce qui manque.

| Besoin | Fourni nativement par | Ce qu'AMW ou mes skills ajoutent |
|---|---|---|
| Terminaux persistants, onglets, état des agents (au travail, en attente, bloqué) | Herdr | une règle d'étiquettes : rôle, projet, sujet ; aucun envoi à un agent qui n'est pas disponible |
| Fenêtre, mises en page, palette de commandes, notifications | Herdr App | une mise en page et dix petits modules qui lisent les fichiers d'AMW |
| Sous-agents, modes de permission, sessions | Claude Code | la règle de déléguer le travail mécanique à des modèles moins chers, et de lister ces délégations dans le rapport |
| Bac à sable, nouvelle conversation à chaque relecture | Codex | des scripts pré-approuvés pour lancer les tests sans réseau et signaler le pilote |
| Registres, journaux, plafonds de relecture, décisions | — | `bin/aw`, un script Python sans dépendance |
| Rôles, décisions réservées, validation sur aperçu | — | les conventions d'AMW, dans `CLAUDE.md` et `AGENTS.md` |
| Créer, auditer, inscrire un projet | — | mon skill personnel `/project-init` |

Un exemple de ce partage : la fonction `/advisor` de Claude Code. D'après [sa documentation](https://code.claude.com/docs/en/advisor.md), elle permet à Claude de consulter un second modèle, généralement plus puissant, à des moments clés d'une tâche ; ce second modèle reçoit toute la conversation et renvoie des conseils. C'est Claude qui décide quand l'appeler, et la fonction est encore expérimentale. Je n'ai rien construit autour : j'ai seulement demandé à mon pilote de la consulter avant de me remonter une mission qu'il n'arrive pas à cadrer. C'est un réglage personnel, pas une fonction d'AMW. <!-- À CONFIRMER (Xavier) : formulation des remerciements --> Merci à [Jean-Noé Kollo](https://www.linkedin.com/in/jnkollo/) de me l'avoir fait découvrir.

Sur le chantier qui a refait la fenêtre de pilotage, ce principe a évité sept familles de développements : une palette de commandes, un écran de réglages, un service de notifications, un explorateur de fichiers et de différences, un rendu Markdown, une base de métriques, un stockage d'état pour l'interface. Aucune dépendance n'a été ajoutée.

Le prix, c'est de dépendre d'outils qui bougent vite. Une fonction de surveillance de dossier a été abandonnée parce qu'elle restait bloquée au rechargement ; les badges d'application n'existent pas sous Linux ; les versions de Claude Code, Codex et Herdr sont notées et revérifiées avant de s'appuyer sur une fonction.

---

## Une mission, vue depuis mon attention

Le cycle d'une mission tient en quelques étapes. Je donne une intention, parfois en quelques mots. Le pilote la challenge, puis écrit les critères de réussite, chacun avec sa façon d'être vérifié, les hypothèses, les limites et un nombre maximal de relectures. Un exécutant, une autre session Claude Code, fait le travail avec la méthode qu'il veut. Codex relit. Le pilote me remonte ce qui est à décider, et rien d'autre.

Deux missions réelles, même workflow, coûts différents :

- **Un lexique pour Soufrière 1976**, le site de médiation sur la crise volcanique de 1976 en Guadeloupe ([site](https://soufriere76.tipunchlabs.fr/)) : un glossaire sourcé en français, anglais et espagnol. Trois étapes dans un dossier de travail séparé, sept décisions auxquelles j'ai surtout répondu « je suis ta recommandation », trois relectures Codex de trois à cinq minutes chacune, quatre critères sur quatre validés. J'ai testé l'aperçu puis fusionné. Le pilote a noté 15 minutes de mon attention, estimées par lui ; le plus gros poste, 10 minutes, c'est mon propre test de l'aperçu.
- **La nouvelle page d'accueil de [Contes Créoles](https://contes-creoles.tipunchlabs.fr/)**, mes contes animés et bilingues : huit décisions, cinq révisions après mes passages sur l'aperçu, cinq relectures (j'ai relevé le plafond moi-même), 27 critères sur 27. Le pilote a noté 30 minutes estimées, dont la moitié en cadrage : captures d'écran, maquettes, ajouts.

La différence, c'est le goût visuel. Le workflow le transporte, il ne le supprime pas.

Et il y a une ironie que je ne veux pas cacher. Sur une autre mission Soufrière, l'optimisation pour mobile, j'ai renoncé aux mesures sur téléphone pour livrer : « je ne souhaite pas refaire des tests ». Trois critères sont restés non vérifiés, par mon choix. Un budget d'attention pousse aussi à échanger de la vérification contre du temps. <!-- À CONFIRMER (Xavier) : d'accord pour citer cet exemple comme « mon budget m'a poussé à sauter une vérification » ? -->

Une décision m'arrive sous cette forme (exemple simplifié) :

```text
Question        Fusionner la nouvelle page d'accueil ?
Recommandation  Oui, après ton test de l'aperçu sur téléphone.
Alternative     Attendre la relecture des textes en créole.
Conséquences    Oui : en ligne ce soir, textes provisoires. Attendre : un jour de plus.
Preuves         rapport de l'exécutant, relecture Codex, lien de l'aperçu
```

C'est le format que je réutiliserais n'importe où : une question, une recommandation, une seule alternative concrète, ce que chaque option change, et où vérifier.

Ce format a un revers. La plupart de mes réponses sont des approbations courtes. Le registre n'a aucun champ qui dise si j'ai suivi la recommandation ; en lisant les textes, 18 des 74 décisions qui portent une recommandation la citent explicitement comme suivie, et j'ai retrouvé au moins six cas où j'ai changé la réponse : un périmètre revu après un aperçu, une entrée de menu redessinée, un article réorienté, un état corrigé en direct, les tests sur téléphone abandonnés. Deux lectures sont possibles : les décisions arrivent bien préparées, ou c'est la complaisance dont parlent Parasuraman et Manzey, qui touche aussi les experts. Ce que je garde contre ce risque : je teste moi-même l'aperçu avant chaque fusion, et une relecture favorable ne vaut jamais autorisation de fusionner. <!-- À CONFIRMER (Xavier) : quand tu réponds « je suis ta recommandation », est-ce de la confiance dans des décisions préparées, de la fatigue, ou les deux ? -->

Le relecteur, lui, ne croit pas le rapport de l'exécutant : il refait les vérifications sur la version exacte, sans réseau. Sur les 117 verdicts que j'ai pu lire, 55 demandaient des corrections ; ça dit à quel point la relecture est exigeante, pas que le code était mauvais. Le plafond de relectures est réel : il n'a été dépassé que sur ma décision.

---

## Plusieurs projets, ce n'est pas plusieurs agents

On confond facilement trois niveaux.

```text
portefeuille   12 projets · un registre · une fenêtre
   │           sites, applications, formation, vidéo, AMW lui-même
   ▼
missions       en parallèle, chacune dans son dossier de travail (worktree)
   │           un exécutant par mission, un relecteur d'un autre modèle
   ▼
sous-agents    à l'intérieur d'une session d'exécutant
               travail mécanique délégué à un modèle moins cher
```

Le troisième niveau est natif dans Claude Code. Le deuxième, c'est l'orchestration que font aussi les outils cités plus haut. Le premier, c'est mon problème à moi : faire avancer un portefeuille de projets qui n'ont rien en commun, depuis un seul endroit.

Les mécanismes qui le permettent sont simples :

- **Le contexte de chaque projet reste dans le projet.** L'exécutant démarre dans le dossier du projet, avec ses propres `CLAUDE.md` et `AGENTS.md` ; un projet peut garder son propre document de workflow.
- **L'isolation passe par les worktrees.** Deux missions ne tournent en parallèle que si leurs fichiers ne se touchent pas.
- **Un onglet par agent**, avec une étiquette qui dit qui travaille sur quoi : « EXÉCUTION — contes-creole · fauteuil veillée ».
- **Des étapes avec leurs dépendances**, et des états pour les missions et les étapes, vérifiés par un script.
- **Un agent bloqué remonte au pilote**, qui me pose la question ; il ne répond jamais lui-même à une demande de permission ou de confiance.
- **Les décisions en attente de tous les projets** sont réunies au même endroit.

Le 3 décembre, le pilote a noté de mon attention sur six projets différents dans la même journée ; trois ou quatre les jours ordinaires. Les contes créoles en font partie, comme on l'a vu plus haut.

Où part cette attention, à l'échelle du portefeuille ? Le journal, tenu par le pilote, classe ses entrées par type : décisions 221 minutes, relectures 130, cadrage 123, échanges 69, corrections à la main 39, installation 16. Ce sont des estimations écrites par le pilote, un agent Claude, pas des temps que j'ai mesurés. Elles ne prouvent rien sur le total ; elles montrent seulement où l'attention se concentre : d'abord sur les décisions.

Un projet existant peut entrer dans ce portefeuille sans être réécrit. Mon skill personnel `/project-init`, qui n'est pas publié, sait créer un projet, l'auditer, le mettre à niveau, le corriger, l'inscrire auprès du pilote (`onboard`) et lister les projets inscrits. L'inscription lit le dépôt et les registres du pilote, vérifie qu'un dossier de missions existe, puis n'écrit que dans les registres du pilote, en ajout seulement : elle ne réécrit ni les instructions ni l'historique du projet, ne pousse rien et ne prend aucune décision. Ce blog existait bien avant AMW ; il est entré au registre le 20 novembre et sa première mission a tourné le jour même. [CKAD Dojo](https://github.com/TiPunchLabs/ckad-dojo) est un cas antérieur : un workflow Claude Code puis Codex via Herdr, documenté et fusionné dans le dépôt le 12 novembre, deux jours avant le poste de pilotage, sans être inscrit au registre.
<!-- Variante A (si D1-CKAD = inscrire) : « CKAD Dojo, construit avant AMW, est entré au registre le <date> via `/project-init onboard` : il garde ses conventions et reçoit un dossier `docs/missions/`… » -->
L'inscription demande quand même des ajustements : un projet peut garder ses propres règles de relecture, et le pas-à-pas fera l'objet d'un autre épisode.

---

## Un écran qui montre ce qui m'attend

Plutôt que d'écrire une interface, j'ai personnalisé Herdr App, l'application de bureau de Herdr : c'est la règle du natif d'abord, appliquée à l'écran. La mise en page actuelle est celle par défaut depuis le 4 décembre seulement ; je n'ai donc pas de recul d'usage à revendiquer.

Elle sert à une chose : savoir ce qui m'attend sans surveiller chaque session. En haut, un compteur `ATTENTION · N` ; un clic ouvre un centre d'attention où chaque décision est complète, avec sa question, sa recommandation, son alternative, ses conséquences et ses preuves. Une notification apparaît une fois par nouvelle décision ou nouveau blocage. À gauche, les missions ouvertes ; à droite, les critères de réussite de la mission choisie.

![Herdr App avec la mise en page d'AMW pendant la rédaction de cet article : compteur ATTENTION · 4 en haut, la mission de l'article et ses quatre décisions en attente à gauche, ses critères de réussite à droite ; le terminal du pilote et les détails privés sont masqués](/images/posts/agent_mission_workflow_budget_d_attention-herdr.png)

*La mission de cet article le 4 décembre 2026, avec ses décisions en attente. Le terminal du pilote et les détails privés sont masqués.*

L'épisode 1 montrait l'ancienne mise en page, où seule la mission suivie remontait sa décision ; aujourd'hui, toutes les missions ouvertes alimentent le même compteur.

---

## Quand AMW fait évoluer AMW

La boucle est toujours la même : je m'en sers, quelque chose me gêne, ça devient une mission, un exécutant la fait, Codex relit, je décide, et je m'en sers de nouveau.

L'exemple le plus net tient en une matinée, le 2 décembre. J'ai remarqué que le rapport d'un exécutant attendait sans que personne ne l'ait traité ; d'où une règle : les exécutants signalent eux-mêmes au pilote qu'ils ont fini. Quand Codex a voulu envoyer ce signal, il a échoué dans son bac à sable et a demandé une autorisation que personne ne peut donner à ma place. Le pilote a cadré une mission AMW, je l'ai autorisée en une phrase, Codex a relu deux fois, et j'ai fusionné. Le pilote a noté environ deux minutes de mon attention, estimées : un relais humain supprimé, la porte gardée.

Un autre exemple a lancé un chantier plus long. Sur une capture d'écran, j'ai vu que le panneau d'attention cachait des attentes réelles : une demande de confiance de Codex, des questions posées dans la conversation du pilote. Son diagnostic : le panneau ne peut pas être plus vrai que le registre. Un outil d'attention qui mentait sur l'attention. C'est ce qui a mené à la mise en page de la section précédente.

Le pilote lui-même a été corrigé ainsi. Pour une demande d'un alias d'une ligne, il avait produit bien plus que nécessaire ; je lui ai rappelé que mon objection portait sur « ce qui avait été produit pour simplement mettre en place un alias », et la règle est devenue : le pilote cadre, un exécutant fait, toujours, et la proportionnalité s'applique au livrable, pas au workflow. Même l'inscription des projets dans `/project-init` a été construite comme une mission AMW, avec quatre cycles de relecture.

Au 4 décembre, le dépôt compte 92 commits, et tous les commits hors fusion portent la signature d'un modèle Claude ; ses 18 pull requests ont été fusionnées sur ma décision. Ce n'est pas un système qui s'améliore tout seul : chaque évolution passe par moi.

Cet article suit le même chemin : un pilote, un exécutant qui rédige, un second agent dédié à la ligne éditoriale, Codex en relecture. La leçon de l'épisode 1 tient toujours : son premier jet était « trop technique, trop détaillé », et la direction éditoriale est restée la mienne.

---

## Mesurer plutôt que promettre

Ce qui existe : un journal d'attention de 315 entrées, environ 600 minutes, toutes estimées par le pilote ; le compte des relectures et de leurs verdicts ; les décisions ; un panneau de statistiques qui calcule ce qu'il peut et affiche la liste de ce qu'il ne peut pas calculer.

Ce qui manque : une mesure de référence (je n'en ai qu'une, pour une seule mission), des durées de mission (le registre n'a pas d'horodatage de début et de fin), le coût et les tokens (aucun journal). Un protocole pour mesurer mon attention réelle est écrit ; il n'a jamais été lancé.

Pourquoi j'y tiens : en 2025, une étude du METR sur 16 développeurs expérimentés a trouvé qu'ils mettaient [19 % de temps en plus](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) avec l'IA, alors qu'ils pensaient avoir gagné 20 %. Le METR précise depuis que ce résultat est dépassé : il pense que les développeurs sont sans doute plus rapides aujourd'hui, mais juge ses nouvelles données trop biaisées pour le chiffrer ([« very weak evidence »](https://metr.org/blog/2026-02-24-uplift-update/)). Ce que j'en retiens : l'impression de vitesse et la vitesse mesurée peuvent diverger. Je ne me fie donc pas à mon impression d'être sous les 20 %.

Comparer proprement Claude Code et Codex utilisés directement, et à travers AMW, demanderait des références par type de mission. C'est une intention, pas un résultat.

Les limites, en une liste :

- **Cadrage et capacités** : une animation pour les contes a été arrêtée et archivée sans être livrée ; le résultat bougeait, mais ce n'était pas de l'animation. <!-- À CONFIRMER (Xavier) : d'accord pour citer cet échec et le conte annulé ? -->
- **Abandons** : un conte a été annulé le jour même de son lancement, sur ma décision.
- **« Terminé » n'est pas « livré »** : dans mon propre registre, des missions archivées ou annulées portent le statut « terminé ».
- **Fiabilité des relectures** : Codex travaille sans réseau, parfois sans Docker ; sept relectures ont été confiées à une session Claude de secours, toutes sur ma demande.
- **Coût** : tokens et argent ne sont pas mesurés.
- **Contexte et coordination** : un exécutant garde sa session jusqu'à la fin de la mission, et le registre doit rester à jour pour que l'écran dise vrai.
- **Dépendance** : aux outils, et à leur vitesse d'évolution.
- **Recul** : trois semaines d'historique.

---

## Alors, mon attention est-elle le goulot ?

Dans ma pratique, l'attention n'a pas disparu : elle est passée de la surveillance et du routage à la décision et à la vérification. Les décisions sont le plus gros poste noté, selon les estimations du pilote. L'hypothèse tient comme contrainte de conception ; elle n'est pas démontrée comme mesure. Ce qui me ferait changer d'avis : une mesure de référence qui montre plus de 20 %, ou des défauts arrivés en production que j'aurais dû voir. <!-- À CONFIRMER (Xavier) : ta propre réponse à la question du titre, aujourd'hui. -->

Ce qui me semble transposable, avec ou sans ces outils :

- **Mettre l'état dans des fichiers**, pour qu'un agent redémarré, ou vous-même, sache où on en est.
- **Écrire la liste des décisions qu'on se réserve**, et s'y tenir.
- **Exiger qu'une question arrive avec une recommandation et une seule alternative.**
- **Faire relire par un autre modèle**, avec un nombre de relectures plafonné.
- **Noter ses propres interventions**, même estimées : c'est le seul moyen de voir où part son temps.
- **Vérifier que l'écran qui dit « rien en attente » est alimenté par la vérité.**

Le code est ouvert : [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). Pour reprendre les mots de Kief Morris, j'essaie de me placer *sur* la boucle plutôt que dedans. Si vous faites travailler des agents sur plusieurs projets, je suis curieux de savoir où vous placez votre attention : écrivez-moi, on compare nos installations.
