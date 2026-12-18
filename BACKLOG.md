# Backlog

Liste des tâches différées pour le projet `xgueret.github.io`. Format libre, à trier au fil du temps.

## CI / Outillage

- [ ] **Étendre Dependabot à l'écosystème `npm`** — couvre les dépendances Astro / Tailwind / `@fontsource`. Group par type (`major`, `minor+patch`) pour éviter le spam de PRs. Voir `.github/dependabot.yml`.
- [ ] **Étendre Dependabot à l'écosystème `terraform`** — pour le dossier `terraform/` qui gère le repo GitHub en IaC.

## Navigation

- [ ] **Compteur de tokens à 10 chiffres à 1366–1369 px** — passé 13 minutes sur la page, le compteur atteint 10 chiffres et la rangée de navigation ne tient plus entre 1366 et 1369 px (seuil d'apparition de la ligne de rôle) : en anglais elle dépasse de 6 px, en français un lien passe sur deux lignes. Mineur, différé par le propriétaire le 2026-12-18 (mission `2026-12-18-home-a11y-consolidation`).
- [ ] **Firefox : rechargement intermittent d'un lien direct vers `#tp-cv` à 1024 px** — dans Firefox seulement (Chromium 224/224), la cible `/#tp-cv` en français à 1024 px échoue de façon intermittente sur un rechargement. Premier passage : parcours « défilé de 600 px puis rechargé », la vue revient près de la section (haut à 68 px au lieu de rester 508 px plus bas, écart de 576 px), dans les deux modes de mouvement. Second passage, même cas : en mouvement réduit, le rechargement simple laisse la page tout en haut (section à 3934 px, défilement 0) ; en mouvement normal, 6/6. Cause probable : le moment où Firefox restaure la position au rechargement, combiné à la variation de hauteur de la page au-dessus de l'avant-dernière section (la liste de projets remplace le HUD après le chargement) et à la fin de page toute proche à cette largeur. Preuves (dossier de mission `docs/missions/2026-12-18-home-a11y-consolidation/evidence/anchors-flows/`) : premier passage `bfe0bd7-firefox-{reduced,motion}.{log,json}`, second passage `bfe0bd7-firefox-{reduced,motion}-rerun-tpcv-1024.{log,json}`. Mineur, différé par le propriétaire le 2026-12-18 (mission `2026-12-18-home-a11y-consolidation`).
