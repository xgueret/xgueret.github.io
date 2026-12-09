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

Generate blog articles for xgueret.github.io (served at https://xgueret.tipunchlabs.fr) in FR + EN with correct frontmatter, style, and structure.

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
10. **Verify** once the header image is in place — see [Final Checks](#final-checks)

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
imageAlt: "<what the image shows>"   # optional, falls back to the title
draft: false
toc: true                 # optional
series: "<series name>"   # optional, see Series
seriesOrder: 1            # optional, see Series
---
```

Rules:
- `date`: today's date unless specified
- `author`: always "Xavier GUERET"
- `image`: always `/images/posts/<slug>.png` — remind user to add the image; `check-articles.py` fails while the file is missing
- `draft: false` by default, set to `true` if user asks
- NO `slug` field in frontmatter (causes duplicate collection IDs in Astro v5)
- NO `toc` field unless the article has 5+ sections
- The schema is `src/content/config.ts` (`posts` collection): any other field is ignored or rejected

## Category Assignment

Read [references/categories-tags.md](references/categories-tags.md) for the mapping. Quick rules:
- The allowed categories are the pairs in `CATEGORY_PAIRS` (`src/i18n/categories.ts`); FR posts use the FR name, EN posts the EN name (`Tutoriels` ↔ `Tutorials`)
- Step-by-step how-to → `Tutoriels` / `Tutorials`
- Personal project → `Projets Personnels` / `Personal Projects`; open source on GitHub → add `github`
- About AI/LLMs → `Intelligence Artificielle` / `Artificial Intelligence`
- DevOps practices or tooling → `DevOps`
- Built with AI coding tools → add `vibecoding`
- A **new category** needs its FR/EN pair added to `CATEGORY_PAIRS` (lowercase, as `cat.toLowerCase()` gives it), otherwise the build fails (`assertCategoriesMapped`). Adding the pair is a site-code change: ask the user first

## Series

A post that belongs to a series sets `series` and `seriesOrder`:
- `series`: the series name in the post's language (FR `"Du token au chatbot"`, EN `"From Token to Chatbot"`); the value must be identical across the episodes of one locale, since episodes are grouped by exact match (`src/utils/series.ts`)
- `seriesOrder`: the episode number, same in FR and EN
- Existing series: list them with `grep -h '^series:' src/content/posts/fr/*.md | sort | uniq -c`
- A series name is often also a category (then it needs its `CATEGORY_PAIRS` pair), but not always (`Agent Mission Workflow` is a series only)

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

- The file name is the slug and the URL: `src/content/posts/fr/<slug>.md` → `/blog/<slug>/`, `src/content/posts/en/<slug>.md` → `/en/blog/<slug>/`
- **Same file name in FR and EN** — that is what pairs the two versions; `check-articles.py` fails on an unpaired file
- Lowercase ASCII, no accents; words joined by underscores by default (`my_new_article.md`, the most common form on the blog); inside a series that already uses hyphens, follow the series (`llm-04-<title>.md`)
- Never rename a published file: it changes its URL
- Match image filename to slug

## Image Prompt Generation

After writing both articles, generate a prompt file at `/tmp/<slug>-image-prompt.md` for creating the header image. Read [references/image-prompts.md](references/image-prompts.md) for the complete guide.

**Core principle: the image must tell the article's content visually.** A reader who sees the image should understand what the article is about before reading the title.

### Building the prompt

1. **Reread the written article** and identify:
   - The main subject (which tool, which project, which problem solved)
   - The 3-5 key concepts (technologies, actions, results)
   - The metaphors or analogies used in the text
   - The article's "strong moment" (what makes it interesting)
2. **Turn each concept into a concrete visual element**:
   - Tool/technology → a recognisable icon or representation (e.g. Kubernetes → wheel logo + pods, Gmail → red envelopes, Firebase → flame)
   - Action/process → arrows, pipelines, visual transformations (e.g. HTML→PDF conversion → document on the left, arrow, document on the right)
   - Result/impact → a highlighted central element (e.g. shield for security, checkmark for validation, dashboard for monitoring)
3. **Compose the scene**:
   - Main element in the centre (the article's subject)
   - Secondary elements around it (tools, context)
   - A flow/direction if the article describes a process
4. **Choose the visual style** that fits the article's tone:
   - Flat vector (dark bg) → DevOps, security, infrastructure
   - Flat vector (light bg) → tutorials, tools, productivity
   - 3D/whimsical → creative projects, family, fun

### Examples: article → image

| Article | Content | Visual elements kept |
|---------|---------|----------------------|
| email_analysis_assistant | Claude Code + read-only Gmail API to analyse emails | Gmail envelopes, AI chip/circuit-brain in an open envelope, code editor, analysis charts |
| cv_converter | HTML template → DevOps pipeline → ATS-friendly PDF/DOCX CV | HTML document with gears → CI/CD pipeline with checkmark → laptop showing a professional CV |
| hook-pre-commit | Pre-commit hook that checks Ansible Vault encryption | Shield + padlock in the centre, terminals with status bars, Ansible logo, door with key |
| homelab | Proxmox server automated with Ansible | House containing a robotic arm + server, Proxmox logo, terminal with code, desk lamp |
| goodpoints | Family PWA of reward points for children | Superhero children flying in the clouds, fairy-tale castle, friendly robots, magical mood |

The prompt file must also:
- Provide **multiple prompt variants** optimized for different tools (Ideogram, Nano Banana, Midjourney, DALL-E)
- Suggest **2-3 variations** (different angles, color schemes, compositions)
- Follow the **single prompt-file template and technical specs** (PNG, 5:2) in [references/image-prompts.md](references/image-prompts.md#prompt-file-template)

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

## Final Checks

Run these from the repository root once the image is in place (both are blocking CI jobs):
1. `python3 scripts/check-articles.py` — frontmatter fields, no `slug`, `YYYY-MM-DD` date, image file present, FR/EN pairing
2. `pnpm run build` — schema validation, `CATEGORY_PAIRS` guard
3. Check the article renders on both `/blog/<slug>/` and `/en/blog/<slug>/` (`pnpm dev`, then http://localhost:4321)

Fix any failure before handing the article over.
