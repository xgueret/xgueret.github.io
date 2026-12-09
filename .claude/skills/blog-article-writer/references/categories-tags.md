# Categories & Tags Reference

Categories and tags used on the blog, with FR↔EN equivalents.

## Table of Contents
- [Categories](#categories)
- [Tags](#tags)
- [Assignment Rules](#assignment-rules)

## Categories

### Source of truth

The allowed categories are the FR/EN pairs in `CATEGORY_PAIRS` (`src/i18n/categories.ts`). Category slugs are the lowercased names, so a category that differs between FR and EN must be listed there, or the language switcher links to a 404. The build fails (`assertCategoriesMapped`) when a published post uses a category with no pair. Adding a pair is a site-code change: ask the user first.

### Bilingual Mapping

| FR | EN | When to use |
|----|-----|-------------|
| `Tutoriels` | `Tutorials` | Step-by-step technical how-to (the most used category) |
| `Projets Personnels` | `Personal Projects` | Personal side projects |
| `Intelligence Artificielle` | `Artificial Intelligence` | AI/LLM-focused content |
| `DevOps` | `DevOps` | DevOps practices, CI/CD, infrastructure |
| `vibecoding` | `vibecoding` | Project built with AI coding tools (Claude Code, Codex, Cursor) |
| `github` | `github` | Open-source project hosted on GitHub |
| `Du token au chatbot` | `From Token to Chatbot` | Series category (LLM course) |
| `Hermes Agent` | `Hermes Agent` | Series category |
| `Culture et IA` | `Culture and AI` | Series category |

Current usage counts (the command reads only the `categories:` list of each post's frontmatter):

```bash
awk 'FNR==1{n=0} /^---$/{n++; next} n==1 && /^[A-Za-z]/{f=($0 ~ /^categories:/)} n==1 && f && /^  - /' src/content/posts/fr/*.md | sort | uniq -c | sort -rn
```

### Multi-category Articles

Articles have 1-4 categories, typically a type plus a topic. Examples:
- **email_analysis_assistant**: `Tutoriels`, `Intelligence Artificielle`, `vibecoding`
- **llm-02-attention-comment-les-mots-se-parlent**: `Du token au chatbot`, `Tutoriels`, `Intelligence Artificielle`
- **ckad-dojo**: `github`, `vibecoding`

## Tags

### Tag Inventory (sample)

A sample of tags in use, not a complete list. For the live list (reads only the `tags:` list of each post's frontmatter):

```bash
awk 'FNR==1{n=0} /^---$/{n++; next} n==1 && /^[A-Za-z]/{f=($0 ~ /^tags:/)} n==1 && f && /^  - /' src/content/posts/fr/*.md | sort | uniq -c | sort -rn
```

#### Infrastructure & DevOps
| Tag | Case | Used in |
|-----|------|---------|
| `Docker` | PascalCase | portainer, openwebui_llama3 |
| `Terraform` | PascalCase | managerepo |
| `Ansible` | PascalCase | localcompute, ansible_bash |
| `ansible` | lowercase | ansible_bash, pre_commit_hook |
| `Proxmox` | PascalCase | homelab |
| `Cloud-Init` | PascalCase | homelab |
| `Kubernetes` | PascalCase | ckad-dojo |
| `CKAD` | UPPERCASE | ckad-dojo |
| `HomeLab` | PascalCase | homelab |
| `IaC` | Mixed | homelab |
| `IAC` | UPPERCASE | managerepo |
| `SSL` | UPPERCASE | portainer |
| `Portainer` | PascalCase | portainer |
| `devops` | lowercase | cv_converter |

#### Languages & Frameworks
| Tag | Case | Used in |
|-----|------|---------|
| `Python` | PascalCase | managerepo, localcompute, vscode_continue |
| `python` | lowercase | cv_converter |
| `Bash` | PascalCase | localcompute, ckad-dojo |
| `bash` | lowercase | ansible_bash |
| `React` | PascalCase | good-points |
| `TypeScript` | PascalCase | good-points |
| `Firebase` | PascalCase | good-points |
| `Tailwind CSS` | Title Case | good-points |
| `html` | lowercase | cv_converter |

#### AI & Tools
| Tag | Case | Used in |
|-----|------|---------|
| `Ollama` | PascalCase | openwebui_llama3, vscode_continue |
| `LLaMA 3` | Mixed | openwebui_llama3, vscode_continue |
| `Open-WebUI` | Hyphenated | openwebui_llama3 |
| `VSCode` | PascalCase | vscode_continue |
| `Continue` | PascalCase | vscode_continue |
| `StarCoder 2` | Title Case | vscode_continue |
| `DeepSeek Coder v2` | Mixed | vscode_continue |
| `claude-code` | lowercase-hyphen | email_analysis_assistant |

#### Concepts
| Tag | Case | FR variant | EN variant |
|-----|------|-----------|-----------|
| `tutoriel` | lowercase | FR | — |
| `tutorial` | lowercase | — | EN |
| `automatisation` | lowercase | FR | — |
| `automation` | lowercase | — | EN |
| `productivité` | lowercase | FR | — |
| `productivity` | lowercase | — | EN |
| `ia` | lowercase | FR | — |
| `ai` | lowercase | — | EN |
| `tips` | lowercase | same | same |
| `linux` | lowercase | same | same |
| `cv` | lowercase | same | same |
| `ats` | lowercase | same | same |
| `local-first` | lowercase-hyphen | same | same |
| `pre-commit` | lowercase-hyphen | same | same |
| `auto-completion` | lowercase-hyphen | same | same |
| `argcomplete` | lowercase | same | same |
| `ansible-vault` | lowercase-hyphen | same | same |
| `gmail-api` | lowercase-hyphen | same | same |
| `Open Source` | Title Case | same | same |
| `PWA` | UPPERCASE | same | same |
| `GitHub` | PascalCase | same | same |
| `Automation` | PascalCase | same | same |
| `integrations/github` | path-style | same | same |

### FR↔EN Tag Translation

Most tags are identical in both languages. Exceptions:

| FR | EN |
|----|-----|
| `tutoriel` | `tutorial` |
| `automatisation` | `automation` |
| `productivité` | `productivity` |
| `ia` | `ai` |

## Assignment Rules

### Category Assignment

1. **Is it a step-by-step guide?** → `Tutoriels` / `Tutorials`
2. **Is it a personal side project?** → `Projets Personnels` / `Personal Projects`
3. **Is it an open-source project on GitHub?** → add `github`
4. **Is it about AI/LLMs?** → add `Intelligence Artificielle` / `Artificial Intelligence`
5. **Is it about DevOps practices?** → add `DevOps`
6. **Was it built with AI coding tools?** → add `vibecoding`
7. **Is it an episode of a series that has its own category?** → add the series category (and set `series`/`seriesOrder`, see SKILL.md)
8. **None fits?** → propose a new category to the user, with its FR/EN pair for `CATEGORY_PAIRS`

Typical combos:
- Open-source project built with AI → `Projets Personnels` + `github` + `vibecoding`
- Tutorial about AI tools → `Tutoriels` + `Intelligence Artificielle`
- Series episode → series category + `Tutoriels` + topic

### Tag Assignment

1. **Use existing tags** when possible (check inventory above)
2. **Match case** of existing tags (e.g. `Kubernetes` not `kubernetes`)
3. **3-7 tags** per article
4. **Include**: main technology, language, framework, key concept
5. **Translate** generic FR tags to EN (tutoriel→tutorial, ia→ai)
6. **Keep tool names** identical in both languages (Docker, React, Ansible)
