# Image Prompt Generation Guide

Generate prompts for AI image tools to create article header images for xgueret.github.io.

## Table of Contents
- [Visual Identity](#visual-identity)
- [Dimensions & Format](#dimensions--format)
- [Prompt File Template](#prompt-file-template)
- [Tool-Specific Tips](#tool-specific-tips)
- [Examples from Existing Articles](#examples-from-existing-articles)

## Visual Identity

The site uses two main visual styles for header images:

### Style A: Flat Vector Illustration (most common)
- Clean flat design, vector-style
- Tech iconography: terminals, code editors, servers, shields, gears, pipelines, cloud icons
- Limited but vibrant color palette (2-4 accent colors)
- Conceptual/abstract representation of the topic
- No or minimal text on the image
- Professional, modern look
- Light or dark background depending on topic mood
- **Used for**: DevOps, tutorials, technical articles

### Style B: AI-Generated Illustration (for creative/fun projects)
- More whimsical, colorful, 3D or semi-realistic style
- Characters, scenes, storytelling elements
- Brighter palette, playful feel
- **Used for**: personal projects, family apps, non-technical topics

### Style C: Screenshot (rare)
- Actual screenshot of the tool/interface
- Used only when the tool's UI is the main selling point
- **Used for**: ckad-dojo (exam simulator interface)

## Dimensions & Format

These specs are the single reference; SKILL.md links here.

- **Format**: PNG
- **Aspect ratio**: 5:2 (landscape), the ratio of every recent header image
- **Size**: 1200x480 minimum; larger 5:2 sizes are fine (e.g. 2000x800)
- **File location**: `public/images/posts/<slug>.png`

## Prompt File Template

Every prompt file (`/tmp/<slug>-image-prompt.md`) follows this template:

```markdown
# Image Prompt — <article-title>

## Article subject
2-3 sentence summary of the article, to give the visual its context.

## Art direction
Chosen style (Style A / B / C) and why. Key visual elements taken from the article.

## Visual elements to include
- Element 1 (tied to the content)
- Element 2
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
1. [variation — different angle/emphasis]
2. [variation — alternative palette]
3. [variation — alternative composition]

## Technical specs
- Ratio: 5:2 (landscape)
- Target size: 1200x480px minimum
- Format: PNG
- No text on the image (except the project name if relevant)
- Destination: `public/images/posts/<slug>.png`
```

## Tool-Specific Tips

### Ideogram
- Best for: text integration if project name is needed on image
- Prompt format: descriptive, supports style tags
- Add: `--style design` for flat/vector results
- Good at: clean compositions, typography, icons

### Nano Banana
- Best for: quick flat illustrations
- Keep prompts short and descriptive
- Specify "flat vector illustration" explicitly
- Specify "no text" if text is unwanted

### Midjourney
- Best for: high-quality stylized illustrations
- Use `--ar 5:2` for correct aspect ratio
- Use `--style raw` for cleaner results
- Use `--v 6` or later
- Add `flat design, vector illustration, minimal` for Style A
- Add `--no text, words, letters` to avoid unwanted text

### DALL-E / ChatGPT
- Best for: natural language descriptions
- Be explicit about "flat vector illustration style"
- Mention "wide landscape format" or "banner format"
- Specify "no text overlay"

## Examples from Existing Articles

The ratios quoted in these reconstructions are those of the original images; new images use 5:2 (see Dimensions & Format).

### proxmox-homelab (Style A — flat vector, light bg)
Visual: house silhouette containing a robotic arm assembling a server, Proxmox logo floating above, code terminal on the left, desk lamp on the right, SSH label, git branch icons. Clean white/beige background with orange and teal accents.

Prompt reconstruction:
> Flat vector illustration of a home server lab. A house silhouette contains a red robotic arm assembling computer hardware, with a code terminal showing green text on the left. A Proxmox logo floats above. Desk lamp, SSH text, git branch icons as decorative elements. Clean minimal style, white background, orange and teal accent colors. No text. Wide banner format 5:2 ratio.

### cv-converter (Style A — flat vector, dark bg)
Visual: HTML document on left connected via CI/CD pipeline arrows to a laptop showing a professional CV on right. Dark navy blue background. Teal/green checkmark in center. Gears, code brackets, browser window as secondary elements.

Prompt reconstruction:
> Flat vector illustration of a document conversion pipeline. Left side shows an HTML document with gears, center shows a CI/CD pipeline with code brackets and a green checkmark, right side shows a laptop displaying a professional CV. Dark navy blue background. Teal and white accent colors. Clean flat design, no text. Wide banner 3:1 ratio.

### email-with-ia-clauded-code-gmail (Style A — flat vector, light bg)
Visual: Gmail envelopes scattered on left, a large red envelope in center with an AI circuit-brain chip, a code editor window on right showing colored code lines. Tags, charts, magnifying glass as decorative elements. Light gray background.

Prompt reconstruction:
> Flat vector illustration of AI email analysis. Scattered Gmail-style envelopes on the left, a large open red envelope in the center containing an AI brain circuit chip, a code editor window on the right showing syntax-highlighted code. Small decorative elements: bar charts, tags, magnifying glass, Gmail logo. Light gray background, red and teal accents. Clean minimal style. Wide banner 5:2 ratio.

### hook-pre-commit (Style A — flat vector, dark bg)
Visual: Large shield with padlock in center. Dark background with subtle tech patterns. Surrounding elements: door, key, Ansible rocket logo, terminal windows with colored status bars, code snippets, network nodes.

Prompt reconstruction:
> Flat vector illustration of code security. A large shield with a golden padlock at the center. Dark charcoal background. Surrounding elements: terminal windows with colored status bars (green/red/yellow), a rocket logo, a door with a key, network node diagram. DevOps security theme. Muted color palette with gold and teal accents. Wide banner 5:2 ratio.

### goodpoints (Style B — AI-generated 3D, colorful)
Visual: Children superheroes flying through clouds around a fairy-tale castle. Bright sky, whimsical 3D style, diverse children characters, playful robots. Very colorful, magical atmosphere.

Prompt reconstruction:
> 3D illustrated banner of diverse children as superheroes flying through fluffy clouds around a magical fairy-tale castle. Small friendly robots flying alongside. Bright blue sky, golden sunlight, whimsical and joyful atmosphere. Pixar-like 3D render style. Wide panoramic banner 4:1 ratio. Colorful, kid-friendly, magical.

## Color Palette Guidance

Based on existing images, match background to topic mood:
- **Light/white background**: general tutorials, tools, productivity
- **Dark navy/charcoal background**: security, DevOps, infrastructure
- **Bright colorful**: family, fun, creative projects

Accent colors commonly used:
- **Teal/cyan**: tech, code, modern tools
- **Orange/red**: automation, alerts, CI/CD
- **Green**: success, validation, nature
- **Gold/yellow**: security, achievements, badges
