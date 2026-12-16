# Xavier GUERET — Writing Style Guide

This guide captures the writing style observed across the published articles (`src/content/posts/`). It evolves over time based on user feedback.

## Table of Contents
- [Overall Voice](#overall-voice)
- [French Conventions](#french-conventions)
- [English Conventions](#english-conventions)
- [Opening Patterns](#opening-patterns)
- [Closing Patterns](#closing-patterns)
- [Formatting Conventions](#formatting-conventions)
- [Technical Writing](#technical-writing)
- [What to Avoid](#what-to-avoid)
- [Style Evolution Notes](#style-evolution-notes)

## Overall Voice

Xavier writes as a **pragmatic backend developer specialising in application integration, who values clarity and practical application**. The tone is:
- Professional but conversational — never academic or corporate
- Action-oriented — focus on building, solving, shipping
- Honest about trade-offs and limitations
- Proud of projects without being boastful
- Encouraging to beginners while respecting advanced readers' time

Key personality markers:
- Gets to the point: says what the thing is and what it solves before any context
- Short declarative sentences, stated plainly, not staged for effect
- Values local-first, privacy-conscious, reproducible solutions
- Credits community contributions explicitly
- Mentions vibecoding approach honestly in recent project articles

## French Conventions

### Pronouns
- **"Je" / "j'ai"**: Personal context, motivations, decisions ("J'ai cherché des apps existantes, mais rien ne collait")
- **"On"**: Inclusive collaborative tone for steps and explanations ("On lance une commande, ça déploie...")
- **"Vous"**: Formal address to reader in tutorials ("Vous pouvez l'installer", "Vous avez besoin de...")
- **"Tu"**: Rare — only in very casual/accessible tutorials (cv_converter had one instance)

### Sentence Style
- Short paragraphs: 3-5 sentences typical
- Longer paragraphs (8+) only for design justification sections
- Declarative statements: "Le résultat, c'est [Good Points](...) — une PWA installable"
- Lists introduced with a colon, not a sentence fragment

### Vocabulary
- "Dépôt" for repository (not "repo")
- "Fichier" for files, "dossier" for directories
- "Commande" for commands
- Technical English terms untranslated: Docker, Kubernetes, Terraform, Helm, Firebase, API, hook, token, namespace
- French technical terms where natural: "conteneur", "automatisation", "productivité"

## English Conventions

### Pronouns
- **"I"**: Personal context ("I quickly noticed a gap", "I chose SQLite for the prototype")
- **"We"**: Inclusive for steps ("We create a home for our project")
- **"You"**: Direct address ("You can navigate between questions")

### Translation approach
- **Localized**, not literal — same ideas, natural English phrasing
- Same structure and heading hierarchy as FR
- Same length approximately
- Technical terms identical in both languages
- EN may use emoji sparingly in tutorial posts (FR generally does not)

### EN-specific patterns
- "Like many folks in the field" (casual opener)
- "The result is..." (mirroring FR "Le résultat, c'est...")
- Contractions are fine: "you'll", "it's", "that's"

## Opening Patterns

**Default: plain and factual.** The first paragraph says what it is, the problem it answers, and why it matters to the reader. Optionally, one thesis sentence comes first. Then move on to the content.

Reference (Agent Mission Workflow, episode 1): a one-sentence thesis, then a plain definition.
> Un agent de code n'a pas besoin de moi pour trouver un bug. Il a besoin de moi pour décider quoi en faire.
>
> Agent Mission Workflow est un projet open source qui me sert à faire travailler des agents de code sur mes projets.

Sober patterns — pick the one that fits, one short example each:

### Thesis
> Un agent de code n'a pas besoin de moi pour trouver un bug. Il a besoin de moi pour décider quoi en faire.

### Definition
> Portainer est une interface web pour gérer des conteneurs Docker : on y voit les conteneurs, les volumes et les logs sans passer par la ligne de commande.

### Result first
> À la fin de ce tutoriel, votre cluster se recrée en une commande à partir d'un dépôt Git.

### Concrete case
> `pdfseparate` découpe un PDF en un fichier par page : `pdfseparate dossier.pdf page-%d.pdf`.

### One figure
> « The capital of France is » : pour un modèle de langage, ce ne sont pas 5 mots mais 5 tokens, espaces compris.

### The reader's question
> Comment s'entraîner au CKAD dans les conditions de l'examen, sur sa propre machine ?

### Personal story — only when real
Open with a personal story or a problem Xavier lived **only when Xavier provides it**. Use his facts, not reconstructed ones. Never invent lived details (a morning, a frustration, a family scene). Any personal sentence he has not confirmed goes in a comment:
```markdown
<!-- À CONFIRMER (Xavier) : phrase personnelle proposée -->
```

**Avoid:**
- Staged contrasts ("X, ça va. Plusieurs X, c'est une autre histoire.")
- Dramatised context (setting a scene to build tension before saying what the thing is)
- Rhetorical pivots ("Alors je l'ai construit.", "So I built one.", "Et c'est là que...")
- Invented anecdotes or feelings presented as lived
- "In this article, we will..." / "Today I'm going to show you..."
- Vague, encyclopedic definitions ("Docker is a containerization platform...") — a definition must be concrete and say what the reader gets

## Closing Patterns

### Project articles
- Impact reflection: "Au quotidien, l'impact est tangible..."
- GitHub link + contribution invitation
- Vibecoding section (if applicable)

### Tutorials
- Checklist of what was accomplished
- "Félicitations !" / "Congratulations!"
- Next steps (2-3 bullet points)
- Resource links

### Tips/Quick posts
- Encouraging call to action: "N'hésitez pas à l'utiliser !"
- Brief wrap-up (1-2 sentences)

## Formatting Conventions

### Headings
- `##` for major sections (3-7 per article)
- `###` for subsections
- No `#` in body (title comes from frontmatter)
- Clear descriptive names, not generic ("L'outillage" not "Section 3")

### Bold
- Tool/framework names: **React**, **Firebase**, **Ansible**
- Key concepts: **approche DevOps**, **ATS-friendly**, **lecture seule**
- Action items in lists: **Créer le fichier**, **Installer**

### Code blocks
- Always specify language: ```bash, ```yaml, ```python, ```json, ```html
- Inline backticks for: file paths, commands, variable names, config keys
- Shell commands include comments when helpful

### Lists
- Bulleted for features, items, options
- Numbered for sequential steps ("Étape 1", "Étape 2" or "1.", "2.")
- Dash-style for brief points within narrative

### Horizontal rules
- `---` between major sections in longer articles
- Not overused — 2-4 per article max

### Emoji
- FR articles: no emoji (rare exceptions)
- EN articles: occasional in tutorial-style posts (not in project showcases)

## Technical Writing

### Code examples
- Provide working, copy-pasteable commands
- Use placeholder paths: `~/mon-projet/`, `~/my-project/`
- Include verification commands after installation steps
- Show expected output when helpful

### Prerequisites
- List at the start of tutorials
- Include version requirements
- Provide installation commands for missing tools

### Security
- Always mention security implications
- Emphasize read-only access, minimal permissions
- Show how to revoke access when applicable

## What to Avoid

- Academic or corporate tone
- "In this article, we will explore..."
- Generic introductions that never say what the thing is or why it matters
- Over-explaining concepts Claude already knows
- Excessive emoji in FR articles
- Mixing `tu` and `vous` in the same article
- Generic vibecoding sections — always be specific to the project
- Adding a `slug` field in frontmatter

## Style Evolution Notes

This section tracks adjustments based on user feedback. Update here when the user requests style changes.

- **2026-02**: Initial style guide created from 13 published articles
- Vibecoding sections are standard for all projects built with AI assistance
- FR articles trend toward longer, narrative-driven formats in 2025-2026
- **2026-12** (owner rule): no calendar dates and no chronology markers (« le 14 novembre », « trois semaines plus tard », « récemment ») in the prose; state facts naturally, keep a time marker only when the time relation is the point; the frontmatter `date` and a cited study's year are fine
