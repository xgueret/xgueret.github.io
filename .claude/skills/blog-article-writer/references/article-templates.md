# Article Templates

Three article types based on observed patterns. Choose the closest match, then adapt.

## Table of Contents
- [Type 1: Project Showcase](#type-1-project-showcase)
- [Type 2: Tutorial](#type-2-tutorial)
- [Type 3: Quick Tip](#type-3-quick-tip)
- [Vibecoding Section](#vibecoding-section)

## Type 1: Project Showcase

For: open-source projects, personal projects, tools built by Xavier.
Length: 800-2500 words. Categories: typically `Projets Personnels` / `Personal Projects`, plus `github` for open source and `vibecoding` when built with AI.

### Structure

```
## [Opening — plain]
What the project is, the problem it answers, why it matters to the reader.
Optionally one thesis sentence first. Origin story only if Xavier provides a real one
(see style guide, Opening Patterns).

## [What the project is]
Short description + link to repo/demo.
Key features as bullet list or narrative.

## [Technical deep-dive sections] (1-3 sections)
Architecture, design decisions, interesting technical details.
Use ### subsections for distinct topics.

## [Additional context] (optional)
Community contributions, integrations, deployment, customization.

## Le rôle du vibecoding dans ce projet
Specific description of AI assistance in this project.

## [Impact / Conclusion]
Real-world usage, lessons learned, or future plans.
Link to repository.
```

### Example openings (FR)
Published openings. The personal ones are real stories Xavier told; reuse that shape only with a real story he provides — otherwise open plainly (style guide, Opening Patterns).
- "Quand j'ai commencé à préparer la certification CKAD, j'ai vite constaté un manque..."
- "À la maison, on avait un problème classique..."
- "Ce projet est né de l'idée de transformer mon CV en template HTML..."
- "Comme beaucoup de gens dans le milieu, j'ai un vieux PC qui traîne..."

### Example openings (EN)
- "When I started preparing for the CKAD certification, I quickly noticed a gap..."
- "At home, we had a classic problem..."
- "This project started from the idea of turning my CV into an HTML template..."
- "Like many folks in the field, I had an old PC gathering dust..."

## Type 2: Tutorial

For: step-by-step guides, installation procedures, configuration walkthroughs.
Length: 800-3500 words. Categories: typically `Tutoriels` / `Tutorials`, plus the topic (`DevOps`, `Intelligence Artificielle`…).

### Structure

```
## [What you'll build / learn]
Value proposition. What the reader gets out of this.
Prerequisites list.

## [Part/Step 1: Setup] (with time estimate if relevant)
### Step 1.1
### Step 1.2

## [Part/Step 2: Configuration]
### Step 2.1
### Step 2.2

## [Part/Step 3: Usage / Testing]
Practical examples, expected output.

## [Security / Best practices] (if relevant)

## [Troubleshooting] (if relevant)
Common problems and solutions.

## [Conclusion / Checklist]
What was accomplished. Next steps. Resource links.
```

### Conventions
- Number steps consistently: "Étape 1" / "Step 1" or "Partie 1" / "Part 1"
- Include time estimates for longer tutorials: "(15 minutes)"
- Always show verification commands after installation
- Provide copy-pasteable code blocks
- End with checklist or "Félicitations !" / "Congratulations!"

## Type 3: Quick Tip

For: single-concept posts, tool discoveries, quick solutions.
Length: 300-800 words. Categories: typically `Tutoriels` / `Tutorials`, plus the topic.

### Structure

```
## [Opening — plain]
What the tool does and the problem it solves, in 1-2 sentences.
A personal anecdote ("Ce matin, j'ai...") only if Xavier provides a real one.

## [What is the tool / concept]
Brief explanation (1 paragraph).

## [How to use it]
Code example with explanation.

## [Conclusion]
1-2 sentences encouraging the reader.
```

### Example (FR)
> Ce matin, j'ai scanné plusieurs feuilles d'un dossier en un seul fichier PDF. Cet outil s'est révélé être un allié précieux...

## Vibecoding Section

Add this section to any article where the project was built with AI coding tools. Place it near the end, before the conclusion or impact section.

### FR Template
```markdown
## Le rôle du vibecoding dans ce projet

[Project name] a été [construit/développé] [entièrement/en grande partie/partiellement] en vibecoding avec Claude Code. [Specific description of what was built with AI]. [Description of the human's role: expertise, validation, architecture, creative decisions]. [Honest assessment of impact on timeline/quality].
```

### EN Template
```markdown
## The role of vibecoding in this project

[Project name] was [built/developed] [entirely/largely/partially] through vibecoding with Claude Code. [Specific description of what was built with AI]. [Description of the human's role: expertise, validation, architecture, creative decisions]. [Honest assessment of impact on timeline/quality].
```

### Rules
- Be specific to the project — mention actual features, components, technologies
- Be honest about what the human contributed vs what AI generated
- Mention Claude Code by name (the tool used)
- Include concrete impact: "What would have taken weeks was completed in days"
- Never write a generic paragraph — every vibecoding section must be unique to the article
