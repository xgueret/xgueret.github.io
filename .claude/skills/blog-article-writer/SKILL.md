---
name: blog-article-writer
description: >
  Create blog articles for xgueret.github.io in both FR and EN, with social media
  promotion posts (LinkedIn FR + X FR/EN). Use when the user wants to write a new
  blog post, adapt an existing article, or generate content from an idea or
  description. Handles frontmatter generation (categories, tags, image, date),
  bilingual output (FR at root, EN under /en/), image prompt generation, and
  social media posts matching Xavier's personal writing style. Triggers on:
  "write an article", "create a post", "adapt this article", "new blog post",
  "rédige un article", "crée un post", "nouveau billet".
---

# Blog Article Writer

Generate blog articles for xgueret.github.io in FR + EN with correct frontmatter, style, and structure.

## Inputs

The user provides one of:
- **An idea** (1-2 sentences) — expand into a full article
- **A detailed description** — structure and write the article
- **A complete article** — adapt to the site's format, tone, and bilingual structure

## Workflow

1. **Clarify scope** if the input is vague (ask 1-2 questions max)
2. **Determine article type** from the content — see [references/article-templates.md](references/article-templates.md)
3. **Assign categories and tags** using the mapping in [references/categories-tags.md](references/categories-tags.md)
4. **Write FR version first** following the style guide in [references/style-guide.md](references/style-guide.md)
5. **Write EN version** — localized translation, not word-for-word (same structure, natural phrasing)
6. **Add vibecoding section** if the project was built with AI assistance — ask the user
7. **Generate image prompt file** in `/tmp/<slug>-image-prompt.md` — see [Image Prompt Generation](#image-prompt-generation)
8. **Output both article files** to `src/content/posts/fr/<slug>.md` and `src/content/posts/en/<slug>.md`
9. **Generate social media posts** in `/tmp/<slug>-social-posts.md` — see [Social Media Posts](#social-media-posts)

## Frontmatter Template

```yaml
---
title: "<title>"
date: "<YYYY-MM-DD>"
author: "Xavier GUERET"
description: "<1-2 sentence summary>"
tags:
  - "<tag1>"
  - "<tag2>"
categories:
  - "<category1>"
  - "<category2>"
image: "/images/posts/<slug>.png"
draft: false
---
```

Rules:
- `date`: today's date unless specified
- `author`: always "Xavier GUERET"
- `image`: always `/images/posts/<slug>.png` — remind user to add the image
- `draft: false` by default, set to `true` if user asks
- NO `slug` field in frontmatter (causes duplicate collection IDs in Astro v5)
- NO `toc` field unless the article has 5+ sections

## Category Assignment

Read [references/categories-tags.md](references/categories-tags.md) for the full mapping. Quick rules:
- GitHub/open-source project → `github`
- Step-by-step how-to → `tutorial` (FR: `tutorial`, EN: `tutorial`)
- Built with AI tools → add `vibecoding`
- DevOps tooling → `DevOps`
- Categories are **bilingual**: some stay the same (github, tutorial, vibecoding, DevOps), others are translated

## Tag Assignment

- Use existing tags when possible (check references)
- Lowercase with hyphens for multi-word: `claude-code`, `local-first`
- Tool/framework names keep original case: `Kubernetes`, `React`, `Firebase`
- 3-7 tags per article
- Tags are usually the same in FR and EN except for generic terms (tutoriel→tutorial, automatisation→automation)

## Style Rules

Read [references/style-guide.md](references/style-guide.md) for the complete guide. Key points:

### Voice
- **FR**: "je/j'ai" for personal context, "on" for inclusive steps, "vous" for addressing reader
- **EN**: "I" for personal context, "we" for inclusive, "you" for reader
- Conversational but professional — never condescending
- Direct, practical, action-oriented

### Structure
- Open plainly: what it is, the problem it answers, why it matters to the reader — optionally one thesis sentence first. No staged hook, no dramatised context (see Opening Patterns in the style guide)
- A personal story opens the article only when Xavier gives a real one; never invent lived details — an unconfirmed personal sentence goes in `<!-- À CONFIRMER (Xavier) -->`
- Use `##` for major sections, `###` for subsections
- Short paragraphs (3-5 sentences)
- Code blocks with language hints (```bash, ```yaml, etc.)
- Bold for tool names and key concepts
- End with conclusion, project link, or impact reflection

### Vibecoding Section
When applicable, add a `## Le rôle du vibecoding dans ce projet` / `## The role of vibecoding in this project` section near the end. It must be:
- Specific to the project (what was built with AI, what wasn't)
- Honest about the human's role (expertise, validation, architecture decisions)
- Not generic marketing — concrete details about the workflow

## FR → EN Translation

- Same structure and headings (translated)
- Natural English phrasing, not literal translation
- Technical terms stay in English in both versions
- EN version may use emoji sparingly in tutorial-style posts (FR version does not)
- Both versions should be approximately the same length

## File Naming

- Slug: lowercase, underscores for spaces: `my_new_article.md`
- Same slug for FR and EN versions
- Match image filename to slug

## Image Prompt Generation

After writing both articles, generate a prompt file at `/tmp/<slug>-image-prompt.md` for creating the header image. Read [references/image-prompts.md](references/image-prompts.md) for the complete guide.

**Principe fondamental : l'image doit raconter visuellement le contenu de l'article.** Un lecteur qui voit l'image doit immédiatement comprendre de quoi parle l'article, avant même de lire le titre.

### Process de création du prompt

1. **Relire l'article écrit** et identifier :
   - Le sujet principal (quel outil, quel projet, quel problème résolu)
   - Les 3-5 concepts clés (technologies, actions, résultats)
   - Les métaphores ou analogies utilisées dans le texte
   - Le "moment fort" de l'article (ce qui le rend intéressant)
2. **Traduire chaque concept en élément visuel concret** :
   - Outil/technologie → icône ou représentation reconnaissable (ex: Kubernetes → wheel logo + pods, Gmail → enveloppes rouges, Firebase → flamme)
   - Action/processus → flèches, pipelines, transformations visuelles (ex: conversion HTML→PDF → document à gauche, flèche, document à droite)
   - Résultat/impact → élément central mis en valeur (ex: shield pour sécurité, checkmark pour validation, dashboard pour monitoring)
3. **Composer la scène** en organisant ces éléments visuellement :
   - Élément principal au centre (le sujet de l'article)
   - Éléments secondaires autour (les outils, le contexte)
   - Flux/direction si l'article décrit un processus
4. **Choisir le style visuel** adapté au ton de l'article :
   - Flat vector (dark bg) → DevOps, sécurité, infrastructure
   - Flat vector (light bg) → tutoriels, outils, productivité
   - 3D/whimsical → projets créatifs, famille, fun

### Exemples de correspondance article → image

| Article | Contenu | Éléments visuels retenus |
|---------|---------|--------------------------|
| email_analysis_assistant | Claude Code + Gmail API en lecture seule pour analyser des emails | Enveloppes Gmail, chip IA/cerveau-circuit dans une enveloppe ouverte, éditeur de code, graphiques d'analyse |
| cv_converter | Template HTML → pipeline DevOps → CV PDF/DOCX ATS-friendly | Document HTML avec engrenages → pipeline CI/CD avec checkmark → laptop affichant un CV professionnel |
| hook-pre-commit | Pre-commit hook qui vérifie le chiffrement Ansible Vault | Shield + cadenas au centre, terminaux avec barres de statut, logo Ansible, porte avec clé |
| homelab | Serveur Proxmox automatisé avec Ansible | Maison contenant bras robotique + serveur, logo Proxmox, terminal avec code, lampe de bureau |
| goodpoints | PWA familiale de bons points pour enfants | Enfants super-héros volant dans les nuages, château féerique, robots amicaux, ambiance magique |

The prompt file must also:
- Provide **multiple prompt variants** optimized for different tools (Ideogram, Nano Banana, Midjourney, DALL-E)
- Suggest **2-3 variations** (different angles, color schemes, compositions)
- Specify technical requirements: PNG, landscape ~1200x480, aspect ratio 5:2

### Prompt file structure

```markdown
# Image Prompt — <article-title>

## Sujet de l'article
Résumé en 2-3 phrases du contenu de l'article pour contextualiser le visuel.

## Direction artistique
Style retenu et justification. Éléments visuels clés extraits de l'article.

## Éléments visuels à inclure
- Élément 1 (lié au contenu)
- Élément 2
- ...

## Prompts

### Ideogram
> [prompt]

### Nano Banana
> [prompt]

### Midjourney
> [prompt] --ar 5:2 --style raw --v 6

### DALL-E / ChatGPT
> [prompt]

## Variations
1. [variation — angle/emphasis différent]
2. [variation — palette alternative]
3. [variation — composition alternative]

## Specs techniques
- Ratio : 5:2 (landscape)
- Taille cible : ~1200x480px
- Format : PNG
- Pas de texte sur l'image (sauf nom du projet si pertinent)
- Destination : `public/images/posts/<slug>.png`
```

## Social Media Posts

After writing both articles, generate promotion posts in `/tmp/<slug>-social-posts.md`. Read [references/social-posts-guide.md](references/social-posts-guide.md) for the complete guide.

Three posts per article:
- **LinkedIn** (FR) — 800-1300 chars, professional tone, 3-5 hashtags
- **X / FR** — 250-280 chars max, punchy and concrete, 2-3 hashtags
- **X / EN** — same content localized in English, not a literal translation

Key rules:
- Mirror Xavier's blog voice: direct, personal ("j'ai construit"), technical specifics
- Lead with what was built or solved — not "I wrote an article about..."
- No engagement bait, no emoji spam, no LinkedIn broetry
- Mention vibecoding honestly when relevant (one sentence, not the focus)
- Include the article URL (FR for LinkedIn and X/FR, EN for X/EN)

## After Writing

Remind the user to:
1. Use the prompt file at `/tmp/<slug>-image-prompt.md` to generate the header image
2. Place the image at `public/images/posts/<slug>.png`
3. Use the social posts at `/tmp/<slug>-social-posts.md` for LinkedIn and X promotion
4. Run `pnpm run build` to verify
5. Check the article renders correctly on both `/posts/<slug>/` and `/en/posts/<slug>/`
