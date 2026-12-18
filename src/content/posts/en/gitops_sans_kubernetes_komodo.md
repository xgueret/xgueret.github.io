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
imageAlt: "Illustration: a Git repository on the left, with a pull arrow leading to a Docker host holding containers; a dashed feedback loop leaves the containers and breaks off before reaching the repository"
draft: false
toc: true
---
A Git repository and an agent that reads it are not enough to call it GitOps. The agent also has to correct whatever drifts away from the repository.

**Komodo** is an open source tool that deploys and monitors Docker containers on one or more servers. In my homelab, it deploys one app, **kandidat**, from a Docker Compose file versioned in a Git repository, with no Kubernetes. I describe the real setup and one observed deployment, then hold them up against the four **OpenGitOps** principles. The result: one principle met, two partly met, one not met at all.

---

## GitOps: four principles, not a tool

The **OpenGitOps** project, hosted by the CNCF, defines GitOps with four principles ([version 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md)):

1. **Declarative**: a system managed by GitOps has its desired state expressed declaratively.
2. **Versioned and Immutable**: desired state is stored in a way that enforces immutability and versioning, and keeps a complete version history.
3. **Pulled Automatically**: software agents automatically pull the desired state declarations from the source.
4. **Continuously Reconciled**: software agents continuously observe actual system state and attempt to apply the desired state.

The [glossary](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md) adds two points that matter here. The desired state must be **sufficient to recreate the system**. And reconciliation is triggered **whenever there is a divergence**, whether it comes from a new commit or from the actual state drifting unintentionally.

None of the principles mentions Kubernetes. Argo CD and Flux are the best-known implementations, but nothing prevents applying the principles to Docker Compose. It just takes separating notions that are easy to mix up:

| Notion | What it does | In my homelab |
|---|---|---|
| Infrastructure as Code | Provision infrastructure from code | **Terraform**: virtual machines, GitLab project |
| Configuration as Code | Configure machines from code | **Ansible**: the Docker host, and Komodo itself |
| CI | Build and test on every commit | The app's CI builds the image |
| Push-based CD | A pipeline pushes the deployment to the target | kandidat's former Ansible deployment |
| Pull-based GitOps | An agent next to the target reads Git and applies it | Komodo, for kandidat |

Triggers deserve the same care. A **webhook** tells the agent there is something new. A **periodic sync** has the agent check Git at a fixed interval. **Reconciliation** compares the actual state with the desired state. **Drift correction** reverts a change made outside Git. The first two are about Git, the last two about what is running.

---

## The setup in my homelab

The starting point was simple: I wanted a GitOps approach for my Docker containers. Komodo was a suggestion from the AI agent I was working with at the time. I did not compare it with Portainer, or with k3s plus Argo CD or Flux, before adopting it. This article does, after the fact, the evaluation I had not done.

Everything sits on one Proxmox virtual machine used as a Docker host. It runs three containers for Komodo itself:

- **Komodo Core** (version 2.3.4): the web UI, the API and the scheduler;
- **MongoDB**: the database where Komodo keeps its resources and the history of its actions;
- **Komodo Periphery** (version 2.3.4): the agent that runs Docker commands on the host.

These three containers are deployed by an **Ansible** role that I run myself. So Komodo is not managed with GitOps: it is configuration as code, pushed from my machine. The Git repository, its protection rules and Komodo's read token are created by **Terraform**.

<figure class="tp-diagram">
<svg viewBox="0 0 420 610" role="img" aria-labelledby="fig1-title fig1-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig1-title">Architecture: from the app's CI to the containers</title>
<desc id="fig1-desc">Top to bottom. The app's CI builds the image, then opens and merges a merge request on the homelab-gitops repository, which holds one compose.yaml per stack. Komodo Core, on the Docker host, reads that repository every ten minutes through a scheduled procedure: the arrow goes from Komodo to Git, it is a pull. Komodo Core stores its state in MongoDB and hands the deployment to Komodo Periphery, which runs docker compose up. The app container and its database container are the result. On the right, outside the loop, Terraform creates the GitLab project, its protected branch and the read token, and Ansible deploys Komodo itself: both tools are run by hand.</desc>
<defs><marker id="fig1-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="260" height="62" rx="6"/>
<rect x="10" y="120" width="260" height="62" rx="6" class="tp-acc"/>
<rect x="4" y="226" width="410" height="376" rx="10" stroke-dasharray="5 4" class="tp-dim"/>
<rect x="20" y="262" width="250" height="62" rx="6"/>
<rect x="290" y="262" width="110" height="62" rx="6"/>
<rect x="20" y="384" width="250" height="62" rx="6"/>
<rect x="20" y="506" width="250" height="78" rx="6"/>
<rect x="290" y="10" width="120" height="78" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
<rect x="290" y="120" width="120" height="78" rx="6" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none" marker-end="url(#fig1-arrow)">
<line x1="140" y1="72" x2="140" y2="116"/>
<line x1="140" y1="260" x2="140" y2="186" class="tp-acc"/>
<line x1="272" y1="293" x2="286" y2="293"/>
<line x1="145" y1="324" x2="145" y2="380"/>
<line x1="145" y1="446" x2="145" y2="502"/>
<line x1="300" y1="88" x2="274" y2="140" stroke-dasharray="3 3" class="tp-dim"/>
<line x1="350" y1="198" x2="350" y2="222" stroke-dasharray="3 3" class="tp-dim"/>
</g>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="20" y="34" font-weight="600">App CI</text>
<text x="20" y="54">builds the image, opens</text>
<text x="20" y="68">and merges a merge request</text>
<text x="148" y="100" class="tp-dim">merged MR</text>
<text x="20" y="144" font-weight="600">homelab-gitops repository</text>
<text x="20" y="164">one compose.yaml per stack</text>
<text x="148" y="212" class="tp-acc">pull, every 10 min</text>
<text x="16" y="250" class="tp-dim">Docker host (local network)</text>
<text x="30" y="286" font-weight="600">Komodo Core</text>
<text x="30" y="306">scheduled procedure</text>
<text x="300" y="286" font-weight="600">MongoDB</text>
<text x="300" y="306">Komodo state</text>
<text x="30" y="408" font-weight="600">Komodo Periphery</text>
<text x="30" y="428">docker compose up -d</text>
<text x="30" y="530" font-weight="600">Containers</text>
<text x="30" y="550">app + database</text>
<text x="30" y="568" class="tp-dim">dedicated Postgres container</text>
<text x="300" y="34" font-weight="600">Terraform</text>
<text x="300" y="54">GitLab project,</text>
<text x="300" y="70">read token</text>
<text x="300" y="144" font-weight="600">Ansible</text>
<text x="300" y="164">deploys Komodo</text>
<text x="300" y="180" class="tp-dim">both run by hand</text>
</g>
</svg>
<figcaption>Figure 1. The only arrow from the host to Git is a pull. Ansible and Terraform stay outside the loop: I run them myself.</figcaption>
</figure>

The `homelab-gitops` repository holds one folder per **Stack**, Komodo's name for a Docker Compose project. It holds three, but only one active app goes through Komodo today: **kandidat**, my job application tracker. Another stack is abandoned, and the third was never deployed. The rest of the host is deployed by other means.

### From push-based to pull-based deployment

kandidat was not always deployed this way. When I introduced it in [the kandidat article](/en/blog/kandidat/), a CI job ran an Ansible playbook against the host: classic push-based CD.

The move to Komodo first kept a trigger coming from CI. A job, run by a GitLab runner on my local network, called Komodo's webhook address to start the deployment. That address has the shape `/listener/gitlab/stack/<id>/deploy` ([webhook documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/webhooks.md)). Komodo is not exposed to the Internet: GitLab.com cannot call it directly, hence the local runner.

That trigger was later removed for kandidat, in favour of a scheduled Komodo **procedure**. Here is its TOML export, trimmed to the useful fields:

```toml
[[procedure]]
name = "gitops-reconcile"
config.webhook_enabled = false
config.schedule_format = "Cron"
config.schedule = "0 */10 * * * *"   # six-field cron, seconds included: every ten minutes

[[procedure.config.stage]]
name = "Reconcile GitOps stacks"
executions = [
  { execution.type = "BatchDeployStackIfChanged", execution.params.pattern = "kandidat" }
]
```

A single action, `BatchDeployStackIfChanged`, applied to the stacks whose name matches the pattern `kandidat`, every ten minutes, with no webhook ([procedures documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)).

![The gitops-reconcile procedure page in the Komodo UI: status OK, one stage, next run shown; in the Updates panel, four "Run Procedure" runs ten minutes apart; in the config, the "Reconcile GitOps stacks" stage enabled, with a single "Batch Deploy Stack If Changed" execution targeting kandidat](/images/posts/gitops_sans_kubernetes_komodo-procedure.png)

The UI confirms the cadence: every run leaves a "Run Procedure" entry, ten minutes apart.

---

## A real deployment, end to end

Here is the stack's Compose file, anonymized (image names, paths and ports replaced):

```yaml
services:
  kandidat:
    image: registry.example.com/kandidat:<sha>   # updated by the app's CI
    restart: always
    environment:
      SECRET_KEY: "${SECRET_KEY}"
      DATABASE_URL: "postgresql+psycopg://kandidat:${DB_PASSWORD}@db:5432/kandidat"
    volumes:
      - "/srv/kandidat/data:/app/data"
    depends_on:
      db:
        condition: service_healthy
  db:
    # Tag + digest: immutable. Renovate proposes minor updates.
    image: postgres:17.11@sha256:<digest>
    restart: always
    environment:
      POSTGRES_PASSWORD: "${DB_PASSWORD}"
    volumes:
      - "kandidat-db:/var/lib/postgresql/data"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kandidat -d kandidat"]
volumes:
  kandidat-db:
```

No secret lives in the repository. The stack itself is defined in Komodo. Its TOML export, anonymized, shows how the secrets get in:

```toml
[[stack]]
name = "kandidat"
[stack.config]
server = "<server>"
git_provider = "gitlab.com"
git_account = "<account>"
repo = "<group>/homelab-gitops"
run_directory = "kandidat"
file_paths = ["compose.yaml"]
registry_provider = "<registry>"
registry_account = "<deploy token>"
environment = """
SECRET_KEY=[[SECRET_KEY]]
DB_PASSWORD=[[DB_PASSWORD]]
"""
```

The values live in Komodo, as **variables** marked secret. The `[[NAME]]` syntax injects them into the stack's environment. At deploy time, a `.env` file is written next to `compose.yaml` on the host, and Compose reads `${SECRET_KEY}` and `${DB_PASSWORD}` from it.

The export only lists the settings that differ from the defaults. Whatever is missing therefore takes Komodo 2.3.4's default: branch `main`, no extra arguments for Compose, no image polling or automatic image updates (`poll_for_updates` and `auto_update` off), and the stack's webhook **enabled**.

An app update follows this path:

1. I merge a change into the main branch of the kandidat repository.
2. The CI builds the image and tags it with the commit SHA.
3. The CI's `bump` job clones `homelab-gitops`, replaces the image tag in `compose.yaml` with `yq`, opens a merge request and merges it through the GitLab API. This job never calls Komodo.
4. On the procedure's next run, Komodo sees that the repository's `compose.yaml` differs from the one it deployed, updates the repository clone on the host and runs `docker compose up -d`.
5. Compose recreates the app container. The database, unchanged, is left alone.

![The kandidat stack page in the Komodo UI, anonymized: status RUNNING, two services, the server, repository and deployed commit masked; in the Updates panel, a list of successful "Deploy Stack" entries](/images/posts/gitops_sans_kubernetes_komodo-stack.png)

On the stack side, every deployment leaves a "Deploy Stack" entry. The server, repository and deployed commit are masked in this screenshot.

On the last deployment I checked, the container was recreated **eight minutes and twenty seconds** after the merge request was merged. The database container kept its start time. No CI job targets this stack, and while its webhook is enabled on Komodo's side, nothing calls it: GitLab.com cannot reach an instance that is not exposed. The delay fits the procedure that runs every ten minutes, but I did not read the Komodo trace that would name it as the author of the deployment: it is a consistent deduction, not proof.

Third-party images take another path. Postgres is pinned by **tag and digest**. A weekly **Renovate** job opens merge requests for new minor versions, never for major ones, which need a data migration. These merge requests are never merged automatically, for a simple reason: in this repository, merging means deploying. Komodo's documentation itself recommends Renovate for pinned tags ([automatic updates](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/deploy/auto-update.md)).

---

## The four principles, one by one

### Declarative: partly met

The containers are described declaratively in `compose.yaml`: images, volumes, dependencies, health checks. Komodo itself is described in the Ansible templates.

But what makes the loop work is in none of my repositories: the stack definition (which repository, which branch, which server), the scheduled procedure and the variables. I created them in Komodo's UI, and they live in its MongoDB database. The procedure can be exported to TOML, as shown above, but that export lives nowhere in Git. So the Git content is not "sufficient to recreate the system". If I lose that database with no backup, I recreate the stack and the procedure by hand.

### Versioned and Immutable: partly met

Every change to `compose.yaml` has its commit, and the planned rollback is a `git revert`. The main branch is protected against history rewrites (no force push). Postgres is pinned by digest.

Three caveats. The protection lets a maintainer push directly, without a merge request: in practice everything goes through merge requests, but nothing enforces it. The app image is pinned by tag, not by digest: a registry tag can be overwritten, and the SHA convention makes that unlikely without forbidding it. And the Komodo resources, once again, are not versioned. The `git revert` has never been used for real, and it would not bring back an image deleted from the registry.

### Pulled Automatically: met

No external trigger targets kandidat: the stack's webhook is enabled by default, but GitLab.com cannot reach Komodo and no CI job calls it. Komodo, on my local network, reads the repository with a read-only token. Nobody outside has write access to the host.

The procedure's configuration confirms it: one run every ten minutes, no webhook. One caveat I prefer to state plainly: for the observed deployment, I did not read the Komodo trace that would name the procedure as its author. The delay and the absence of any other trigger point to it. The price of this model is the delay: up to ten minutes between a merge and a deployment, in exchange for a Komodo instance that is never exposed.

### Continuously Reconciled: not met

This is where it matters. I read the code of `DeployStackIfChanged` in [Komodo version 2.3.4](https://github.com/moghtech/komodo/blob/v2.3.4/bin/core/src/api/execute/stack.rs), the one I run. The action refreshes the repository contents, then compares two things: the Compose files in Git, and the files Komodo recorded at the last deployment. If they match, it stops with "Deploy cancelled after no changes detected". The running containers are not part of the comparison.

So the procedure reacts to a **change in Git**, not to a **divergence of the actual state**. Principle 4 asks for exactly the opposite: observe the actual state and act when it drifts. A lenient reading would say "partly", since Git is re-applied on every change. I keep the strict reading: that part belongs to principle 3, and what is specific to principle 4 is missing.

| Principle | Level | In one sentence |
|---|---|---|
| Declarative | Partly met | The containers yes, the Komodo resources no |
| Versioned and Immutable | Partly met | Full Git history, but direct pushes possible and Komodo resources outside Git |
| Pulled Automatically | Met | Komodo reads Git every ten minutes, without being exposed |
| Continuously Reconciled | Not met | The comparison is against Git, not against what is running |

---

## What the loop does not see

<figure class="tp-diagram">
<svg viewBox="0 0 420 330" role="img" aria-labelledby="fig2-title fig2-desc" xmlns="http://www.w3.org/2000/svg">
<title id="fig2-title">What the Komodo procedure compares</title>
<desc id="fig2-desc">Three boxes. Top left, compose.yaml in Git. Top right, the deployed contents, recorded in the Komodo database at the last deployment. A solid double arrow links them: this is the only comparison made every ten minutes; if they differ, Komodo redeploys. At the bottom, the containers running on the host. Komodo observes their status, shown by a dashed line, but no arrow brings that observation back into the decision to deploy: a stopped container, an orphan container or a file edited by hand on the host trigger nothing.</desc>
<defs><marker id="fig2-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="10" width="170" height="78" rx="6"/>
<rect x="240" y="10" width="170" height="78" rx="6"/>
<rect x="60" y="214" width="300" height="96" rx="6" class="tp-dim"/>
</g>
<line x1="184" y1="49" x2="236" y2="49" stroke="currentColor" stroke-width="2" class="tp-acc" marker-start="url(#fig2-arrow)" marker-end="url(#fig2-arrow)"/>
<line x1="325" y1="92" x2="300" y2="210" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 4" class="tp-dim"/>
<g fill="currentColor" font-family="inherit" font-size="13">
<text x="22" y="36" font-weight="600">Git</text>
<text x="22" y="56">compose.yaml</text>
<text x="22" y="74" class="tp-dim">the desired state</text>
<text x="252" y="36" font-weight="600">Komodo database</text>
<text x="252" y="56">deployed contents</text>
<text x="252" y="74" class="tp-dim">at the last deployment</text>
<text x="100" y="128" class="tp-acc">only comparison:</text>
<text x="100" y="146" class="tp-acc">different? redeploy</text>
<text x="322" y="160" class="tp-dim">status observed,</text>
<text x="322" y="176" class="tp-dim">not compared</text>
<text x="76" y="240" font-weight="600">Running containers</text>
<text x="76" y="262">stopped by hand: nothing</text>
<text x="76" y="280">orphan: nothing</text>
<text x="76" y="298">file edited on the host: nothing</text>
</g>
</svg>
<figcaption>Figure 2. The procedure compares Git with what Komodo deployed, not with what is running. Whatever drifts on the container side has no effect until Git changes.</figcaption>
</figure>

This design has concrete consequences. I sort them by level of evidence.

**Observed: an orphan container.** I removed a service that was no longer needed from `compose.yaml`, an MCP server that exposed kandidat's API. The procedure did update the file on the host and ran `docker compose up -d` again. The removed service's container kept running: without the `--remove-orphans` option, Compose leaves containers that are no longer declared in place and only prints a warning ([Compose documentation](https://docs.docker.com/compose/how-tos/environment-variables/envvars/#compose_remove_orphans)). The stack has no extra arguments. I removed it by hand, less than a minute later.

**Observed: commits with no effect are not pulled.** Commits that only touched the repository's documentation were merged. The clone on the host never received them: with no difference in the Compose files, the action stops before updating the clone. That makes sense, and it shows that the loop looks at Git and nothing else.

**Deduced from the code, not tested: a stopped container stays stopped.** If I stop the app container with `docker stop`, Git and the deployed contents stay identical, so the procedure does nothing. Docker's `restart: always` policy restarts a container that crashes, and containers when the Docker daemon restarts, but not a container stopped on purpose. That is supervision by the Docker engine, not GitOps reconciliation.

**Deduced from the code, not tested: a manual change on the host.** If I edit the cloned `compose.yaml` on the host, the comparison sees nothing. The change would stay in place until the next deployment, which would update the clone and overwrite it.

Komodo does watch the containers' state: it polls the host every fifteen seconds and shows the stacks' state in its UI. But that observation feeds the display, and alerts if you configure any, not the decision to deploy. No **Alerter** was configured when the procedure was set up, and I have not checked again since: a stopped container shows up in the UI, and nowhere else.

For comparison, **Argo CD** offers the two settings missing here: `selfHeal`, which reverts changes made outside Git, and `prune`, which deletes resources removed from Git. Both are off by default ([automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)). Even on Kubernetes, continuous reconciliation is a configuration choice, not a given.

---

## What I could add

None of what follows is in place. These are options, with what they cost.

- **Add `--remove-orphans` to the stack's arguments.** It is the simplest change, and it would have avoided the manual removal.
- **Describe the Komodo resources in Git.** Komodo can declare its stacks, procedures and non-secret variables in TOML files, with **Resource Syncs** ([documentation](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/sync-resources.md)). It is the direct answer to principle 1. The `managed` mode, which also writes changes made in the UI back to the file, turns on deletion of undeclared resources: enable it knowingly.
- **Schedule a forced deployment**, every night for instance, with `DeployStack` instead of `DeployStackIfChanged`. Git would be re-applied even without a new commit, which would restart a stopped service. The exact behaviour on unchanged containers needs checking before making it a rule.
- **Disable the stack's webhook.** It is on by default and serves no purpose here: one less open door.
- **Configure an Alerter** on the stacks' state. That gains detection, not correction.
- **Pin the app image by digest** in the `bump` job, like Postgres.
- **Forbid direct pushes** to the main branch, if I want the merge request to be a rule and not a habit.
- **Test the rollback** once, for real, with a `git revert`.
- **Play the drift scenarios.** I have never tested them: stop a container, edit `compose.yaml` on the host, then watch what Komodo does on its next run. It is the simplest way to check what I deduced from the code, and a good exercise if you run a similar setup.

I can also accept the limit. For one host, one app and one operator, "a deployment pulled from Git, plus an alert" may be the right level.

---

## The role of vibecoding in this project

The setup was built iteratively with **Claude Code**. The choice of Komodo came from it: I was looking for a GitOps approach for Docker, it suggested Komodo, and I went with it.

For the kandidat migration, the roles were clearly split. Claude Code produced the artefacts: the stack's Compose file, the CI, the cutover plan. I ran the actions on Komodo, GitLab and the host myself, since the agent could not reach them directly.

This way of working left a blind spot that this article makes up for: nobody compared Komodo with other options before adopting it, and the check against the GitOps principles comes after the fact.

---

## What I take away

Komodo gives me a deployment pulled from Git, with no Kubernetes and nothing exposed to the Internet. The app's CI never touches the host: it changes a file in a repository, and the host fetches it. For a homelab app, that is already a lot.

That does not make it GitOps in the OpenGitOps sense. Two principles are partly met, because Komodo's configuration lives outside Git. The fourth is not met, because the loop compares Git with Git, never with what is running. The right name for my setup, today, is **continuous deployment pulled from Git**. Resource Syncs, `--remove-orphans` and a scheduled forced deployment would bring it closer to GitOps, still without Kubernetes.

To go further:

- [The OpenGitOps principles 1.0.0](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) and [the glossary](https://github.com/open-gitops/documents/blob/v1.0.0/GLOSSARY.md)
- [Komodo](https://komo.do) and [its source code, version 2.3.4](https://github.com/moghtech/komodo/tree/v2.3.4)
- [Komodo procedures](https://github.com/moghtech/komodo/blob/v2.3.4/docsite/docs/automate/procedures.md)
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/)
- [My homelab, from Proxmox to Kubernetes](/en/blog/homelab/) and [kandidat, the app deployed here](/en/blog/kandidat/)
