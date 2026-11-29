---
title: "Agent Mission Workflow: letting agents run my projects, and keeping only the decisions"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Episode 1 of the 'Agent Mission Workflow' series: the problem it solves when several coding agents work for you, the idea of a pilot and an independent reviewer, and what it changed in how I manage my projects."
tags:
  - "claude-code"
  - "Codex"
  - "Herdr"
  - "GitHub Actions"
  - "ai"
  - "Open Source"
categories:
  - "Artificial Intelligence"
  - "DevOps"
  - "vibecoding"
image: "/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi.png"
imageAlt: "Crop of Herdr App during this article's mission: the team on the left, the pending PUBLISH decision above the terminal"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 1
---
<!-- À CONFIRMER (Xavier) : en-tête provisoire recadré depuis la capture Herdr ; à remplacer par l'image générée depuis le prompt si tu le souhaites -->
*Episode 1 of the **"Agent Mission Workflow"** series — handing an idea to a pilot, letting agents work, and taking back control when a decision deserves my attention.*

## The problem: driving agents by hand

Having one coding agent work on a project is fine. Several agents, on several projects, is another story: you copy prompts from one terminal to the next, reread long logs to find out where each one stands, and have to remember which agent is working on what.

<!-- À CONFIRMER (Xavier) : détail vécu proposé, à garder ou réécrire : « I spent more time carrying messages between my terminals than thinking about my projects. And every time I stepped away, I had to reread everything to know where things stood. » -->

Agent Mission Workflow is my answer to that problem. It is an open source repository of plain files: TOML registries for projects and missions, Markdown artifacts for each mission, a `bin/aw` script that validates and summarises them, and a layout for Herdr, the tool that runs the agents' terminals. The question behind it fits on one line: **when does a project really need me?**

---

## The idea in one picture

```text
me ─── idea, brief ──────► pilot (Claude Code)
 ▲                           ├── step ───► executor (Claude Code)
 │                           └── review ─► reviewer (Codex, another model)
 │
 └── ■ reserved decision ◄── question + recommendation + alternative
       (scope, merge, publication, extra review)
```

A **pilot** agent frames each mission, splits it into verifiable steps, hands them out and routes the reviews. Each step is done by a separate **executor**, in the project folder, or in its own git worktree when several steps touch the same repository. An independent **reviewer**, from another model, checks the result adversarially: Codex reviews what Claude Code wrote. And I, the owner, keep only the reserved decisions, marked ■: a change of scope, a merge, a publication, a review cycle beyond the cap. For everything else, I ask for a status in one sentence.

Everything needed to resume lives in files. A restarted agent, or a different one, picks up where the previous one stopped.

---

## One mission, from my side

On 14 November, a mission was adding three labs to **GitHub Action Labs**, my local training environment for GitHub Actions. The Codex reviewer showed that the validator of lab 4, meant to prove a real integration test against Redis, accepted a step that merely printed the two expected lines:

```yaml
- name: Run the integration test
  run: |
    echo 'Connexion à Redis : localhost:6379'
    echo '1 passed'
```

No pytest, no Redis. The pilot checked the finding in the code, then asked me a question: authorise a fix and one more review, with its recommendation, the alternative and the consequences of each choice. I said yes, adding a case it hadn't planned for: if Codex couldn't run Docker, the executor would produce the evidence and Codex would check it. That's what happened. The executor deliberately broke the test's assertion in a copy of the lab, showed that the validator now rejected the two-`echo` variant, and the next review closed the problem.

I neither found nor fixed the bug. I decided.

---

## What it changed in how I manage my projects

### Several projects at once

As of 28 November 2026, the registry holds 9 projects and 44 missions, 36 of them recorded since the pilot went live on 14 November, and 34 are closed. Among those projects: GitHub Action Labs, my Creole tales ([contes-creole](/en/blog/contes_creole_pyebwa_a_konesans/)), [laptop-bootstrap](/en/blog/laptop_bootstrap/), this blog, and Agent Mission Workflow itself. I no longer keep that list in my head: it lives in a file the pilot rereads.

### A status in one sentence

"Fais-moi le point" (give me a status update) is enough. The pilot's first test showed it: a fresh session, with no conversation context, found in two minutes the active missions, their latest versions, the next actions and five pending decisions, from the files alone. When a decision is waiting for me, it always comes in the same shape: a question, a recommendation, an alternative, the consequences and the path to the evidence. I can decide without reopening the case.

### Reviews that find real problems

The two `echo` lines are the example. This article went through it too: its own review pointed out that I had presented a recovery as done without me, when it had cost me a minute. A reviewer from another model, one that doesn't trust the executor's report, sees what you no longer see.

### Resuming after a reboot

During the GitHub Action Labs mission, the computer rebooted in the middle of a test replay. Herdr restored the terminals and the agents' names, and the pilot relaunched the executor with a precise instruction: rerun the full replay and keep the interrupted one as evidence. On my side, the recovery cost an estimated minute.

### Working in parallel without collisions

On 28 November, three missions on the same repository ran in parallel, each in its own worktree: a folder of architecture decision records, a quick start guide and an alias to open Herdr App. The first two, reviewed by Codex, were merged as [PR #3](https://github.com/TiPunchLabs/agent-workflow/pull/3) and [PR #4](https://github.com/TiPunchLabs/agent-workflow/pull/4). The third is still in progress.

### My attention, as a target

The workflow has a design target: that my active time on a mission stays under 20 % of what it would be without it. The pilot logs each of my interventions with an estimate in minutes; on the GitHub Action Labs mission, six interventions, estimated at one minute each and two for the merge. These are estimates, and no ratio has been measured yet.

---

## Herdr: what I see when I come back

When I come back to the terminal, Herdr App shows the agents and their terminals, and my layout puts the pending decision above the active terminal, not in its scrollback. The mission, its decision and its criteria come from the workflow's files: Herdr knows nothing about my missions.

![Herdr App with the Agent Mission Workflow layout: on the left the team (pilot and executor), in the middle this article's mission and its pending PUBLISH decision, on the right its eight criteria and the log; the pilot's terminal is masked](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*The mission that produced this article: the publication decision waits above the pilot's terminal, masked here.*

---

## What it doesn't do (yet)

- **Attention is not measured.** The 20 % target remains a target: `bin/aw attention summary` prints `ratio n/a`.
- **Reviews depend on the reviewer's environment.** On the GitHub Action Labs mission, Codex had no Docker: end-to-end execution relied on the executor, and the review on its evidence.
- **The panels have blind spots.** A closed mission no longer shows up, and they once stayed frozen for more than thirty minutes, unfrozen by switching layouts; the cause is not established.
- **Validators read logs.** Deliberately forged logs stay out of their reach.
- **Merging is not validating.** The GitHub Action Labs mission closed on a partial verdict, with ten open items: I authorised the merge while stating that it "ne transforme pas les parcours non vérifiés en parcours validés" (does not turn unverified paths into validated ones).

---

## The role of vibecoding in this project

Agent Mission Workflow is built with agents: as of 28 November 2026, 20 of the repository's 24 commits carry a Claude model's signature, and the other four are merges. This article follows the same path: the pilot chose the mission and gathered the traces, a Claude Code executor wrote from those traces, and Codex reviewed. Publishing remains my decision.

---

## Going further

So, when does a project really need me? When it hits a limit I wrote, when a recommendation doesn't cover every case, when a scope, a merge or a publication has to be decided. The rest moves on, and I find it in files.

<!-- À CONFIRMER (Xavier) : ressenti proposé, à garder ou réécrire : « Today I start a mission, do something else, and when I come back, one sentence tells me whether I'm needed. » -->

The code is open, under the MIT licence: [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). To try it, the [quick start guide](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/quickstart.md) goes from `git clone` to the first "Fais-moi le point". To understand the choices, the [architecture decision records](https://github.com/TiPunchLabs/agent-workflow/blob/main/docs/adr/README.md) explain why Claude Code pilots and Codex reviews, why state lives in files, and what stays reserved to the owner.

The next episodes will go into detail: the two-`echo` mission end to end, onboarding an existing repository, then reproducing the Herdr layout. If you have several agents working on your projects, I'm curious to see where you put your own gates: write to me, and let's compare setups.
