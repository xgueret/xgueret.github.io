---
title: "GitOps without Kubernetes: my hands-on experience with Komodo in my homelab"
date: "2026-12-18"
author: "Xavier GUERET"
description: "Komodo deploys an app in my homelab from a Git repository, with Docker Compose and no Kubernetes. I hold this real setup up against the four OpenGitOps principles: what holds, what only partly holds, and what the loop does not see."
tags:
  - "GitOps"
  - "Komodo"
  - "Docker"
  - "HomeLab"
  - "GitLab-CI"
  - "Renovate"
categories:
  - "DevOps"
  - "Personal Projects"
  - "vibecoding"
image: "/images/posts/gitops_sans_kubernetes_komodo.png"
imageAlt: "Illustration: on the left, a Git repository history and a file; on the right, a Docker host with four containers; a green arrow runs from the host to the repository, the pull; at the bottom, a dashed line runs back from the host towards the repository and breaks off at a cross"
draft: false
toc: true
---
In my homelab, a virtual machine runs my Docker containers. I wanted to manage them with a GitOps approach, without setting up a Kubernetes cluster for it. So I put [Komodo](https://komo.do/) in place, an open source tool that deploys and monitors Docker containers. It deploys my app [kandidat](/en/blog/kandidat/) from a Docker Compose file kept in a Git repository.

The open question is whether what I built really deserves the name GitOps. To answer it, I describe the setup and a real deployment, then I hold them up against the four [OpenGitOps](https://opengitops.dev/) principles. Of the four, one is met, two are partly met and the last one is not.

## GitOps: the four principles

The [OpenGitOps](https://opengitops.dev/) project, hosted by the CNCF, defines GitOps with four principles ([version 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md)):

1. **Declarative**: you describe the desired state of the system, not the steps to get there.
2. **Versioned and Immutable**: that desired state is stored with its full history, and cannot be rewritten.
3. **Pulled Automatically**: an agent fetches that desired state from the source by itself.
4. **Continuously Reconciled**: the agent watches what is actually running and brings it back to the desired state when it drifts.

The [glossary](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md) adds two requirements that matter here: the content of Git must be **enough to recreate the system**, and the agent must react to **any divergence**, whether it comes from a new commit or from a change made on the side.

None of the principles mentions Kubernetes. [Argo CD](https://argo-cd.readthedocs.io/) and [Flux](https://fluxcd.io/) are the best-known tools, but nothing prevents applying these principles to Docker Compose. In my homelab, GitOps sits next to other kinds of automation, which are worth telling apart:

| Notion | In my homelab |
|---|---|
| Infrastructure as Code | **Terraform**: VMs, GitLab project |
| Configuration as Code | **Ansible**: the host, Komodo itself |
| CI | builds the app image |
| Push-based CD | the former Ansible deployment |
| Pull-based GitOps | Komodo, for kandidat |

## The setup in my homelab

Komodo answers my need: it can deploy a Docker Compose project from a Git repository, and redeploy it when the repository changes. I did not compare it with other solutions before adopting it; this article does, after the fact, the evaluation I had not done.

Komodo runs on that same virtual machine, as three containers: **Komodo Core** (the web UI and the scheduler), its **MongoDB** database, and **Komodo Periphery**, the agent that runs Docker commands. Komodo itself is installed by an **Ansible** role I run by hand, and the Git repository is created by **Terraform**.

<figure class="tp-diagram">
<svg viewBox="0 0 340 600" role="img" aria-labelledby="fig1-title fig1-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig1-title">Architecture: from the app's CI to the containers</title>
<desc id="fig1-desc">Top to bottom. The app's CI builds the image, then opens and merges a merge request on the homelab-gitops repository, which holds one compose.yaml per stack. On the Docker host, Komodo Core, with its MongoDB database, reads that repository every ten minutes through a scheduled procedure: the arrow goes from Komodo to Git, it is a pull. Komodo Core hands the deployment to Komodo Periphery, which runs docker compose up -d. The app container and its database container are the result. At the bottom, outside the loop and run by hand: Terraform creates the GitLab project and the read token, and Ansible deploys Komodo itself.</desc>
<defs><marker id="fig1-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker><marker id="fig1-arrow-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor" class="tp-acc"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="320" height="56" rx="6"/>
<rect x="10" y="100" width="320" height="56" rx="6" class="tp-acc"/>
<rect x="4" y="200" width="332" height="300" rx="10" stroke-dasharray="5 4" class="tp-dim"/>
<rect x="20" y="234" width="300" height="56" rx="6"/>
<rect x="20" y="324" width="300" height="56" rx="6"/>
<rect x="20" y="414" width="300" height="70" rx="6"/>
<rect x="10" y="516" width="320" height="76" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none">
<line x1="60" y1="66" x2="60" y2="96" marker-end="url(#fig1-arrow)"/>
<line x1="170" y1="232" x2="170" y2="160" stroke-width="2" class="tp-acc" marker-end="url(#fig1-arrow-acc)"/>
<line x1="170" y1="290" x2="170" y2="320" marker-end="url(#fig1-arrow)"/>
<line x1="170" y1="380" x2="170" y2="410" marker-end="url(#fig1-arrow)"/>
</g>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="34" font-weight="600">App CI</text>
<text x="22" y="54">builds the image, merges the MR</text>
<text x="70" y="86" class="tp-dim">merged MR</text>
<text x="22" y="124" font-weight="600">homelab-gitops repository</text>
<text x="22" y="144">one compose.yaml per stack</text>
<text x="180" y="186" class="tp-acc">pull, every 10 min</text>
<text x="14" y="222" class="tp-dim">Docker host (local network)</text>
<text x="32" y="258" font-weight="600">Komodo Core + MongoDB</text>
<text x="32" y="278">scheduled procedure, state</text>
<text x="32" y="348" font-weight="600">Komodo Periphery</text>
<text x="32" y="368">docker compose up -d</text>
<text x="32" y="440" font-weight="600">Containers</text>
<text x="32" y="460">app + database</text>
<text x="22" y="538" class="tp-dim">Outside the loop, run by hand:</text>
<text x="22" y="560">Terraform: GitLab project, read token</text>
<text x="22" y="580">Ansible: deploys Komodo</text>
</g>
</svg>
<figcaption>Figure 1. The only arrow from the host to Git is a pull. Ansible and Terraform stay outside the loop: I run them myself.</figcaption>
</figure>

The `homelab-gitops` repository holds one folder per app, with its `compose.yaml` file. Komodo calls each of these Docker Compose projects a *Stack*. Only one app goes through Komodo: kandidat, my job application tracker.

### From push-based to pull-based deployment

At first, kandidat's deployment was pushed: a CI job ran an Ansible playbook against the host. With Komodo, it is the other way round. A Komodo **procedure**, a scheduled task, runs every ten minutes and redeploys the app if its Compose file has changed in Git ([procedures documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)). Its export, trimmed to the essentials:

```toml
[[procedure]]
name = "gitops-reconcile"
config.schedule = "0 */10 * * * *"   # every ten minutes

[[procedure.config.stage]]
executions = [{ execution.type = "BatchDeployStackIfChanged", execution.params.pattern = "kandidat" }]
```

Komodo is not exposed to the Internet, and does not need to be: it fetches the changes itself, nobody has to notify it. The UI keeps a trace of every run.

![Updates panel of the gitops-reconcile procedure in the Komodo UI: three successful "Run Procedure" runs, at 19:00, 19:10 and 19:20](/images/posts/gitops_sans_kubernetes_komodo-procedure.png)

## A real deployment, end to end

Here is an excerpt of kandidat's Compose file, trimmed to the lines that matter here and anonymized:

```yaml
services:
  kandidat:
    image: registry.example.com/kandidat:<sha>   # updated by the app's CI
    environment:
      SECRET_KEY: "${SECRET_KEY}"                # value supplied by Komodo
  db:
    image: postgres:17.11@sha256:<digest>        # version and digest pinned
```

No secret lives in the repository. The secrets are stored in Komodo, as secret variables, and Komodo writes them to a `.env` file on the host at deploy time.

An update of kandidat goes like this:

1. I merge a change into the kandidat repository. The CI builds the new image.
2. A job in that CI updates the image tag in the `compose.yaml` of the `homelab-gitops` repository, through a merge request merged automatically. It never contacts Komodo.
3. On the procedure's next run, Komodo sees that the file has changed and runs `docker compose up -d`.
4. Docker recreates the app container. The database, unchanged, is left alone.

On the last deployment I checked, the container was recreated **eight minutes and twenty seconds** after the merge, and the database did not restart.

Third-party images, like Postgres, take another path. They are pinned to a precise version, and a **Renovate** job opens a merge request every week when a new minor version comes out. It is never merged automatically, because in this repository every merge triggers a deployment.

---

## The four principles, one by one

### Declarative: partly met

The containers are described in `compose.yaml`. But what makes the loop run is in no repository: the *Stack* (which repository, which server), the scheduled procedure and the secret variables. I created them in Komodo's UI, and they live in its database. So Git is not enough to recreate the system: if I lose that database with no backup, I redo those settings by hand.

### Versioned and Immutable: partly met

Every change to `compose.yaml` has its commit, and going back is a `git revert`. The main branch's history cannot be rewritten.

Three limits, though. A maintainer can push directly to the main branch, without a merge request: in practice everything goes through merge requests, but nothing enforces it. The kandidat image is referenced by a tag, which could in theory be overwritten in the registry, while Postgres is pinned by its digest. And the settings made in Komodo have no history.

### Pulled Automatically: met

Komodo, on my local network, reads the repository every ten minutes, with read-only access. Nobody outside can write to the host.

One caveat: for the observed deployment, I did not read the Komodo trace that would name the procedure as its author. The eight-minute delay and the absence of any other trigger point to it, without proving it. The price of this model is precisely that delay: up to ten minutes between a merge and a deployment.

### Continuously Reconciled: not met

I read the [code of the action in use](https://github.com/moghtech/komodo/blob/v2.3.4/bin/core/src/api/execute/stack.rs), in the Komodo version I run. It compares the Compose file in Git with the one Komodo deployed last time. If they match, it stops. What is actually running on the host never enters the comparison.

So Komodo reacts to a **change in Git**, not to a **drift on the host**. And that is precisely what the fourth principle asks for.

| Principle | Level |
|---|---|
| Declarative | Partly met |
| Versioned and Immutable | Partly met |
| Pulled Automatically | Met |
| Continuously Reconciled | Not met |

---

## What the loop does not see

<figure class="tp-diagram">
<svg viewBox="0 0 340 352" role="img" aria-labelledby="fig2-title fig2-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig2-title">What the Komodo procedure compares</title>
<desc id="fig2-desc">Three stacked boxes. At the top, Git: compose.yaml, the desired state. In the middle, the Komodo database: the contents recorded at the last deployment. A solid double arrow links the two: this is the only comparison, made every ten minutes; if they differ, Komodo redeploys. At the bottom, the running containers. Komodo observes their status, shown by a dashed line, but that observation does not feed the decision to deploy: a container stopped by hand, an orphan container or a file edited on the host trigger nothing.</desc>
<defs><marker id="fig2-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker><marker id="fig2-arrow-acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor" class="tp-acc"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="320" height="56" rx="6"/>
<rect x="10" y="124" width="320" height="56" rx="6"/>
<rect x="10" y="246" width="320" height="96" rx="6" class="tp-dim"/>
</g>
<line x1="40" y1="70" x2="40" y2="120" stroke="currentColor" stroke-width="2" class="tp-acc" marker-start="url(#fig2-arrow-acc)" marker-end="url(#fig2-arrow-acc)"/>
<line x1="40" y1="184" x2="40" y2="242" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 4" class="tp-dim"/>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="34" font-weight="600">Git</text>
<text x="22" y="54">compose.yaml: the desired state</text>
<text x="56" y="92" class="tp-acc">only comparison:</text>
<text x="56" y="110" class="tp-acc">different? redeploy</text>
<text x="22" y="148" font-weight="600">Komodo database</text>
<text x="22" y="168">contents of the last deployment</text>
<text x="56" y="218" class="tp-dim">status observed, not compared</text>
<text x="22" y="270" font-weight="600">Running containers</text>
<text x="22" y="292">stopped by hand: nothing</text>
<text x="22" y="312">orphan: nothing</text>
<text x="22" y="332">file edited on the host: nothing</text>
</g>
</svg>
<figcaption>Figure 2. The procedure compares Git with what Komodo deployed, not with what is running. Whatever drifts on the container side has no effect until Git changes.</figcaption>
</figure>

**Observed: a forgotten container.** I removed a service that was no longer needed from `compose.yaml`. Komodo did redeploy, but the removed container kept running: by default, Docker Compose leaves containers that are no longer declared in place, with a mere warning ([`--remove-orphans` option](https://docs.docker.com/compose/how-tos/environment-variables/envvars/#compose_remove_orphans)). I had it removed by hand.

**Observed: commits with no effect are not pulled.** Commits that only touched the repository's documentation never reached the host: with no change to the Compose file, Komodo does nothing.

**Deduced from the code, not tested: a stopped container stays stopped.** If I stop kandidat by hand, Git does not change, and Komodo does nothing. Docker restarts a container that crashes, and restarts the containers when it restarts itself, but not a container stopped on purpose.

**Deduced from the code, not tested: a manual change on the host.** If I edit the Compose file directly on the host, Komodo does not see it. The change stays in place until the next deployment.

Komodo does show the containers' state in its UI. But that information feeds the display and the alerts, not the decision to redeploy, and no alert was configured when I set up the procedure. For comparison, [Argo CD](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) can correct this kind of drift, but only if you turn on its `selfHeal` and `prune` options, which are off by default. With Kubernetes too, continuous reconciliation has to be turned on.

### What I could add

None of what follows is in place.

- **Add `--remove-orphans`** to the deployment, so that containers removed from the file go away with it.
- **Describe Komodo's settings in Git**, with its [Resource Syncs](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/sync-resources.md). It is the direct answer to the first principle.
- **Force a redeployment every night**, even with no change in Git, which would restart a stopped service. Its effect on unchanged containers still needs checking.
- **Configure an alert** on the containers' state: that gains detection, not correction.
- **Disable the *Stack*'s webhook**, on by default while nothing uses it.
- **Forbid direct pushes** to the main branch, and **pin the kandidat image by its digest**, like Postgres.
- **Play the drift scenarios** I have never tested: stop a container, edit the file on the host, and watch what Komodo does on its next run. It is also a good exercise if you run a similar setup.

I can also accept the limit. For one host, one app and one person in charge, "a deployment pulled from Git, plus an alert" may be the right level.

## The role of vibecoding in this project

The setup was built iteratively with **Claude Code**. For the kandidat migration, it produced the files: the Compose file, the CI job that updates the image, the migration plan. I ran the actions on Komodo, GitLab and the host myself, since the agent could not reach them directly.

That way of working left a blind spot: I did not take the time to compare Komodo with other options before adopting it.

Today, I would go through [Agent Mission Workflow](/en/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/), the workflow I built to have coding agents work on my projects. A pilot agent prepares and hands out the work, an agent from another model reviews it, and I keep only the decisions.

---

## What I take away

Komodo gives me a deployment pulled from Git, with no Kubernetes and nothing exposed to the Internet. The app's CI never touches the host: it changes a file in a repository, and the host fetches it. For a homelab app, that is already a lot.

In the OpenGitOps sense, though, my setup falls short: part of the configuration lives outside Git, and the loop compares Git with Git, never with what is running. I would rather describe it as **continuous deployment pulled from Git**. A few settings, described above, would bring it closer to GitOps, still without Kubernetes.

To go further:

- [The OpenGitOps principles 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) and [the glossary](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md)
- [Komodo](https://komo.do/) and [its source code, version 2.3.4](https://github.com/moghtech/komodo/tree/v2.3.4)
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/)
- [My homelab, from Proxmox to Kubernetes](/en/blog/homelab/) and [kandidat, the app deployed here](/en/blog/kandidat/)
