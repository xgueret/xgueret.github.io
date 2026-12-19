---
title: "Kandidat — I needed an application tracker, so I designed and deployed it the DevOps way"
date: "2026-03-31"
updatedDate: "2026-12-19"
author: "Xavier GUERET"
description: "I needed a tool to organize my job search in Guadeloupe. I designed it, built it with Claude Code, then deployed it on my homelab with a DevOps approach."
tags:
  - "Python"
  - "claude-code"
  - "Flask"
  - "Docker"
  - "ai"
  - "devops"
  - "automation"
  - "local-first"
categories:
  - "DevOps"
  - "Personal Projects"
  - "vibecoding"
image: "/images/posts/kandidat.png"
draft: false
---

## The starting point: job hunting in Guadeloupe

In Guadeloupe, DevOps job openings are rare. I juggle the few local positions, remote offers and unsolicited applications. Every lead counts: I have to follow up at the right time and tailor my CV to each offer. With plain notes, I ended up losing track.

I wanted a tool that brings together applications, the companies I target, contacts and documents, and that helps me tailor my CV to each position. I decided to design it myself. I built it with [Claude Code](https://code.claude.com/docs), Anthropic's coding assistant, then deployed it on my [homelab](/en/blog/homelab/) with a DevOps approach: tests, continuous integration and automated deployment.

That tool is called Kandidat.

---

## What Kandidat does

Kandidat is a web application I host myself. My data stays on my machines, in a PostgreSQL database in production and SQLite during development.

### Tracking applications

A dashboard lists my applications, which I can filter and sort by status, type, priority or category. Each application has its own page, with its status history, Markdown notes and attached files: CV, cover letter, job offer. Statuses follow a defined path, from draft to archived, through sent, followed up and interview.

### Companies and contacts

I keep a list of the companies I'm interested in, grouped by category (large groups, IT consulting firms, recruitment agencies, associations), with their contacts. Kandidat can fill in a company page: it searches the web with [Tavily](https://tavily.com/), then a language model picks out what matters.

### Tailoring the CV with AI

This is the feature that motivated me the most. From a reference CV, Kandidat produces a version tailored to the position and the company. The language model is my choice: Claude, through the [Anthropic API](https://docs.anthropic.com/), or a local model served by [Ollama](https://ollama.com/). The tailored CV exports to PDF or Word, with a layout that recruiters' screening software can read.

### Search and statistics

Search covers both the database and the Markdown files. A statistics page breaks applications down by status, type, priority and company category.

---

## How the application is built

The application is organized in layers that are easy to follow:

```
Interface (Jinja2 templates, CSS and JavaScript without a framework)
        │
  APIFlask (HTML pages + REST API)
        │
  Services (business logic, Pydantic validation)
        │
  SQLAlchemy (SQLite in dev / PostgreSQL in prod)
```

### Server side

The server is written in Python with [APIFlask](https://apiflask.com/), a layer on top of [Flask](https://flask.palletsprojects.com/) that generates the REST API documentation. SQLAlchemy handles database access and Pydantic validates the data. Every language model provider goes through the same interface: adding one means writing two methods.

### Interface side

Pages are rendered by the server, with hand-written CSS and JavaScript and no framework. The interface adapts to mobile and offers four color themes.

### An MCP server, since removed

Kandidat also had an [MCP](https://modelcontextprotocol.io/) (Model Context Protocol) server, which let you drive the application in natural language from Claude Code or from an agent. My Hermes agent used it for an [automated job watch](/en/blog/hermes_veille_emploi_kandidat/). Once no tool used it anymore, I removed it from the repository. The REST API is still there.

---

## The DevOps approach

I wanted to treat Kandidat like a real product, with checked code, tests, security analysis and automated deployment.

### Code quality

[Ruff](https://docs.astral.sh/ruff/) checks style and formatting. [Bandit](https://bandit.readthedocs.io/) looks for common security flaws. [pytest](https://docs.pytest.org/) runs the tests, and the repository reports 81% coverage. [pre-commit](https://pre-commit.com/) hooks run these checks before every commit.

### Documentation

I mostly document the *why* behind technical choices. The repository's `docs/` folder describes the architecture, configuration, deployment and development. Each important decision has its own record: why APIFlask rather than FastAPI, why a shared interface for language models, why PostgreSQL in production and SQLite in development. These answers are written in the repository, so I don't have to remember them.

### Continuous integration with GitLab CI

The [GitLab CI](https://docs.gitlab.com/ci/) pipeline has six stages:

| Stage | Purpose |
|-------|---------|
| **lint** | Style and formatting (Ruff) |
| **test** | Tests (pytest) |
| **security** | Security analysis (Bandit) |
| **build** | Builds the [Docker](https://www.docker.com/) image and pushes it to the registry |
| **release** | Versioned image, when I push a version tag |
| **bump** | Updates the image in the deployment repository |

### Deployment on the homelab

Kandidat runs in a Docker container on a virtual machine in my homelab, next to its PostgreSQL database. The homelab is the one that fetches changes from Git:

1. I merge a change into the main branch. The CI builds a new image.
2. The `bump` stage writes this image into Kandidat's Compose file, kept in a separate deployment repository. It goes through a merge request, which it merges itself.
3. On the homelab, [Komodo](https://komo.do/) checks this repository every ten minutes and redeploys Kandidat when its Compose file has changed.

So the CI no longer connects to the machine that runs the application. I describe this setup, and how it measures up to the GitOps principles, in [my Komodo article](/en/blog/gitops_sans_kubernetes_komodo/).

### Infrastructure as Code

The configuration of the GitLab and GitHub repositories, such as branch protection and CI variables, is described with [Terraform](https://developer.hashicorp.com/terraform) and versioned.

---

## The role of vibecoding in this project

I built Kandidat largely through vibecoding with Claude Code. I described the feature I wanted, Claude wrote the code, I tested it and asked for fixes. Most of the server was built that way: routes, services, data models, validation and the status path.

It worked very well on the most repetitive parts: creating and editing applications and companies, validating data, converting the CV to Word, plugging in the language model providers. The MCP server had also been written largely by Claude Code.

On my side, I designed the product, chose the architecture, validated every technical choice and handled the DevOps part: the pipeline, then the deployment. What would have taken me weeks alone took a few days, with more tests and documentation than I would have written in the same time.

---

## What this project brings me

I use Kandidat every day for my job search. Building it also let me carry a project from end to end: start from a need, design the tool, build it with help from AI, test it, document it and run it on infrastructure I manage myself.

The code is on GitHub: [Kandidat](https://github.com/TiPunchLabs/kandidat).
