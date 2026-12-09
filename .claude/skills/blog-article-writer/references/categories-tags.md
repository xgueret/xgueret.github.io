# Categories & Tags Reference

Complete mapping of all categories and tags used on xgueret.github.io, with FR↔EN equivalents.

## Table of Contents
- [Categories](#categories)
- [Tags](#tags)
- [Assignment Rules](#assignment-rules)

## Categories

### Bilingual Mapping

| FR | EN | When to use |
|----|-----|-------------|
| `github` | `github` | Open-source project hosted on GitHub |
| `tutorial` | `tutorial` | Step-by-step technical how-to |
| `vibecoding` | `vibecoding` | Project built with AI coding tools (Claude Code, Cursor, Copilot) |
| `linux` | `linux` | Linux-specific tips or tools |
| `ansible` | `ansible` | Ansible-focused content |
| `Tutoriels` | `Tutorials` | Broad tutorial category (used for multi-part guides) |
| `Intelligence Artificielle` | `Artificial Intelligence` | AI/ML-focused content |
| `Guides Pratiques` | `Practical Guides` | Hands-on practical guides |
| `Développement` | `Development` | Software development topics |
| `DevOps` | `DevOps` | DevOps practices, CI/CD, infrastructure |
| `Projets Personnels` | `Personal Projects` | Personal side projects |

### Category Usage (by frequency)

1. **github** (4 articles): managerepo, localcompute, homelab, good-points, ckad-dojo
2. **tutorial** (4 articles): portainer, openwebui_llama3, pre_commit_hook, vscode_continue_ollama
3. **vibecoding** (4 articles): email_analysis_assistant, good-points, cv_converter, ckad-dojo
4. **linux** (1): pdfseparate
5. **ansible** (1): ansible_bash_autocompletion
6. **Tutoriels/Tutorials** (1): email_analysis_assistant
7. **Intelligence Artificielle/Artificial Intelligence** (1): email_analysis_assistant
8. **Guides Pratiques/Practical Guides** (1): email_analysis_assistant
9. **Développement/Development** (1): cv_converter
10. **DevOps** (1): cv_converter
11. **Projets Personnels/Personal Projects** (1): cv_converter

### Multi-category Articles

Articles can have 1-4 categories. Examples:
- **email_analysis_assistant**: Tutoriels, Intelligence Artificielle, Guides Pratiques, vibecoding
- **cv_converter**: Développement, DevOps, Projets Personnels, vibecoding
- **good-points**: github, vibecoding
- **ckad-dojo**: github, vibecoding
- **pdfseparate**: linux (single category)

## Tags

### Complete Tag Inventory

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

1. **Is it a GitHub project?** → add `github`
2. **Is it a step-by-step guide?** → add `tutorial`
3. **Was it built with AI tools?** → add `vibecoding`
4. **Is it about AI/ML?** → add `Intelligence Artificielle` / `Artificial Intelligence`
5. **Is it about DevOps practices?** → add `DevOps`
6. **Is it a personal side project?** → add `Projets Personnels` / `Personal Projects`
7. **Is it about software development?** → add `Développement` / `Development`
8. **Is it Linux-specific?** → add `linux`
9. **Is it Ansible-specific?** → add `ansible`

Typical combos:
- Open-source project built with AI → `github` + `vibecoding`
- Tutorial about AI tools → `Tutoriels` + `Intelligence Artificielle` + `Guides Pratiques` + `vibecoding`
- DevOps personal project → `Développement` + `DevOps` + `Projets Personnels`

### Tag Assignment

1. **Use existing tags** when possible (check inventory above)
2. **Match case** of existing tags (e.g. `Kubernetes` not `kubernetes`)
3. **3-7 tags** per article
4. **Include**: main technology, language, framework, key concept
5. **Translate** generic FR tags to EN (tutoriel→tutorial, ia→ai)
6. **Keep tool names** identical in both languages (Docker, React, Ansible)
