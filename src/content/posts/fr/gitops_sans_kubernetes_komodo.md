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
imageAlt: "Illustration : un dépôt Git, à gauche, d'où une flèche de pull mène à un hôte Docker contenant des conteneurs ; une boucle de retour en pointillés, interrompue, part des conteneurs sans revenir jusqu'au dépôt"
draft: false
toc: true
---
Un dépôt Git et un agent qui le lit ne suffisent pas pour parler de GitOps. Encore faut-il que l'agent corrige ce qui s'écarte du dépôt.

**Komodo** est un outil open source qui déploie et surveille des conteneurs Docker sur un ou plusieurs serveurs. Dans mon homelab, il déploie une application, **kandidat**, à partir d'un fichier Docker Compose versionné dans un dépôt Git, sans Kubernetes. Je décris ici l'installation réelle et un déploiement observé, puis je les confronte aux quatre principes d'**OpenGitOps**. Résultat : un principe respecté, deux partiellement, un pas du tout.

---

## GitOps : quatre principes, pas un outil

Le projet **OpenGitOps**, hébergé par la CNCF, définit le GitOps par quatre principes ([version 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md)) :

1. **Déclaratif** : l'état désiré du système est exprimé de façon déclarative.
2. **Versionné et immuable** : l'état désiré est stocké de façon à garantir l'immuabilité et le versionnement, avec un historique complet.
3. **Tiré automatiquement** : des agents logiciels tirent automatiquement les déclarations d'état désiré depuis la source.
4. **Réconcilié en continu** : des agents logiciels observent en continu l'état réel du système et tentent d'y appliquer l'état désiré.

Le [glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md) précise deux points qui comptent pour la suite. L'état désiré doit être **suffisant pour recréer le système**. Et la réconciliation se déclenche **à chaque divergence**, qu'elle vienne d'un nouveau commit ou d'une dérive involontaire de l'état réel.

Aucun principe ne mentionne Kubernetes. Argo CD et Flux en sont les implémentations les plus connues, mais rien n'interdit d'appliquer les principes à Docker Compose. Il faut juste distinguer des notions qu'on mélange facilement :

| Notion | Ce qu'elle fait | Dans mon homelab |
|---|---|---|
| Infrastructure as Code | Provisionner l'infrastructure depuis du code | **Terraform** : machines virtuelles, projet GitLab |
| Configuration as Code | Configurer les machines depuis du code | **Ansible** : l'hôte Docker, et Komodo lui-même |
| CI | Construire et tester à chaque commit | La CI de l'application construit l'image |
| CD poussé | Un pipeline pousse le déploiement vers la cible | L'ancien déploiement de kandidat par Ansible |
| GitOps tiré | Un agent proche de la cible lit Git et applique | Komodo, pour kandidat |

Côté déclenchement, même effort de précision. Un **webhook** prévient l'agent qu'il y a du nouveau. Une **synchronisation périodique** fait vérifier Git par l'agent à intervalle régulier. La **réconciliation** compare l'état réel à l'état désiré. La **correction de dérive** annule une modification faite en dehors de Git. Les deux premiers parlent de Git, les deux derniers de ce qui tourne.

---

## L'installation dans mon homelab

Le point de départ était simple : je voulais une approche GitOps pour mes conteneurs Docker. Komodo est une suggestion de l'agent d'IA avec lequel je travaillais à ce moment-là. Je ne l'ai comparé ni à Portainer, ni à un k3s avec Argo CD ou Flux, avant de l'adopter. Cet article fait, après coup, l'évaluation que je n'avais pas faite.

Tout tient sur une machine virtuelle Proxmox qui sert d'hôte Docker. On y trouve trois conteneurs pour Komodo lui-même :

- **Komodo Core** (version 2.3.4) : l'interface web, l'API et l'ordonnanceur ;
- **MongoDB** : la base où Komodo garde ses ressources et l'historique de ses actions ;
- **Komodo Periphery** (version 2.3.4) : l'agent qui exécute les commandes Docker sur l'hôte.

Ces trois conteneurs sont déployés par un rôle **Ansible**, que je lance moi-même. Komodo n'est donc pas géré en GitOps : c'est de la configuration as code, poussée depuis mon poste. Le dépôt Git, ses règles de protection et le jeton de lecture de Komodo sont créés par **Terraform**.

<figure class="tp-diagram">
<svg viewBox="0 0 420 610" role="img" aria-labelledby="fig1-title fig1-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig1-title">Architecture : de la CI de l'application aux conteneurs</title>
<desc id="fig1-desc">De haut en bas. La CI de l'application construit l'image puis ouvre et fusionne une merge request sur le dépôt homelab-gitops, qui contient un compose.yaml par stack. Komodo Core, sur l'hôte Docker, lit ce dépôt toutes les dix minutes, par une procédure planifiée : la flèche va de Komodo vers Git, c'est un pull. Komodo Core enregistre son état dans MongoDB et confie le déploiement à Komodo Periphery, qui lance docker compose up. Les conteneurs de l'application et de sa base de données en résultent. À droite, hors de la boucle, Ansible déploie Komodo lui-même et Terraform crée le projet GitLab, sa branche protégée et le jeton de lecture : ces deux outils sont lancés à la main.</desc>
<defs><marker id="fig1-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="260" height="62" rx="6"/>
<rect x="10" y="120" width="260" height="62" rx="6" class="tp-acc"/>
<rect x="4" y="226" width="410" height="376" rx="10" stroke-dasharray="5 4" class="tp-dim"/>
<rect x="20" y="262" width="250" height="62" rx="6"/>
<rect x="290" y="262" width="110" height="62" rx="6"/>
<rect x="20" y="384" width="250" height="62" rx="6"/>
<rect x="20" y="506" width="250" height="78" rx="6"/>
<rect x="290" y="10" width="120" height="78" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
<rect x="290" y="120" width="120" height="78" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none" marker-end="url(#fig1-arrow)">
<line x1="140" y1="72" x2="140" y2="116"/>
<line x1="140" y1="260" x2="140" y2="186" class="tp-acc"/>
<line x1="272" y1="293" x2="286" y2="293"/>
<line x1="145" y1="324" x2="145" y2="380"/>
<line x1="145" y1="446" x2="145" y2="502"/>
<line x1="300" y1="88" x2="274" y2="140" stroke-dasharray="3 3" class="tp-dim"/>
<line x1="350" y1="198" x2="350" y2="222" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="20" y="34" font-weight="600">CI de l'application</text>
<text x="20" y="54">construit l'image, ouvre et</text>
<text x="20" y="68">fusionne une merge request</text>
<text x="148" y="100" class="tp-dim">MR fusionnée</text>
<text x="20" y="144" font-weight="600">Dépôt homelab-gitops</text>
<text x="20" y="164">un compose.yaml par stack</text>
<text x="148" y="212" class="tp-acc">pull, toutes les 10 min</text>
<text x="16" y="250" class="tp-dim">Hôte Docker (réseau local)</text>
<text x="30" y="286" font-weight="600">Komodo Core</text>
<text x="30" y="306">procédure planifiée</text>
<text x="300" y="286" font-weight="600">MongoDB</text>
<text x="300" y="306">état Komodo</text>
<text x="30" y="408" font-weight="600">Komodo Periphery</text>
<text x="30" y="428">docker compose up -d</text>
<text x="30" y="530" font-weight="600">Conteneurs</text>
<text x="30" y="550">application + base de données</text>
<text x="30" y="568" class="tp-dim">conteneur Postgres dédié</text>
<text x="300" y="34" font-weight="600">Terraform</text>
<text x="300" y="54">projet GitLab,</text>
<text x="300" y="70">jeton de lecture</text>
<text x="300" y="144" font-weight="600">Ansible</text>
<text x="300" y="164">déploie Komodo</text>
<text x="300" y="180" class="tp-dim">lancés à la main</text>
</g>
</svg>
<figcaption>Figure 1. La seule flèche qui part de l'hôte vers Git est un pull. Ansible et Terraform restent hors de la boucle : je les lance moi-même.</figcaption>
</figure>

Le dépôt `homelab-gitops` contient un dossier par **Stack**, le nom que Komodo donne à un projet Docker Compose. Il en contient trois, mais une seule application active passe aujourd'hui par Komodo : **kandidat**, mon outil de suivi de candidatures. Un autre stack est abandonné, le troisième n'a jamais été déployé. Le reste de l'hôte est déployé par d'autres moyens.

### Du déploiement poussé au déploiement tiré

Kandidat n'a pas toujours été déployé ainsi. Quand je l'ai présenté dans [l'article sur kandidat](/blog/kandidat/), un job de CI lançait un playbook Ansible sur l'hôte : du CD poussé classique.

La migration vers Komodo a d'abord gardé un déclencheur venu de la CI. Un job, exécuté par un runner GitLab installé sur mon réseau local, appelait l'adresse de webhook de Komodo pour lancer le déploiement. Cette adresse a la forme `/listener/gitlab/stack/<id>/deploy` ([documentation des webhooks](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/webhooks.md)). Komodo n'est pas exposé sur Internet : GitLab.com ne peut pas l'appeler directement, d'où ce runner local.

Ce déclencheur a ensuite été retiré pour kandidat, au profit d'une **procédure** Komodo planifiée. Voici son export TOML, réduit aux champs utiles :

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

Une seule action, `BatchDeployStackIfChanged`, appliquée aux stacks dont le nom correspond au motif `kandidat`, toutes les dix minutes, sans webhook ([documentation des procédures](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)).

![Page de la procédure gitops-reconcile dans l'interface de Komodo : statut OK, une étape, prochaine exécution indiquée ; dans le panneau Updates, quatre exécutions « Run Procedure » espacées de dix minutes ; dans la configuration, l'étape « Reconcile GitOps stacks » activée, avec une seule exécution « Batch Deploy Stack If Changed » ciblant kandidat](/images/posts/gitops_sans_kubernetes_komodo-procedure.png)

L'interface confirme la cadence : chaque passage laisse une entrée « Run Procedure », à dix minutes d'intervalle.

---

## Un déploiement réel, de bout en bout

Voici le fichier Compose du stack, anonymisé (noms d'images, chemins et ports remplacés) :

```yaml
services:
  kandidat:
    image: registry.example.com/kandidat:<sha>   # mis à jour par la CI de l'application
    restart: always
    environment:
      SECRET_KEY: "${SECRET_KEY}"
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
      POSTGRES_PASSWORD: "${DB_PASSWORD}"
    volumes:
      - "kandidat-db:/var/lib/postgresql/data"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kandidat -d kandidat"]
volumes:
  kandidat-db:
```

Aucun secret n'est dans le dépôt. Le stack lui-même est défini dans Komodo. Son export TOML, anonymisé, montre comment les secrets arrivent :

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

Les valeurs vivent dans Komodo, sous forme de **variables** marquées secrètes. La syntaxe `[[NOM]]` les injecte dans l'environnement du stack. Au déploiement, un fichier `.env` est écrit à côté du `compose.yaml` sur l'hôte, et Compose y lit `${SECRET_KEY}` et `${DB_PASSWORD}`.

L'export ne liste que les réglages qui s'écartent des valeurs par défaut. Ce qui n'y figure pas prend donc la valeur par défaut de Komodo 2.3.4 : branche `main`, pas d'arguments supplémentaires pour Compose, pas de surveillance ni de mise à jour automatique des images (`poll_for_updates` et `auto_update` désactivés), et webhook du stack **activé**.

Une mise à jour de l'application suit ce chemin :

1. Je fusionne une modification sur la branche principale du dépôt de kandidat.
2. La CI construit l'image et la marque avec le SHA du commit.
3. Le job `bump` de cette CI clone `homelab-gitops`, remplace le tag de l'image dans `compose.yaml` avec `yq`, ouvre une merge request et la fusionne par l'API de GitLab. Ce job n'appelle jamais Komodo.
4. Au passage suivant de la procédure, Komodo voit que le `compose.yaml` du dépôt diffère de celui qu'il a déployé, met à jour le clone du dépôt sur l'hôte et lance `docker compose up -d`.
5. Compose recrée le conteneur de l'application. La base de données, inchangée, n'est pas touchée.

![Page du stack kandidat dans l'interface de Komodo, anonymisée : statut RUNNING, deux services, le serveur, le dépôt et le commit déployé masqués ; dans le panneau Updates, une liste d'entrées « Deploy Stack » réussies](/images/posts/gitops_sans_kubernetes_komodo-stack.png)

Côté stack, chaque déploiement laisse une entrée « Deploy Stack ». Le serveur, le dépôt et le commit déployé sont masqués sur cette capture.

Lors du dernier déploiement que j'ai vérifié, le conteneur a été recréé **huit minutes et vingt secondes** après la fusion de la merge request. Le conteneur de base de données a gardé sa date de démarrage. Aucun job de CI ne vise ce stack, et si son webhook est actif côté Komodo, rien ne l'appelle : GitLab.com ne peut pas joindre une instance qui n'est pas exposée. Le délai colle à la procédure qui passe toutes les dix minutes, mais je n'ai pas lu la trace Komodo qui la nommerait comme auteur du déploiement : c'est une déduction cohérente, pas une preuve.

Les images tierces suivent un autre chemin. Postgres est épinglé par **tag et digest**. Un job **Renovate** hebdomadaire ouvre des merge requests pour les nouvelles versions mineures, jamais pour les majeures, qui demandent une migration des données. Ces merge requests ne sont jamais fusionnées automatiquement, pour une raison simple : dans ce dépôt, fusionner, c'est déployer. La documentation de Komodo recommande d'ailleurs Renovate pour les tags épinglés ([mises à jour automatiques](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/deploy/auto-update.md)).

---

## Les quatre principes, un par un

### Déclaratif : partiellement respecté

Les conteneurs sont décrits de façon déclarative, dans le `compose.yaml` : images, volumes, dépendances, contrôles de santé. Komodo lui-même est décrit dans les templates Ansible.

Mais ce qui fait marcher la boucle n'est dans aucun de mes dépôts : la définition du stack (quel dépôt, quelle branche, quel serveur), la procédure planifiée et les variables. Je les ai créées dans l'interface de Komodo, et elles vivent dans sa base MongoDB. Le contenu de Git n'est donc pas « suffisant pour recréer le système ». Si je perds cette base sans sauvegarde, je recrée le stack et la procédure à la main.

### Versionné et immuable : partiellement respecté

Chaque modification du `compose.yaml` a son commit, et le retour arrière prévu est un `git revert`. La branche principale est protégée contre la réécriture de l'historique (pas de force push). Postgres est épinglé par digest.

Trois réserves. La protection autorise un mainteneur à pousser directement, sans merge request : en pratique tout passe par des merge requests, mais rien ne l'impose. L'image de l'application est épinglée par tag, pas par digest : un tag de registre peut être réécrit, la convention du SHA rend ça improbable sans l'interdire. Et les ressources Komodo, encore elles, ne sont pas versionnées. Le `git revert` n'a jamais servi en conditions réelles ; il ne ramènerait pas non plus une image supprimée du registre.

### Tiré automatiquement : respecté

Aucun déclencheur externe ne vise kandidat : le webhook du stack est actif par défaut, mais GitLab.com ne peut pas joindre Komodo et aucun job de CI ne l'appelle. C'est Komodo, sur mon réseau local, qui lit le dépôt avec un jeton en lecture seule. Personne à l'extérieur n'a d'accès en écriture à l'hôte.

La configuration de la procédure le confirme : un passage toutes les dix minutes, sans webhook. Une réserve, que je préfère écrire en clair : pour le déploiement observé, je n'ai pas lu la trace Komodo qui nommerait la procédure comme auteur. Le délai et l'absence de tout autre déclencheur pointent vers elle. Le prix de ce modèle, c'est le délai : jusqu'à dix minutes entre une fusion et un déploiement, en échange d'une instance Komodo qui n'est jamais exposée.

### Réconcilié en continu : non respecté

C'est là que tout se joue. J'ai lu le code de `DeployStackIfChanged` dans la [version 2.3.4 de Komodo](https://github.com/moghtech/komodo/blob/v2.3.4/bin/core/src/api/execute/stack.rs), celle qui tourne chez moi. L'action rafraîchit le contenu du dépôt, puis compare deux choses : les fichiers Compose de Git, et les fichiers que Komodo a enregistrés lors du dernier déploiement. S'ils sont identiques, elle s'arrête sur « Deploy cancelled after no changes detected ». Les conteneurs qui tournent ne font pas partie de la comparaison.

La procédure réagit donc à un **changement de Git**, pas à une **divergence de l'état réel**. Le principe 4 demande précisément l'inverse : observer l'état réel et agir quand il s'écarte. Une lecture indulgente dirait « partiellement », puisque Git est réappliqué à chaque changement. Je retiens la lecture stricte : cette partie-là relève du principe 3, et ce qui est propre au principe 4 est absent.

| Principe | Niveau | En une phrase |
|---|---|---|
| Déclaratif | Partiellement respecté | Les conteneurs oui, les ressources Komodo non |
| Versionné et immuable | Partiellement respecté | Historique Git complet, mais push direct possible et ressources Komodo hors Git |
| Tiré automatiquement | Respecté | Komodo lit Git toutes les dix minutes, sans exposition |
| Réconcilié en continu | Non respecté | La comparaison porte sur Git, pas sur ce qui tourne |

---

## Ce que la boucle ne voit pas

<figure class="tp-diagram">
<svg viewBox="0 0 420 330" role="img" aria-labelledby="fig2-title fig2-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig2-title">Ce que compare la procédure Komodo</title>
<desc id="fig2-desc">Trois boîtes. En haut à gauche, le compose.yaml dans Git. En haut à droite, les contenus déployés, enregistrés dans la base Komodo lors du dernier déploiement. Une double flèche pleine les relie : c'est la seule comparaison faite toutes les dix minutes ; s'ils diffèrent, Komodo redéploie. En bas, les conteneurs qui tournent sur l'hôte. Komodo observe leur statut, ce que montre une ligne en pointillés, mais aucune flèche ne ramène cette observation dans la décision de déployer : un conteneur arrêté, un conteneur orphelin ou un fichier modifié à la main sur l'hôte ne déclenchent rien.</desc>
<defs><marker id="fig2-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="170" height="78" rx="6"/>
<rect x="240" y="10" width="170" height="78" rx="6"/>
<rect x="60" y="214" width="300" height="96" rx="6" class="tp-dim"/>
</g>
<line x1="184" y1="49" x2="236" y2="49" stroke="currentColor" stroke-width="2" class="tp-acc" marker-start="url(#fig2-arrow)" marker-end="url(#fig2-arrow)"/>
<line x1="325" y1="92" x2="300" y2="210" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 4" class="tp-dim"/>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="36" font-weight="600">Git</text>
<text x="22" y="56">compose.yaml</text>
<text x="22" y="74" class="tp-dim">l'état désiré</text>
<text x="252" y="36" font-weight="600">Base Komodo</text>
<text x="252" y="56">contenus déployés</text>
<text x="252" y="74" class="tp-dim">lors du dernier déploiement</text>
<text x="100" y="128" class="tp-acc">seule comparaison :</text>
<text x="100" y="146" class="tp-acc">différents ? on redéploie</text>
<text x="322" y="160" class="tp-dim">statut observé,</text>
<text x="322" y="176" class="tp-dim">pas comparé</text>
<text x="76" y="240" font-weight="600">Conteneurs en cours d'exécution</text>
<text x="76" y="262">arrêté à la main : rien</text>
<text x="76" y="280">orphelin : rien</text>
<text x="76" y="298">fichier édité sur l'hôte : rien</text>
</g>
</svg>
<figcaption>Figure 2. La procédure compare Git à ce que Komodo a déployé, pas à ce qui tourne. Ce qui diverge côté conteneurs reste sans effet tant que Git ne change pas.</figcaption>
</figure>

Cette conception a des conséquences concrètes. Je les classe par niveau de preuve.

**Observé : un conteneur orphelin.** J'ai retiré du `compose.yaml` un service devenu inutile, un serveur MCP qui exposait l'API de kandidat. La procédure a bien mis à jour le fichier sur l'hôte et relancé `docker compose up -d`. Le conteneur du service retiré a continué de tourner : sans l'option `--remove-orphans`, Compose laisse en place les conteneurs qui ne sont plus déclarés et se contente d'un avertissement ([documentation de Compose](https://docs.docker.com/compose/how-tos/environment-variables/envvars/#compose_remove_orphans)). Le stack n'a pas d'arguments supplémentaires. Je l'ai supprimé à la main, moins d'une minute plus tard.

**Observé : les commits sans effet ne sont pas tirés.** Des commits qui ne touchaient que la documentation du dépôt ont été fusionnés. Le clone sur l'hôte ne les a jamais reçus : sans différence dans les fichiers Compose, l'action s'arrête avant de mettre le clone à jour. C'est logique, et ça montre bien que la boucle regarde Git, rien d'autre.

**Déduit du code, non testé : un conteneur arrêté reste arrêté.** Si j'arrête le conteneur de l'application avec `docker stop`, Git et les contenus déployés restent identiques, donc la procédure ne fait rien. La politique `restart: always` de Docker relance un conteneur qui plante, et les conteneurs au redémarrage du démon Docker, mais pas un conteneur arrêté volontairement. C'est de la supervision par le moteur Docker, pas une réconciliation GitOps.

**Déduit du code, non testé : une modification à la main sur l'hôte.** Si j'édite le `compose.yaml` cloné sur l'hôte, la comparaison n'en voit rien. La modification resterait en place jusqu'au prochain déploiement, qui mettrait le clone à jour et l'écraserait.

Komodo surveille pourtant l'état des conteneurs : il interroge l'hôte toutes les quinze secondes et affiche l'état des stacks dans son interface. Mais cette observation sert l'affichage, et les alertes si on en configure, pas la décision de déployer. Aucun **Alerter** n'était configuré lors de la mise en place de la procédure, et je ne l'ai pas revérifié depuis : un conteneur arrêté se voit dans l'interface, et nulle part ailleurs.

Pour comparaison, **Argo CD** propose les deux réglages qui manquent ici : `selfHeal`, qui annule les modifications faites hors de Git, et `prune`, qui supprime les ressources retirées de Git. Ils sont désactivés par défaut ([synchronisation automatique](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)). Même sur Kubernetes, la réconciliation continue est un choix de configuration, pas un acquis.

---

## Ce que je pourrais ajouter

Rien de ce qui suit n'est en place. Ce sont des pistes, avec ce qu'elles coûtent.

- **Ajouter `--remove-orphans` aux arguments du stack.** C'est le changement le plus simple, et il aurait évité la suppression à la main.
- **Décrire les ressources Komodo dans Git.** Komodo sait déclarer ses stacks, procédures et variables non secrètes dans des fichiers TOML, avec les **Resource Syncs** ([documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/sync-resources.md)). C'est la réponse directe au principe 1. Le mode `managed`, qui renvoie aussi vers le fichier les modifications faites dans l'interface, active la suppression des ressources non déclarées : à activer en connaissance de cause.
- **Planifier un déploiement forcé**, par exemple chaque nuit, avec `DeployStack` au lieu de `DeployStackIfChanged`. Git serait réappliqué même sans nouveau commit, ce qui relancerait un service arrêté. Le comportement exact sur des conteneurs inchangés reste à vérifier avant d'en faire une règle.
- **Désactiver le webhook du stack.** Il est actif par défaut et ne sert pas ici : autant fermer une porte inutile.
- **Configurer un Alerter** sur l'état des stacks. On gagne la détection, pas la correction.
- **Épingler l'image de l'application par digest** dans le job `bump`, comme Postgres.
- **Interdire le push direct** sur la branche principale, si je veux que la merge request soit une règle et pas une habitude.
- **Tester le retour arrière** une fois, pour de vrai, avec un `git revert`.
- **Jouer les scénarios de dérive.** Je ne les ai jamais testés : arrêter un conteneur, éditer le `compose.yaml` sur l'hôte, puis observer ce que fait Komodo au passage suivant. C'est le test le plus simple pour vérifier ce que j'ai déduit du code, et un bon exercice si vous avez une installation comparable.

Je peux aussi accepter la limite. Pour un seul hôte, une application et un seul opérateur, « un déploiement tiré depuis Git, plus une alerte » est peut-être le bon niveau.

---

## Le rôle du vibecoding dans ce projet

La mise en place s'est faite par itérations avec **Claude Code**. Le choix de Komodo vient de lui : je cherchais une approche GitOps pour Docker, il l'a proposé, et je l'ai suivi.

Pour la migration de kandidat, le partage des rôles était net. Claude Code produisait les artefacts : le fichier Compose du stack, la CI, le plan de bascule. J'exécutais moi-même les actions sur Komodo, GitLab et l'hôte, que l'agent n'atteignait pas directement.

Ce fonctionnement a laissé un angle mort que cet article rattrape : personne n'a comparé Komodo à d'autres options avant de l'adopter, et la confrontation aux principes GitOps arrive après coup.

---

## Ce que j'en retiens

Komodo me donne un déploiement tiré depuis Git, sans Kubernetes et sans exposer quoi que ce soit sur Internet. La CI de l'application ne touche jamais l'hôte : elle modifie un fichier dans un dépôt, et l'hôte va le chercher. Pour une application de homelab, c'est déjà beaucoup.

Ce n'est pas pour autant du GitOps au sens d'OpenGitOps. Deux principes sont partiellement respectés, parce que la configuration de Komodo vit hors de Git. Le quatrième ne l'est pas, parce que la boucle compare Git à Git, jamais à ce qui tourne. Le mot juste pour mon installation, aujourd'hui, c'est : **déploiement continu tiré depuis Git**. Les Resource Syncs, `--remove-orphans` et un déploiement forcé planifié la rapprocheraient du GitOps, sans Kubernetes.

Pour aller plus loin :

- [Les principes OpenGitOps 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) et [le glossaire](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md)
- [Komodo](https://komo.do) et [son code source, version 2.3.4](https://github.com/moghtech/komodo/tree/v2.3.4)
- [Les procédures Komodo](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Mon homelab, de Proxmox à Kubernetes](/blog/homelab/) et [kandidat, l'application déployée ici](/blog/kandidat/)
