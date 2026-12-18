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
Un dépôt Git et un agent qui le lit ne suffisent pas pour parler de GitOps. Encore faut-il que l'agent corrige ce qui s'écarte du dépôt.

**Komodo** est un outil open source qui déploie et surveille des conteneurs Docker sur un ou plusieurs serveurs. Dans mon homelab, il déploie une application, **kandidat**, à partir d'un fichier Docker Compose versionné dans un dépôt Git, sans Kubernetes. Je décris ici l'installation réelle et un déploiement observé, puis je les confronte aux quatre principes d'**OpenGitOps**. Résultat : un principe respecté, deux partiellement, un pas du tout.

## GitOps : quatre principes, pas un outil

Le projet **OpenGitOps**, hébergé par la CNCF, définit le GitOps par quatre principes ([version 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md)) :

1. **Déclaratif** : l'état désiré du système est exprimé de façon déclarative.
2. **Versionné et immuable** : l'état désiré est stocké de façon à garantir l'immuabilité et le versionnement, avec un historique complet.
3. **Tiré automatiquement** : des agents logiciels tirent automatiquement les déclarations d'état désiré depuis la source.
4. **Réconcilié en continu** : des agents logiciels observent en continu l'état réel du système et tentent d'y appliquer l'état désiré.

Le [glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md) précise deux points qui comptent pour la suite. L'état désiré doit être **suffisant pour recréer le système**. Et la réconciliation se déclenche **à chaque divergence**, qu'elle vienne d'un nouveau commit ou d'une dérive involontaire de l'état réel.

Aucun principe ne mentionne Kubernetes. Argo CD et Flux en sont les implémentations les plus connues, mais rien n'interdit d'appliquer les principes à Docker Compose. Il faut juste distinguer des notions qu'on mélange facilement :

| Notion | Chez moi |
|---|---|
| Infrastructure as Code | **Terraform** : VM, projet GitLab |
| Configuration as Code | **Ansible** : l'hôte, Komodo lui-même |
| CI | build de l'image de l'application |
| CD poussé | l'ancien déploiement par Ansible |
| GitOps tiré | Komodo, pour kandidat |

Il en va de même pour les déclencheurs. Un **webhook** prévient l'agent qu'il y a du nouveau. Une **synchronisation périodique** fait vérifier Git par l'agent à intervalle régulier. La **réconciliation** compare l'état réel à l'état désiré. La **correction de dérive** annule une modification faite en dehors de Git. Les deux premiers parlent de Git, les deux derniers de ce qui tourne.

## L'installation dans mon homelab

Le point de départ était simple : je voulais une approche GitOps pour mes conteneurs Docker. Komodo est une suggestion de l'agent d'IA avec lequel je travaillais à ce moment-là. Je ne l'ai comparé ni à Portainer, ni à un k3s avec Argo CD ou Flux, avant de l'adopter. Cet article fait, après coup, l'évaluation que je n'avais pas faite.

Tout tient sur une machine virtuelle Proxmox qui sert d'hôte Docker. On y trouve trois conteneurs pour Komodo lui-même :

- **Komodo Core** (version 2.3.4) : l'interface web, l'API et l'ordonnanceur ;
- **MongoDB** : la base où Komodo garde ses ressources et l'historique de ses actions ;
- **Komodo Periphery** (version 2.3.4) : l'agent qui exécute les commandes Docker sur l'hôte.

Ces trois conteneurs sont déployés par un rôle **Ansible**, que je lance moi-même : Komodo n'est donc pas géré en GitOps. Le dépôt Git, ses règles de protection et le jeton de lecture de Komodo sont créés par **Terraform**.

<figure class="tp-diagram">
<svg viewBox="0 0 340 600" role="img" aria-labelledby="fig1-title fig1-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig1-title">Architecture : de la CI de l'application aux conteneurs</title>
<desc id="fig1-desc">De haut en bas. La CI de l'application construit l'image puis ouvre et fusionne une merge request sur le dépôt homelab-gitops, qui contient un compose.yaml par stack. Sur l'hôte Docker, Komodo Core, avec sa base MongoDB, lit ce dépôt toutes les dix minutes par une procédure planifiée : la flèche va de Komodo vers Git, c'est un pull. Komodo Core confie le déploiement à Komodo Periphery, qui lance docker compose up -d. Les conteneurs de l'application et de sa base de données en résultent. En bas, hors de la boucle et lancés à la main : Terraform crée le projet GitLab et le jeton de lecture, Ansible déploie Komodo lui-même.</desc>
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
<text x="22" y="144">un compose.yaml par stack</text>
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

Le dépôt `homelab-gitops` contient un dossier par **Stack**, le nom que Komodo donne à un projet Docker Compose. Il en contient trois, mais une seule application active passe par Komodo : **kandidat**, mon outil de suivi de candidatures. Un autre stack est abandonné, le troisième n'est pas déployé.

### Du déploiement poussé au déploiement tiré

Quand j'ai présenté kandidat dans [l'article qui lui est consacré](/blog/kandidat/), un job de CI lançait un playbook Ansible sur l'hôte : du CD poussé classique.

La migration vers Komodo a d'abord gardé un déclencheur venu de la CI : un job, exécuté par un runner GitLab sur mon réseau local, appelait l'adresse de webhook de Komodo, de la forme `/listener/gitlab/stack/<id>/deploy` ([documentation des webhooks](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/webhooks.md)). Komodo n'est pas exposé sur Internet, et GitLab.com ne peut pas l'appeler directement : d'où ce runner local.

Ce déclencheur a ensuite été remplacé par une **procédure** Komodo planifiée. Voici son export TOML, réduit aux champs utiles :

```toml
[[procedure]]
name = "gitops-reconcile"
config.webhook_enabled = false
config.schedule_format = "Cron"
config.schedule = "0 */10 * * * *"   # cron à six champs, secondes comprises : toutes les dix minutes

[[procedure.config.stage]]
name = "Reconcile GitOps stacks"
executions = [
  { execution.type = "BatchDeployStackIfChanged", execution.params.pattern = "kandidat" }
]
```

Une seule action, `BatchDeployStackIfChanged`, appliquée au stack `kandidat` toutes les dix minutes ([documentation des procédures](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)). L'interface en garde la trace : une entrée « Run Procedure » par passage.

![Panneau Updates de la procédure gitops-reconcile dans l'interface de Komodo : trois exécutions « Run Procedure » réussies, à 19:00, 19:10 et 19:20](/images/posts/gitops_sans_kubernetes_komodo-procedure.png)

## Un déploiement réel, de bout en bout

Voici le fichier Compose du stack, simplifié et anonymisé (image, chemin et digest remplacés ; ports, réseau et réglages secondaires retirés) :

```yaml
services:
  kandidat:
    image: registry.example.com/kandidat:<sha>   # mis à jour par la CI de l'application
    restart: always
    environment:
      SECRET_KEY: "${SECRET_KEY}"
      FT_DATA_DIR: "/app/data"
      DATABASE_URL: "postgresql+psycopg://kandidat:${DB_PASSWORD}@db:5432/kandidat"
    volumes:
      - "/srv/kandidat/data:/app/data"
    depends_on:
      db:
        condition: service_healthy
  db:
    # Tag + digest : immuable. Renovate propose les mises à jour mineures.
    image: postgres:17.11@sha256:<digest>
    restart: always
    environment:
      POSTGRES_DB: "kandidat"
      POSTGRES_USER: "kandidat"
      POSTGRES_PASSWORD: "${DB_PASSWORD}"
    volumes:
      - "kandidat-db:/var/lib/postgresql/data"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kandidat -d kandidat"]
volumes:
  kandidat-db:
```

Aucun secret n'est dans le dépôt. Le stack lui-même est défini dans Komodo ; son export TOML, anonymisé, montre comment les secrets arrivent :

```toml
[[stack]]
name = "kandidat"
[stack.config]
server = "<serveur>"
git_provider = "gitlab.com"
git_account = "<compte>"
repo = "<groupe>/homelab-gitops"
run_directory = "kandidat"
file_paths = ["compose.yaml"]
registry_provider = "<registre>"
registry_account = "<jeton de déploiement>"
environment = """
SECRET_KEY=[[SECRET_KEY]]
DB_PASSWORD=[[DB_PASSWORD]]
"""
```

Les valeurs vivent dans Komodo, sous forme de **variables** marquées secrètes, que la syntaxe `[[NOM]]` injecte dans l'environnement du stack. Au déploiement, un fichier `.env` est écrit à côté du `compose.yaml` sur l'hôte, et Compose y lit `${SECRET_KEY}` et `${DB_PASSWORD}`.

L'export ne liste que ce qui s'écarte des valeurs par défaut de Komodo 2.3.4, que j'ai vérifiées dans son code source. Le stack suit donc la branche `main`, sans argument supplémentaire pour Compose et sans mise à jour automatique des images. Son webhook, lui, est **actif** par défaut, mais rien ne l'appelle : aucun job de CI ne vise ce stack, et GitLab.com ne peut pas joindre Komodo.

Une mise à jour de l'application suit ce chemin :

1. Je fusionne une modification sur la branche principale du dépôt de kandidat.
2. La CI construit l'image et la marque avec le SHA du commit.
3. Le job `bump` de cette CI clone `homelab-gitops`, remplace le tag de l'image dans `compose.yaml` avec `yq`, ouvre une merge request et la fusionne par l'API de GitLab. Ce job n'appelle jamais Komodo.
4. Au passage suivant de la procédure, Komodo voit que le `compose.yaml` du dépôt diffère de celui qu'il a déployé, met à jour le clone du dépôt sur l'hôte et lance `docker compose up -d`.
5. Compose recrée le conteneur de l'application. La base de données, inchangée, n'est pas touchée.

Lors du dernier déploiement que j'ai vérifié, le conteneur a été recréé **huit minutes et vingt secondes** après la fusion de la merge request, et le conteneur de base de données a gardé sa date de démarrage.

Les images tierces suivent un autre chemin. Postgres est épinglé par **tag et digest**. Un job **Renovate** hebdomadaire ouvre des merge requests pour les nouvelles versions mineures, jamais pour les majeures, qui demandent une migration des données. Ces merge requests ne sont jamais fusionnées automatiquement : dans ce dépôt, fusionner, c'est déployer. La documentation de Komodo recommande d'ailleurs Renovate pour les tags épinglés ([mises à jour automatiques](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/deploy/auto-update.md)).

---

## Les quatre principes, un par un

### Déclaratif : partiellement respecté

Les conteneurs sont décrits de façon déclarative dans le `compose.yaml`, et Komodo lui-même dans les templates Ansible.

Mais ce qui fait marcher la boucle n'est dans aucun de mes dépôts : la définition du stack, la procédure planifiée et les variables. Je les ai créées dans l'interface de Komodo, et elles vivent dans sa base MongoDB. Elles s'exportent en TOML, comme plus haut, mais ces exports ne sont versionnés nulle part. Le contenu de Git n'est donc pas « suffisant pour recréer le système » : si je perds cette base sans sauvegarde, je recrée le stack et la procédure à la main.

### Versionné et immuable : partiellement respecté

Chaque modification du `compose.yaml` a son commit, et le retour arrière prévu est un `git revert`. La branche principale refuse la réécriture de l'historique, et Postgres est épinglé par digest.

Trois limites, en revanche. Un mainteneur peut pousser directement sur la branche principale : en pratique tout passe par des merge requests, mais rien ne l'impose. L'image de l'application est épinglée par tag, pas par digest, et un tag de registre peut être réécrit. Enfin, les ressources Komodo ne sont pas versionnées. Quant au `git revert`, il n'a jamais servi pour de vrai, et il ne ramènerait pas une image supprimée du registre.

### Tiré automatiquement : respecté

C'est Komodo, sur mon réseau local, qui lit le dépôt toutes les dix minutes avec un jeton en lecture seule. Personne à l'extérieur n'a d'accès en écriture à l'hôte.

Une réserve : pour le déploiement observé, je n'ai pas lu la trace Komodo qui nommerait la procédure comme auteur. Le délai de huit minutes et l'absence de tout autre déclencheur pointent vers elle, sans le prouver. Le prix du modèle, c'est ce délai : jusqu'à dix minutes entre une fusion et un déploiement, en échange d'une instance jamais exposée.

### Réconcilié en continu : non respecté

J'ai lu le code de `DeployStackIfChanged` dans la [version 2.3.4 de Komodo](https://github.com/moghtech/komodo/blob/v2.3.4/bin/core/src/api/execute/stack.rs), celle qui tourne chez moi. L'action rafraîchit le contenu du dépôt, puis compare deux choses : les fichiers Compose de Git, et ceux que Komodo a enregistrés lors du dernier déploiement. S'ils sont identiques, elle s'arrête sur « Deploy cancelled after no changes detected ». Les conteneurs qui tournent ne font pas partie de la comparaison.

La procédure réagit donc à un **changement de Git**, pas à une **divergence de l'état réel**, alors que le principe 4 demande d'observer l'état réel et d'agir quand il s'écarte. On pourrait le dire « partiellement » respecté, puisque Git est réappliqué à chaque changement ; mais ça, c'est déjà le principe 3.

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

**Observé : un conteneur orphelin.** J'ai retiré du `compose.yaml` un service devenu inutile, un serveur MCP qui exposait l'API de kandidat. La procédure a bien mis à jour le fichier sur l'hôte et relancé `docker compose up -d`, mais le conteneur du service retiré a continué de tourner : sans l'option `--remove-orphans`, Compose laisse en place les conteneurs qui ne sont plus déclarés et se contente d'un avertissement ([documentation de Compose](https://docs.docker.com/compose/how-tos/environment-variables/envvars/#compose_remove_orphans)). Je l'ai fait supprimer à la main.

**Observé : les commits sans effet ne sont pas tirés.** Des commits qui ne touchaient que la documentation du dépôt n'ont jamais atteint le clone sur l'hôte : sans différence dans les fichiers Compose, l'action s'arrête avant de mettre le clone à jour.

**Déduit du code, non testé : un conteneur arrêté reste arrêté.** Si j'arrête le conteneur de l'application avec `docker stop`, Git et les contenus déployés restent identiques, et la procédure ne fait rien. La politique `restart: always` de Docker relance un conteneur qui plante, et relance les conteneurs quand le démon Docker redémarre, mais pas un conteneur arrêté volontairement. C'est de la supervision par Docker, pas une réconciliation GitOps.

**Déduit du code, non testé : une modification à la main sur l'hôte.** Si j'édite le `compose.yaml` cloné sur l'hôte, la comparaison n'en voit rien. La modification resterait en place jusqu'au prochain déploiement, qui l'écraserait.

Komodo surveille pourtant l'état des conteneurs : il interroge l'hôte toutes les quinze secondes et l'affiche dans son interface. Mais cette observation sert l'affichage, et les alertes si on en configure, pas la décision de déployer. Aucun **Alerter** n'était configuré quand j'ai mis la procédure en place : un conteneur arrêté se voyait dans l'interface, et nulle part ailleurs.

Pour comparaison, **Argo CD** propose les deux réglages qui manquent ici : `selfHeal`, qui annule les modifications faites hors de Git, et `prune`, qui supprime les ressources retirées de Git. Ils sont désactivés par défaut ([synchronisation automatique](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)). Même sur Kubernetes, la réconciliation continue est un choix de configuration.

### Ce que je pourrais ajouter

Rien de ce qui suit n'est en place.

- **Ajouter `--remove-orphans` aux arguments du stack.** Le changement le plus simple, et il aurait évité la suppression à la main.
- **Décrire les ressources Komodo dans Git**, avec les **Resource Syncs** : stacks, procédures et variables non secrètes en TOML ([documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/sync-resources.md)). C'est la réponse directe au principe 1. Le mode `managed`, qui renvoie aussi vers le fichier les modifications faites dans l'interface, active la suppression des ressources non déclarées : à activer en connaissance de cause.
- **Planifier un déploiement forcé**, chaque nuit par exemple, avec `DeployStack` au lieu de `DeployStackIfChanged`. Git serait réappliqué même sans nouveau commit, ce qui relancerait un service arrêté. Son comportement sur des conteneurs inchangés reste à vérifier.
- **Désactiver le webhook du stack** : il est actif par défaut, protégé par un secret, et n'a aucune raison de l'être.
- **Configurer un Alerter** sur l'état des stacks : on gagne la détection, pas la correction.
- **Épingler l'image de l'application par digest** dans le job `bump`, comme Postgres.
- **Interdire le push direct** sur la branche principale, pour que la merge request soit une règle et pas une habitude.
- **Tester le retour arrière** une fois, pour de vrai.
- **Jouer les scénarios de dérive** que je n'ai jamais testés : arrêter un conteneur, éditer le `compose.yaml` sur l'hôte, puis observer le passage suivant de Komodo. C'est aussi un bon exercice si vous avez une installation comparable.

Je peux aussi accepter la limite. Pour un seul hôte, une application et un seul opérateur, « un déploiement tiré depuis Git, plus une alerte » est peut-être le bon niveau.

## Le rôle du vibecoding dans ce projet

La mise en place s'est faite par itérations avec **Claude Code**. Le choix de Komodo vient de lui : je cherchais une approche GitOps pour Docker, il l'a proposé, et je l'ai suivi.

Pour la migration de kandidat, Claude Code produisait les artefacts : le fichier Compose du stack, le job `bump` de la CI, le plan de migration. J'exécutais moi-même les actions sur Komodo, GitLab et l'hôte, que l'agent n'atteignait pas directement. Ce partage a laissé un angle mort : personne n'a comparé Komodo à d'autres options avant de l'adopter.

---

## Ce que j'en retiens

Komodo me donne un déploiement tiré depuis Git, sans Kubernetes et sans rien exposer sur Internet. La CI de l'application ne touche jamais l'hôte : elle modifie un fichier dans un dépôt, et l'hôte va le chercher. Pour une application de homelab, c'est déjà beaucoup.

Ce n'est pas pour autant du GitOps au sens d'OpenGitOps. Deux principes sont partiellement respectés, parce que la configuration de Komodo vit hors de Git. Le quatrième ne l'est pas, parce que la boucle compare Git à Git, jamais à ce qui tourne. Le mot juste pour mon installation, c'est : **déploiement continu tiré depuis Git**. Les Resource Syncs, `--remove-orphans` et un déploiement forcé planifié la rapprocheraient du GitOps, sans Kubernetes.

Pour aller plus loin :

- [Les principes OpenGitOps 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) et [le glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md)
- [Komodo](https://komo.do) et [son code source, version 2.3.4](https://github.com/moghtech/komodo/tree/v2.3.4)
- [Les procédures Komodo](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Mon homelab, de Proxmox à Kubernetes](/blog/homelab/) et [kandidat, l'application déployée ici](/blog/kandidat/)
