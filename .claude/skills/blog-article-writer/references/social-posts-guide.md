# Social Posts Style Guide

Generate LinkedIn and X (Twitter) posts to promote articles published on the blog. Article URLs: `https://xgueret.tipunchlabs.fr/blog/<slug>/` (FR) and `https://xgueret.tipunchlabs.fr/en/blog/<slug>/` (EN).

## Table of Contents
- [General Voice](#general-voice)
- [LinkedIn Post (FR)](#linkedin-post-fr)
- [X Posts (FR + EN)](#x-posts-fr--en)
- [Hashtag Strategy](#hashtag-strategy)
- [Output Format](#output-format)

## General Voice

Xavier's social media voice mirrors his blog: **pragmatic engineer sharing what he builds and why**. The tone is:
- Direct and concrete — lead with what was built or solved, not with a vague hook
- Personal without being self-promotional — "j'ai construit" not "je suis fier de vous présenter"
- Technical credibility through specifics — name the tools, the stack, the approach
- No engagement bait — no "Agree?" / "Thoughts?" / "Like if you..." / "🚀🔥💡" spam
- Honest about AI usage — mention vibecoding naturally when relevant

What to **avoid**:
- LinkedIn "broetry" (one-sentence paragraphs for fake suspense)
- Empty hype words: "game-changer", "revolutionize", "incredible journey"
- Clickbait openings: "I did something crazy...", "You won't believe..."
- Excessive emoji (1-3 max, functional not decorative)
- Generic calls to action: "What do you think?" at the end of every post

## LinkedIn Post (FR)

### Format
- **Length**: 800-1300 characters (LinkedIn truncates at ~210 chars on mobile, full post visible on click)
- **Language**: French only
- **Structure**:
  1. **Opening** (1-2 lines) — what it is and the problem it answers, stated plainly; personal context only when real
  2. **What was built** (2-3 lines) — concrete description with key features
  3. **Technical highlight** (2-3 lines) — one interesting technical detail or approach
  4. **Link** — direct link to the article
  5. **Hashtags** — 3-5 relevant hashtags, see [Hashtag Strategy](#hashtag-strategy)

### Style rules
- Use "j'ai" / "je" for personal context — same as blog
- Short paragraphs (2-3 sentences max), separated by line breaks
- Bold (`**text**`) sparingly for key terms (LinkedIn renders markdown bold)
- One emoji max per paragraph, at the start — functional, not decorative
- End with the article link, not a question
- Mention the tech stack concisely
- If the project uses vibecoding, mention it in one sentence — don't make it the focus

### Template

```
[Personal context — 1-2 sentences anchoring the motivation]

[What was built — concrete, specific. Name the project.]

[Technical highlight — one interesting detail: architecture choice, DevOps pipeline, AI integration, etc.]

[Optional: vibecoding mention — one sentence, honest]

📝 Article complet : [URL]

#hashtag1 #hashtag2 #hashtag3
```

### Example (project showcase)

```
Chercher un emploi en Guadeloupe dans le DevOps, c'est jongler entre des dizaines de candidatures, relances et CV à adapter. Mon tableur ne suffisait plus.

J'ai construit **Kandidat** — une application web locale de suivi de candidatures avec adaptation de CV par IA (Claude ou Ollama), gestion d'entreprises cibles, et recherche full-text.

Le projet est déployé sur mon homelab via un pipeline GitLab CI complet : lint, tests (81% de couverture), build Docker, déploiement Ansible. Tout est documenté et versionné, y compris l'infra (Terraform).

📝 Article complet : https://xgueret.tipunchlabs.fr/blog/kandidat/

#DevOps #Python #OpenSource #Guadeloupe #IA
```

## X Posts (FR + EN)

### Format
- **Length**: 250-280 characters max (leave room for link)
- **Languages**: One post in FR, one in EN
- **Structure**: Hook + what + link + hashtags (all in one shot)

### Style rules
- Dense and punchy — every word earns its place
- Lead with the concrete thing built, not with "I wrote an article about..."
- Technical specifics make it stand out: mention the stack or an interesting detail
- 2-3 hashtags max (X penalizes hashtag spam)
- No emoji or 1 max
- The article link counts ~23 chars (t.co shortening)

### FR template

```
[What was built — one concrete sentence with key tech detail]

[Article link]

#hashtag1 #hashtag2
```

### EN template

```
[Same content, natural English — not literal translation]

[Article link]

#hashtag1 #hashtag2
```

### Example (FR)

```
J'ai construit Kandidat — un tracker de candidatures local avec adaptation de CV par IA, pipeline CI/CD GitLab et déploiement Ansible sur mon homelab.

https://xgueret.tipunchlabs.fr/blog/kandidat/

#DevOps #Python #OpenSource
```

### Example (EN)

```
Built Kandidat — a local job application tracker with AI-powered CV adaptation, GitLab CI/CD pipeline, and Ansible deployment to my homelab.

https://xgueret.tipunchlabs.fr/en/blog/kandidat/

#DevOps #Python #OpenSource
```

## Hashtag Strategy

### LinkedIn (3-5 hashtags)
Pick from these categories:
- **Domain**: #DevOps, #SRE, #CloudNative, #InfraAsCode
- **Tech stack**: #Python, #Docker, #Kubernetes, #Ansible, #Terraform, #React, #TypeScript
- **Concepts**: #OpenSource, #LocalFirst, #IA, #Automation, #CICD
- **Personal brand**: #Guadeloupe, #Homelab, #Vibecoding
- **Job-related** (when relevant): #RechercheDEmploi, #DevOpsEngineer

Rules:
- Always include the primary technology
- Add #Guadeloupe for locally-anchored articles
- Add #OpenSource for GitHub projects
- Add #IA or #AI when AI/LLM is a core feature

### X (2-3 hashtags)
- Fewer hashtags, more focused
- Same tags but pick only the 2-3 most relevant
- EN posts use English hashtags (#AI not #IA, #Automation not #Automatisation)

## Output Format

Generate the posts in a single file at `/tmp/<slug>-social-posts.md`:

```markdown
# Social Posts — <article-title>

## LinkedIn (FR)

<post content>

## X — FR

<post content>

## X — EN

<post content>
```
