---
title: "Kandidat — j'avais besoin d'un outil de suivi de candidatures, je l'ai conçu et déployé avec une approche DevOps"
date: "2026-03-31"
updatedDate: "2026-12-19"
author: "Xavier GUERET"
description: "J'avais besoin d'un outil pour organiser ma recherche d'emploi en Guadeloupe. Je l'ai conçu, développé avec Claude Code, puis déployé sur mon homelab avec une approche DevOps."
tags:
  - "Python"
  - "claude-code"
  - "Flask"
  - "Docker"
  - "ia"
  - "devops"
  - "automatisation"
  - "local-first"
categories:
  - "DevOps"
  - "Projets Personnels"
  - "vibecoding"
image: "/images/posts/kandidat.png"
draft: false
---

## Le point de départ : chercher un poste en Guadeloupe

En Guadeloupe, les offres d'emploi dans le DevOps sont rares. Je jongle entre les quelques postes sur place, les offres en télétravail et les candidatures spontanées. Chaque piste compte : je dois relancer au bon moment et adapter mon CV à chaque offre. Avec de simples notes, je finissais par perdre le fil.

Je voulais un outil qui regroupe les candidatures, les entreprises que je vise, les contacts et les documents, et qui m'aide à adapter mon CV à chaque poste. J'ai décidé de le concevoir moi-même. Je l'ai développé avec [Claude Code](https://code.claude.com/docs), l'assistant de programmation d'Anthropic, puis je l'ai déployé sur mon [homelab](/blog/homelab/) avec une approche DevOps : tests, intégration continue et déploiement automatisé.

Cet outil s'appelle Kandidat.

---

## Ce que fait Kandidat

Kandidat est une application web que j'héberge chez moi. Mes données restent sur mes machines, dans une base PostgreSQL en production et SQLite pendant le développement.

### Suivre les candidatures

Un tableau de bord liste mes candidatures, que je peux filtrer et trier par statut, type, priorité ou catégorie. Chaque candidature a sa fiche, avec l'historique de ses statuts, des notes en Markdown et les fichiers joints : CV, lettre de motivation, offre. Les statuts suivent un parcours défini, du brouillon à l'archivage, en passant par l'envoi, la relance et l'entretien.

### Les entreprises et les contacts

Je tiens une liste des entreprises qui m'intéressent, classées par catégorie (grands groupes, ESN, cabinets de recrutement, associations), avec leurs contacts. Kandidat peut compléter une fiche entreprise : il cherche des informations sur le web avec [Tavily](https://tavily.com/), puis un modèle de langage en tire l'essentiel.

### Adapter le CV avec l'IA

C'est la fonctionnalité qui m'a le plus motivé. À partir d'un CV de référence, Kandidat produit une version adaptée au poste et à l'entreprise. Le modèle de langage est au choix : Claude, via l'[API d'Anthropic](https://docs.anthropic.com/), ou un modèle local servi par [Ollama](https://ollama.com/). Le CV adapté s'exporte en PDF ou en Word, avec une mise en page que les logiciels de tri des recruteurs savent lire.

### Recherche et statistiques

La recherche porte à la fois sur la base de données et sur les fichiers Markdown. Une page de statistiques répartit les candidatures par statut, type, priorité et catégorie d'entreprise.

---

## Comment l'application est construite

L'application est organisée en couches, simples à suivre :

```
Interface (gabarits Jinja2, CSS et JavaScript sans framework)
        │
  APIFlask (pages HTML + API REST)
        │
  Services (logique métier, validation Pydantic)
        │
  SQLAlchemy (SQLite en dev / PostgreSQL en prod)
```

### Côté serveur

Le serveur est écrit en Python avec [APIFlask](https://apiflask.com/), une surcouche de [Flask](https://flask.palletsprojects.com/) qui génère la documentation de l'API REST. SQLAlchemy gère l'accès à la base et Pydantic valide les données. Tous les fournisseurs de modèles de langage passent par la même interface : en ajouter un revient à écrire deux méthodes.

### Côté interface

Les pages sont générées par le serveur, avec du CSS et du JavaScript écrits à la main, sans framework. L'interface s'adapte au mobile et propose quatre thèmes de couleurs.

### Un serveur MCP, retiré depuis

Kandidat a aussi eu un serveur [MCP](https://modelcontextprotocol.io/) (Model Context Protocol), qui permettait de piloter l'application en langage naturel depuis Claude Code ou depuis un agent. Mon agent Hermes s'en servait pour une [veille emploi automatisée](/blog/hermes_veille_emploi_kandidat/). Quand plus aucun outil ne l'utilisait, je l'ai retiré du dépôt. L'API REST, elle, est toujours là.

---

## L'approche DevOps

Je voulais traiter Kandidat comme un vrai produit, avec un code vérifié, des tests, une analyse de sécurité et un déploiement automatisé.

### Qualité du code

[Ruff](https://docs.astral.sh/ruff/) vérifie le style et le formatage. [Bandit](https://bandit.readthedocs.io/) cherche les failles de sécurité courantes. [pytest](https://docs.pytest.org/) fait tourner les tests, et le dépôt annonce une couverture de 81 %. Des hooks [pre-commit](https://pre-commit.com/) lancent ces vérifications avant chaque commit.

### La documentation

Je documente surtout le *pourquoi* des choix techniques. Le dossier `docs/` du dépôt décrit l'architecture, la configuration, le déploiement et le développement. Chaque décision importante y a sa fiche : pourquoi APIFlask plutôt que FastAPI, pourquoi une interface commune pour les modèles de langage, pourquoi PostgreSQL en production et SQLite en développement. Ces réponses sont écrites dans le dépôt, je n'ai pas à m'en souvenir.

### L'intégration continue avec GitLab CI

Le pipeline [GitLab CI](https://docs.gitlab.com/ci/) compte six étapes :

| Étape | Rôle |
|-------|------|
| **lint** | Style et formatage (Ruff) |
| **test** | Tests (pytest) |
| **security** | Analyse de sécurité (Bandit) |
| **build** | Construction de l'image [Docker](https://www.docker.com/) et envoi vers le registre |
| **release** | Image numérotée, quand je pose un tag de version |
| **bump** | Mise à jour de l'image dans le dépôt de déploiement |

### Le déploiement sur le homelab

Kandidat tourne dans un conteneur Docker sur une machine virtuelle de mon homelab, à côté de sa base PostgreSQL. C'est le homelab qui va chercher les changements dans Git :

1. Je fusionne une modification sur la branche principale. La CI construit une nouvelle image.
2. L'étape `bump` inscrit cette image dans le fichier Compose de Kandidat, rangé dans un dépôt de déploiement à part. Elle passe par une merge request, qu'elle fusionne elle-même.
3. Sur le homelab, [Komodo](https://komo.do/) consulte ce dépôt toutes les dix minutes et redéploie Kandidat quand son fichier Compose a changé.

La CI ne se connecte donc plus à la machine qui fait tourner l'application. Je décris cette installation, et ce qu'elle vaut au regard des principes GitOps, dans [mon article sur Komodo](/blog/gitops_sans_kubernetes_komodo/).

### Infrastructure as Code

La configuration des dépôts GitLab et GitHub, comme la protection des branches et les variables de CI, est décrite avec [Terraform](https://developer.hashicorp.com/terraform) et versionnée.

---

## Le rôle du vibecoding dans ce projet

J'ai développé Kandidat en grande partie en vibecoding avec Claude Code. Je décrivais la fonctionnalité voulue, Claude écrivait le code, je testais et je demandais des corrections. L'essentiel du serveur s'est construit ainsi : les routes, les services, les modèles de données, la validation et le parcours des statuts.

Ça a très bien marché sur les parties les plus répétitives : créer et modifier les candidatures et les entreprises, valider les données, convertir le CV en Word, brancher les fournisseurs de modèles de langage. Le serveur MCP avait lui aussi été écrit en grande partie par Claude Code.

De mon côté, j'ai conçu le produit, choisi l'architecture, validé chaque choix technique et pris en charge la partie DevOps : le pipeline, puis le déploiement. Ce qui m'aurait pris des semaines seul a pris quelques jours, avec plus de tests et de documentation que je n'en aurais écrit dans le même temps.

---

## Ce que ce projet m'apporte

Je me sers de Kandidat tous les jours pour ma recherche d'emploi. Le construire m'a aussi permis de mener un projet de bout en bout : partir d'un besoin, concevoir l'outil, le développer avec l'aide de l'IA, le tester, le documenter et le faire tourner sur une infrastructure que je gère moi-même.

Le code est sur GitHub : [Kandidat](https://github.com/TiPunchLabs/kandidat).
