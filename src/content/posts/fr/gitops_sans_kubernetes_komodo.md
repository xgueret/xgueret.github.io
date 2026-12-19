---
title: "Faire du GitOps sans Kubernetes : mon retour d'expérience avec Komodo dans mon homelab"
date: "2026-12-18"
author: "Xavier GUERET"
description: "Komodo déploie une application de mon homelab depuis un dépôt Git, avec Docker Compose et sans Kubernetes. Je confronte cette installation réelle aux quatre principes OpenGitOps : ce qui est respecté, ce qui ne l'est qu'en partie, et ce que la boucle ne voit pas."
tags:
  - "GitOps"
  - "Komodo"
  - "Docker"
  - "HomeLab"
  - "GitLab-CI"
  - "Renovate"
categories:
  - "DevOps"
  - "Projets Personnels"
  - "vibecoding"
image: "/images/posts/gitops_sans_kubernetes_komodo.png"
imageAlt: "Illustration : à gauche, l'historique d'un dépôt Git et un fichier ; à droite, un hôte Docker avec quatre conteneurs ; une flèche verte part de l'hôte vers le dépôt, le pull ; en bas, une ligne en pointillés repart de l'hôte vers le dépôt et s'interrompt sur une croix"
draft: false
toc: true
---
Dans mon homelab, une machine virtuelle fait tourner mes conteneurs Docker. Je voulais les gérer avec une approche GitOps, sans monter un cluster Kubernetes pour autant. J'ai donc mis en place [Komodo](https://komo.do/), un outil open source qui déploie et surveille des conteneurs Docker. Il déploie mon application [kandidat](/blog/kandidat/) à partir d'un fichier Docker Compose rangé dans un dépôt Git.

Reste à savoir si ce que j'ai construit mérite vraiment le nom de GitOps. Pour y répondre, je décris l'installation et un déploiement réel, puis je les confronte aux quatre principes d'[OpenGitOps](https://opengitops.dev/). Sur les quatre, un est respecté, deux le sont en partie et le dernier ne l'est pas.

## GitOps : les quatre principes

Le projet [OpenGitOps](https://opengitops.dev/), hébergé par la CNCF, définit le GitOps par quatre principes ([version 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md)) :

1. **Déclaratif** : on décrit l'état voulu du système, pas les étapes pour y arriver.
2. **Versionné et immuable** : cet état voulu est stocké avec tout son historique, sans pouvoir être réécrit.
3. **Tiré automatiquement** : un agent va chercher lui-même cet état voulu à la source.
4. **Réconcilié en continu** : l'agent surveille ce qui tourne réellement et le ramène à l'état voulu quand il s'en écarte.

Le [glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md) ajoute deux exigences qui comptent pour la suite : le contenu de Git doit **suffire à recréer le système**, et l'agent doit réagir **à toute divergence**, qu'elle vienne d'un nouveau commit ou d'une modification faite à côté.

Aucun principe ne parle de Kubernetes. [Argo CD](https://argo-cd.readthedocs.io/) et [Flux](https://fluxcd.io/) en sont les outils les plus connus, mais rien n'empêche d'appliquer ces principes à Docker Compose. Dans mon homelab, le GitOps côtoie d'autres formes d'automatisation, qu'il vaut mieux distinguer :

| Notion | Chez moi |
|---|---|
| Infrastructure as Code | **Terraform** : VM, projet GitLab |
| Configuration as Code | **Ansible** : l'hôte, Komodo lui-même |
| CI | build de l'image de l'application |
| CD poussé | l'ancien déploiement par Ansible |
| GitOps tiré | Komodo, pour kandidat |

## L'installation dans mon homelab

Komodo répond à mon besoin : il sait déployer un projet Docker Compose à partir d'un dépôt Git, et le redéployer quand ce dépôt change. Je ne l'ai pas comparé à d'autres solutions avant de l'adopter ; cet article fait, après coup, l'évaluation que je n'avais pas faite.

Komodo tourne sur cette même machine virtuelle, sous forme de trois conteneurs : **Komodo Core** (l'interface web et l'ordonnanceur), sa base **MongoDB**, et **Komodo Periphery**, l'agent qui lance les commandes Docker. Komodo lui-même est installé par un rôle **Ansible** que je lance à la main, et le dépôt Git est créé par **Terraform**.

<figure class="tp-diagram">
<svg viewBox="0 0 340 600" role="img" aria-labelledby="fig1-title fig1-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig1-title">Architecture : de la CI de l'application aux conteneurs</title>
<desc id="fig1-desc">De haut en bas. La CI de l'application construit l'image puis ouvre et fusionne une merge request sur le dépôt homelab-gitops, qui contient un compose.yaml par application. Sur l'hôte Docker, Komodo Core, avec sa base MongoDB, lit ce dépôt toutes les dix minutes par une procédure planifiée : la flèche va de Komodo vers Git, c'est un pull. Komodo Core confie le déploiement à Komodo Periphery, qui lance docker compose up -d. Les conteneurs de l'application et de sa base de données en résultent. En bas, hors de la boucle et lancés à la main : Terraform crée le projet GitLab et le jeton de lecture, Ansible déploie Komodo lui-même.</desc>
<defs><marker id="fig1-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker><marker id="fig1-arrow-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor" class="tp-acc"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="320" height="56" rx="6"/>
<rect x="10" y="100" width="320" height="56" rx="6" class="tp-acc"/>
<rect x="4" y="200" width="332" height="300" rx="10" stroke-dasharray="5 4" class="tp-dim"/>
<rect x="20" y="234" width="300" height="56" rx="6"/>
<rect x="20" y="324" width="300" height="56" rx="6"/>
<rect x="20" y="414" width="300" height="70" rx="6"/>
<rect x="10" y="516" width="320" height="76" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none">
<line x1="60" y1="66" x2="60" y2="96" marker-end="url(#fig1-arrow)"/>
<line x1="170" y1="232" x2="170" y2="160" stroke-width="2" class="tp-acc" marker-end="url(#fig1-arrow-acc)"/>
<line x1="170" y1="290" x2="170" y2="320" marker-end="url(#fig1-arrow)"/>
<line x1="170" y1="380" x2="170" y2="410" marker-end="url(#fig1-arrow)"/>
</g>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="34" font-weight="600">CI de l'application</text>
<text x="22" y="54">construit l'image, fusionne la MR</text>
<text x="70" y="86" class="tp-dim">MR fusionnée</text>
<text x="22" y="124" font-weight="600">Dépôt homelab-gitops</text>
<text x="22" y="144">un compose.yaml par application</text>
<text x="180" y="186" class="tp-acc">pull, toutes les 10 min</text>
<text x="14" y="222" class="tp-dim">Hôte Docker (réseau local)</text>
<text x="32" y="258" font-weight="600">Komodo Core + MongoDB</text>
<text x="32" y="278">procédure planifiée, état</text>
<text x="32" y="348" font-weight="600">Komodo Periphery</text>
<text x="32" y="368">docker compose up -d</text>
<text x="32" y="440" font-weight="600">Conteneurs</text>
<text x="32" y="460">application + base de données</text>
<text x="22" y="538" class="tp-dim">Hors de la boucle, lancés à la main :</text>
<text x="22" y="560">Terraform : projet GitLab, jeton de lecture</text>
<text x="22" y="580">Ansible : déploie Komodo</text>
</g>
</svg>
<figcaption>Figure 1. La seule flèche qui part de l'hôte vers Git est un pull. Ansible et Terraform restent hors de la boucle : je les lance moi-même.</figcaption>
</figure>

Le dépôt `homelab-gitops` contient un dossier par application, avec son fichier `compose.yaml`. Komodo appelle *Stack* chacun de ces projets Docker Compose. Une seule application passe par Komodo : kandidat, mon outil de suivi de candidatures.

### Du déploiement poussé au déploiement tiré

Au départ, le déploiement de kandidat était poussé : un job de CI lançait un playbook Ansible sur l'hôte. Avec Komodo, c'est l'inverse. Une **procédure** Komodo, une tâche planifiée, passe toutes les dix minutes et redéploie l'application si son fichier Compose a changé dans Git ([documentation des procédures](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)). Son export, réduit à l'essentiel :

```toml
[[procedure]]
name = "gitops-reconcile"
config.schedule = "0 */10 * * * *"   # toutes les dix minutes

[[procedure.config.stage]]
executions = [{ execution.type = "BatchDeployStackIfChanged", execution.params.pattern = "kandidat" }]
```

Komodo n'est pas exposé sur Internet, et n'a pas besoin de l'être : c'est lui qui va chercher les changements, personne ne vient le prévenir. L'interface garde une trace de chaque passage.

![Panneau Updates de la procédure gitops-reconcile dans l'interface de Komodo : trois exécutions « Run Procedure » réussies, à 19:00, 19:10 et 19:20](/images/posts/gitops_sans_kubernetes_komodo-procedure.png)

## Un déploiement réel, de bout en bout

Voici un extrait du fichier Compose de kandidat, réduit aux lignes utiles ici et anonymisé :

```yaml
services:
  kandidat:
    image: registry.example.com/kandidat:<sha>   # mis à jour par la CI de l'application
    environment:
      SECRET_KEY: "${SECRET_KEY}"                # valeur fournie par Komodo
  db:
    image: postgres:17.11@sha256:<digest>        # version et empreinte figées
```

Aucun secret n'est dans le dépôt. Les secrets sont rangés dans Komodo, comme variables secrètes, et Komodo les écrit dans un fichier `.env` sur l'hôte au moment du déploiement.

Une mise à jour de kandidat se passe ainsi :

1. Je fusionne une modification dans le dépôt de kandidat. La CI construit la nouvelle image.
2. Un job de cette CI met à jour le numéro d'image dans le `compose.yaml` du dépôt `homelab-gitops`, par une merge request fusionnée automatiquement. Il ne contacte jamais Komodo.
3. Au passage suivant de la procédure, Komodo voit que le fichier a changé et lance `docker compose up -d`.
4. Docker recrée le conteneur de l'application. La base de données, inchangée, n'est pas touchée.

Lors du dernier déploiement que j'ai vérifié, le conteneur a été recréé **huit minutes et vingt secondes** après la fusion, et la base de données n'a pas redémarré.

Les images tierces, comme Postgres, suivent un autre chemin. Elles sont figées sur une version précise, et un job **Renovate** propose chaque semaine une merge request quand une nouvelle version mineure sort. Elle n'est jamais fusionnée automatiquement, car dans ce dépôt chaque fusion déclenche un déploiement.

---

## Les quatre principes, un par un

### Déclaratif : partiellement respecté

Les conteneurs sont bien décrits dans le `compose.yaml`. Mais ce qui fait tourner la boucle n'est dans aucun dépôt : la *Stack* (quel dépôt, quel serveur), la procédure planifiée et les variables secrètes. Je les ai créées dans l'interface de Komodo, et elles vivent dans sa base de données. Git ne suffit donc pas à recréer le système : si je perds cette base sans sauvegarde, je refais ces réglages à la main.

### Versionné et immuable : partiellement respecté

Chaque changement du `compose.yaml` a son commit, et revenir en arrière, c'est un `git revert`. L'historique de la branche principale ne peut pas être réécrit.

Trois limites, en revanche. Un mainteneur peut pousser directement sur la branche principale, sans merge request : en pratique tout passe par des merge requests, mais rien ne l'impose. L'image de kandidat est désignée par un tag, qui pourrait en théorie être réécrit dans le registre, alors que Postgres est figé par son empreinte. Et les réglages faits dans Komodo n'ont pas d'historique.

### Tiré automatiquement : respecté

C'est Komodo, sur mon réseau local, qui va lire le dépôt toutes les dix minutes, avec un accès en lecture seule. Personne à l'extérieur ne peut écrire sur l'hôte.

Une réserve : pour le déploiement observé, je n'ai pas lu la trace Komodo qui désignerait la procédure comme son auteur. Le délai de huit minutes et l'absence de tout autre déclencheur pointent vers elle, sans le prouver. Le prix de ce modèle, c'est justement ce délai : jusqu'à dix minutes entre une fusion et un déploiement.

### Réconcilié en continu : non respecté

J'ai lu le [code de l'action utilisée](https://github.com/moghtech/komodo/blob/v2.3.4/bin/core/src/api/execute/stack.rs), dans la version de Komodo qui tourne chez moi. Elle compare le fichier Compose de Git à celui que Komodo a déployé la dernière fois. S'ils sont identiques, elle s'arrête. Ce qui tourne réellement sur l'hôte n'entre jamais dans la comparaison.

Komodo réagit donc à un **changement dans Git**, pas à un **écart sur l'hôte**. Or c'est précisément ce que demande le quatrième principe.

| Principe | Niveau |
|---|---|
| Déclaratif | Partiellement respecté |
| Versionné et immuable | Partiellement respecté |
| Tiré automatiquement | Respecté |
| Réconcilié en continu | Non respecté |

---

## Ce que la boucle ne voit pas

<figure class="tp-diagram">
<svg viewBox="0 0 340 352" role="img" aria-labelledby="fig2-title fig2-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig2-title">Ce que compare la procédure Komodo</title>
<desc id="fig2-desc">Trois boîtes empilées. En haut, Git : le compose.yaml, l'état désiré. Au milieu, la base Komodo : les contenus enregistrés lors du dernier déploiement. Une double flèche pleine relie les deux : c'est la seule comparaison, faite toutes les dix minutes ; s'ils diffèrent, Komodo redéploie. En bas, les conteneurs en cours d'exécution. Komodo observe leur statut, ce que montre une ligne en pointillés, mais cette observation n'entre pas dans la décision de déployer : un conteneur arrêté à la main, un conteneur orphelin ou un fichier édité sur l'hôte ne déclenchent rien.</desc>
<defs><marker id="fig2-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker><marker id="fig2-arrow-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor" class="tp-acc"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="320" height="56" rx="6"/>
<rect x="10" y="124" width="320" height="56" rx="6"/>
<rect x="10" y="246" width="320" height="96" rx="6" class="tp-dim"/>
</g>
<line x1="40" y1="70" x2="40" y2="120" stroke="currentColor" stroke-width="2" class="tp-acc" marker-start="url(#fig2-arrow-acc)" marker-end="url(#fig2-arrow-acc)"/>
<line x1="40" y1="184" x2="40" y2="242" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 4" class="tp-dim"/>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="34" font-weight="600">Git</text>
<text x="22" y="54">compose.yaml : l'état désiré</text>
<text x="56" y="92" class="tp-acc">seule comparaison :</text>
<text x="56" y="110" class="tp-acc">différents ? on redéploie</text>
<text x="22" y="148" font-weight="600">Base Komodo</text>
<text x="22" y="168">contenus du dernier déploiement</text>
<text x="56" y="218" class="tp-dim">statut observé, pas comparé</text>
<text x="22" y="270" font-weight="600">Conteneurs en cours d'exécution</text>
<text x="22" y="292">arrêté à la main : rien</text>
<text x="22" y="312">orphelin : rien</text>
<text x="22" y="332">fichier édité sur l'hôte : rien</text>
</g>
</svg>
<figcaption>Figure 2. La procédure compare Git à ce que Komodo a déployé, pas à ce qui tourne. Ce qui diverge côté conteneurs reste sans effet tant que Git ne change pas.</figcaption>
</figure>

**Observé : un conteneur oublié.** J'ai retiré un service devenu inutile du `compose.yaml`. Komodo a bien redéployé, mais le conteneur retiré a continué de tourner : par défaut, Docker Compose laisse en place les conteneurs qui ne sont plus déclarés, avec un simple avertissement ([option `--remove-orphans`](https://docs.docker.com/compose/how-tos/environment-variables/envvars/#compose_remove_orphans)). Je l'ai fait supprimer à la main.

**Observé : les commits sans effet ne sont pas tirés.** Des commits qui ne touchaient que la documentation du dépôt ne sont jamais arrivés sur l'hôte : sans changement du fichier Compose, Komodo ne fait rien.

**Déduit du code, non testé : un conteneur arrêté reste arrêté.** Si j'arrête kandidat à la main, Git ne change pas, et Komodo ne fait rien. Docker relance un conteneur qui plante, et relance les conteneurs quand il redémarre lui-même, mais pas un conteneur arrêté volontairement.

**Déduit du code, non testé : une modification à la main sur l'hôte.** Si j'édite le fichier Compose directement sur l'hôte, Komodo ne le voit pas. La modification reste en place jusqu'au prochain déploiement.

Komodo affiche pourtant l'état des conteneurs dans son interface. Mais cette information sert à l'affichage et aux alertes, pas à la décision de redéployer, et aucune alerte n'était configurée quand j'ai mis la procédure en place. À titre de comparaison, [Argo CD](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) sait corriger ce genre d'écart, mais seulement si on active ses options `selfHeal` et `prune`, désactivées par défaut. Avec Kubernetes aussi, la réconciliation continue doit donc être activée.

### Ce que je pourrais ajouter

Rien de ce qui suit n'est en place.

- **Ajouter `--remove-orphans`** au déploiement, pour que les conteneurs retirés du fichier disparaissent avec lui.
- **Décrire les réglages de Komodo dans Git**, avec ses [Resource Syncs](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/sync-resources.md). C'est la réponse directe au premier principe.
- **Forcer un redéploiement chaque nuit**, même sans changement dans Git, ce qui relancerait un service arrêté. Son effet sur des conteneurs inchangés reste à vérifier.
- **Configurer une alerte** sur l'état des conteneurs : on gagne la détection, pas la correction.
- **Désactiver le webhook** de la *Stack*, actif par défaut alors que rien ne l'utilise.
- **Interdire le push direct** sur la branche principale, et **figer l'image de kandidat par son empreinte**, comme Postgres.
- **Jouer les scénarios de dérive** que je n'ai jamais testés : arrêter un conteneur, modifier le fichier sur l'hôte, et regarder ce que fait Komodo au passage suivant. C'est aussi un bon exercice si vous avez une installation comparable.

Je peux aussi accepter la limite. Pour un seul hôte, une application et une seule personne aux commandes, « un déploiement tiré depuis Git, plus une alerte » est peut-être le bon niveau.

## Le rôle du vibecoding dans ce projet

La mise en place s'est faite par itérations avec **Claude Code**. Pour la migration de kandidat, il produisait les fichiers : le fichier Compose, le job de CI qui met à jour l'image, le plan de migration. J'exécutais moi-même les actions sur Komodo, GitLab et l'hôte, que l'agent n'atteignait pas directement.

Cette façon de travailler a laissé un angle mort : je n'ai pas pris le temps de comparer Komodo à d'autres options avant de l'adopter.

Aujourd'hui, je passerais par [Agent Mission Workflow](/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/), le workflow que j'ai construit pour faire travailler des agents de code sur mes projets. Un agent pilote y prépare et distribue le travail, un agent d'un autre modèle le relit, et je ne garde que les décisions.

---

## Ce que j'en retiens

Komodo me donne un déploiement tiré depuis Git, sans Kubernetes et sans rien exposer sur Internet. La CI de l'application ne touche jamais l'hôte : elle modifie un fichier dans un dépôt, et l'hôte va le chercher. Pour une application de homelab, c'est déjà beaucoup.

Au sens d'OpenGitOps, en revanche, mon installation reste incomplète : une partie de la configuration vit hors de Git, et la boucle compare Git à Git, jamais à ce qui tourne. Je la décrirais plutôt comme un **déploiement continu tiré depuis Git**. Quelques réglages, décrits plus haut, la rapprocheraient du GitOps, toujours sans Kubernetes.

Pour aller plus loin :

- [Les principes OpenGitOps 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) et [le glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md)
- [Komodo](https://komo.do/) et [son code source, version 2.3.4](https://github.com/moghtech/komodo/tree/v2.3.4)
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Mon homelab, de Proxmox à Kubernetes](/blog/homelab/) et [kandidat, l'application déployée ici](/blog/kandidat/)
