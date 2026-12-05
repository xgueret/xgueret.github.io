---
title: "Coding agents: what if the bottleneck is my attention?"
date: "2026-12-04"
author: "Xavier GUERET"
description: "Episode 2: where my attention goes when agents code across several projects, what Agent Mission Workflow takes off my plate, and what I can't measure yet."
tags:
  - "claude-code"
  - "Codex"
  - "Herdr"
  - "ai"
  - "Open Source"
categories:
  - "Artificial Intelligence"
  - "DevOps"
  - "vibecoding"
image: "/images/posts/agent_mission_workflow_budget_d_attention.png"
imageAlt: "Illustration: several projects in progress around a desk, and a single queue of decisions rising up to the person"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 2
---
*Episode 2 of the **"Agent Mission Workflow"** series — what it costs, in attention, to have agents work on several projects, and what I'm trying to do about it.*

When I set up my pilot station on 14 November 2026, its first commit already held a rule: my active time on a mission must stay under 20 % of what it would be without the workflow. I had been running Claude Code with Codex reviews since 10 November; what changed that day was that a pilot agent started framing and handing out missions, and that this limit became a written constraint. <!-- À CONFIRMER (Xavier): did you set the 20 % rule yourself, and why 20 %? -->

Three weeks later, on 4 December 2026, the registry holds 12 projects, 82 missions, 74 of them since the pilot was set up, and 142 recorded decisions. The rule shaped the tool. I still don't know whether it holds: I have a single baseline measurement.

The question of this episode: when agents work in parallel on several projects, where does my attention go, and how much of it can a workflow take over without me losing control? I treat it as a hypothesis, not as a result. For what Agent Mission Workflow (AMW) is and its roles, [episode 1](/en/blog/agent_mission_workflow_quand_une_mission_a_besoin_de_moi/) is enough.

## Where my attention goes

When an agent writes the code, my work changes shape. I break it into five costs.

- **Framing.** Saying what I want precisely enough for an agent to do it, and knowing how I'll recognise that it's done.
- **Watching.** Knowing who works on what, who is blocked, who is waiting for an answer.
- **Being interrupted.** Every question from an agent pulls me out of what I was doing, and getting back costs too.
- **Verifying.** Reviewing, testing, looking at the result on a phone.
- **Deciding.** Merge or not, publish or not, change scope or not.

<!-- À CONFIRMER (Xavier): one or two real situations from before AMW (watching terminals, copying prompts from one terminal to another, losing track of who does what), in your own words. -->

I'm not the only one to put it this way. Simon Willison, who runs several agents in parallel, writes that ["the natural bottleneck on all of this is how fast I can review the results"](https://simonwillison.net/2025/Oct/5/parallel-coding-agents/). Kief Morris, on Martin Fowler's site, describes humans who inspect every output and ["become a bottleneck"](https://www.martinfowler.com/articles/exploring-gen-ai/humans-and-agents.html), because agents produce faster than we can review; he suggests standing *on* the loop rather than *in* it, by maintaining what frames it: specifications, checks, the workflow.

The other side is the quality of attention. In a recent study (a preprint, with 12 then 36 participants), Dissanayake and co-authors observe that participants ["were often highly confident while missing silent defects"](https://arxiv.org/abs/2610.27801). Parasuraman and Manzey show, in a [2010 review](https://pubmed.ncbi.nlm.nih.gov/21077562/), that automation complacency affects experts too, and that training or instructions are not enough to correct it.

Bainbridge noted in 1983, in ["Ironies of Automation"](https://doi.org/10.1016/0005-1098(83)90046-8), about operators of automated plants: even a highly motivated human cannot keep effective attention for more than about half an hour on a source where almost nothing happens. By analogy, that is what awaits me if I watch agents work with nothing to decide.

Saving my attention is therefore not enough. It also has to go to the right place.

What a workflow can take over: watching, routing messages, re-reading context, finding the state of each mission. What I keep on purpose: scope decisions, merges, publications, and taste, what makes a screen feel right to me or not. AMW puts it in writing: these decisions are reserved for me, and the pilot must never ask me to copy a report, pass on a prompt or read a whole log. The rest of the article describes how this separation holds, and where it leaks.

---

## Others are working on it too

Before going further, I looked at what exists. AMW builds on [Herdr](https://herdr.dev), a terminal manager for coding agents, and several projects built on Herdr aim at the same goal as I do: only calling on the human for what needs them. Each goes about it its own way: just two pings for [herdr-orchestrate](https://github.com/alexhooi/herdr-orchestrate), cards for maulik13's [herdr-orchestrator](https://github.com/maulik13/herdr-orchestrator), batched questions for [coordinator](https://github.com/petekp/coordinator), the list of "who is waiting on you" for [herdr-radar](https://github.com/hhdebb/herdr-radar), and each agent's state in Herdr itself.

When several people reach the same place without talking to each other, it's a hint that the attention problem is real. It doesn't prove it's the main one. Multi-project isn't unique to AMW either, as the table shows, where [agtx](https://github.com/fynnfluegge/agtx) also appears.

| Tool | Several projects | Independent review | Human decisions | Attention |
|---|---|---|---|---|
| coordinator (Herdr) | partly: one coordinator per domain | partly: separate reviewer not documented | documented: batched questions, with a recommendation | documented: grouped questions |
| herdr-orchestrate (Herdr) | not documented | documented: cross-model review | documented: reserved decision and end of task; merges by itself | documented: two pings |
| maulik13's herdr-orchestrator (Herdr) | documented: one board for all repos | documented: adversarial review | documented: approval cards, never merges | documented: cards, not interruptions |
| agtx (tmux) | documented: multi-project dashboard | documented: Codex as reviewer | documented: no-automation mode | not documented |
| AMW | 12 projects, one registry | another model, capped per mission | reserved decisions, one approval per action | attention log, estimated |

*READMEs read on 4 December 2026, tools not tested; AMW row: from its code and documentation. "Not documented" means absent from the README.*

I only read the READMEs, and maulik13's author states that the full loop has not yet run with real agents. What sets AMW apart, from these readings: a pilot that frames every mission, a reviewer from another model with a capped number of reviews per mission, approvals that cover a single action, and a log of my attention. Neither of the last two is documented in any of the READMEs I read.

---

## What I didn't build

AMW has a rule, written down on 4 December after being applied unwritten: native first, extend second, build last. Faced with a need, the pilot checks whether Herdr, Claude Code or Codex already cover it, verifies it works in the installed version, reuses it, adapts it slightly if needed, and only builds what's missing.

| Need | Provided natively by | What AMW or my skills add |
|---|---|---|
| Persistent terminals, tabs, agent state (working, waiting, blocked) | Herdr | a labelling rule: role, project, topic; no message sent to an agent that isn't available |
| Window, layouts, command palette, notifications | Herdr App | a layout and ten small mods that read AMW's files |
| Subagents, permission modes, sessions | Claude Code | the rule to delegate mechanical work to cheaper models, and to list those delegations in the report |
| Sandbox, fresh conversation for each review | Codex | pre-approved scripts to run tests offline and signal the pilot |
| Registries, logs, review caps, decisions | — | `bin/aw`, a dependency-free Python script |
| Roles, reserved decisions, preview sign-off | — | AMW's conventions, in `CLAUDE.md` and `AGENTS.md` |
| Create, audit, onboard a project | — | my personal skill `/project-init` |

One example of this split: Claude Code's `/advisor` feature. According to [its documentation](https://code.claude.com/docs/en/advisor.md), it lets Claude consult a second, usually stronger, model at key moments of a task; that second model receives the whole conversation and sends back advice. Claude decides when to call it, and the feature is still experimental. I built nothing around it: I only asked my pilot to consult it before escalating a mission it can't frame. It's a personal setting, outside AMW. <!-- À CONFIRMER (Xavier): wording of the thanks --> Thanks to [Jean-Noé Kollo](https://www.linkedin.com/in/jnkollo/) for pointing me to it.

On the project that rebuilt the pilot window, this principle avoided seven families of development, from the command palette to the metrics store, and no dependency was added.

The price is depending on tools that move fast. A folder-watching feature was dropped because it hung on reload; app badges don't exist on Linux; the versions of Claude Code, Codex and Herdr are recorded and re-checked before relying on a feature.

---

## A mission, seen from my attention

A mission's life cycle fits in a few steps. I give an intent, sometimes in a few words. The pilot challenges it, then writes the success criteria, each with how it will be checked, the assumptions, the limits and a maximum number of reviews. An executor, another Claude Code session, does the work with whatever method it wants. Codex reviews. The pilot brings me what needs deciding, and nothing else. In between, I have nothing to watch: agents signal themselves when they are done or blocked.

Two real missions, same workflow, different costs:

- **A glossary for Soufrière 1976**, the outreach site about the 1976 volcanic crisis in Guadeloupe ([site](https://soufriere76.tipunchlabs.fr/)): a sourced glossary in French, English and Spanish. Three steps in a separate working folder, seven decisions to which I mostly answered "I follow your recommendation", three Codex reviews, four criteria out of four met. I tested the preview, then merged. The pilot logged 15 minutes of my attention, estimated by the pilot; the biggest item, 10 minutes, was my own test of the preview.
- **The new home page of [Contes Créoles](https://contes-creoles.tipunchlabs.fr/)**, my animated bilingual tales: eight decisions, five revisions after my passes on the preview, five reviews (I raised the cap myself), 27 criteria out of 27. The pilot logged 30 estimated minutes, half of it framing: screenshots, mock-ups, additions.

The difference is visual taste: the workflow carries it to me, and I'm the one who settles it.

And there's an irony I don't want to hide. On another Soufrière mission, mobile optimisation, I gave up on phone measurements to ship: "I don't want to redo tests". Three criteria stayed unverified, by my choice. An attention budget also pushes you to trade verification for time. <!-- À CONFIRMER (Xavier): OK to cite this example as "my budget pushed me to skip a check"? -->

A decision reaches me in this form (simplified example):

```text
Question         Merge the new home page?
Recommendation   Yes, after your preview test on a phone.
Alternative      Wait for the review of the Creole texts.
Consequences     Yes: live tonight, provisional texts. Wait: one more day.
Evidence         executor's report, Codex review, preview link
```

It's the format I'd reuse anywhere: one question, one recommendation, a single concrete alternative, what each option changes, and where to check.

This format has a downside. Most of my answers are short approvals. The registry has no field saying whether I followed the recommendation; reading the texts, 18 of the 74 decisions that carry a recommendation explicitly record it as followed, and I found at least six cases where I changed the answer, from a scope revised after a preview to phone tests dropped. Two readings are possible: decisions arrive well prepared, or it's the complacency Parasuraman and Manzey describe, which affects experts too. What I keep against that risk: I test the preview myself before every merge, and a favourable review never counts as permission to merge. <!-- À CONFIRMER (Xavier): when you answer "I follow your recommendation", is it trust in prepared decisions, fatigue, or both? -->

The reviewer, for its part, doesn't trust the executor's report: it re-runs the checks on the exact version, offline. Of the 117 verdicts counted by script in the review log, 55 sent the work back for changes. The review cap is real: it was only exceeded on my decision.

---

## Several projects is not several agents

Three levels are easy to confuse.

```text
portfolio      12 projects · one registry · one window
   │           sites, apps, training, video, AMW itself
   ▼
missions       in parallel, each in its own working folder (worktree)
   │           one executor per mission, a reviewer from another model
   ▼
subagents      inside an executor session
               mechanical work delegated to a cheaper model
```

The third level is native in Claude Code. The second is the orchestration the tools above also do. The first is my own problem: moving a portfolio of unrelated projects forward from a single place.

The mechanisms that make it work are simple:

- **Context stays in the project**: the executor starts in its folder, with its `CLAUDE.md` and `AGENTS.md`.
- **Worktrees isolate**: two missions only run in parallel if their files don't overlap.
- **One tab per agent**, labelled: "EXÉCUTION — contes-creole · fauteuil veillée".
- **Steps and states**, with their dependencies, checked by a script.
- **A blocked agent goes up to the pilot**, which asks me; it never answers a permission or trust prompt by itself.
- **Pending decisions** from every project are gathered in one place.

On 3 December, the pilot logged my attention on six different projects in the same day; three or four on ordinary days.

Where does this attention go, across the portfolio? The log, kept by the pilot, sorts its entries by kind: decisions 221 minutes, reviews 130, framing 123, exchanges 69, manual fixes 39, setup 16. These are estimates written by the pilot, a Claude agent; I didn't time them. The pilot only writes an entry when it sees me step in: time spent looking at the screen without talking to it doesn't show up. These figures therefore show where the pilot calls on me most: first, to decide.

An existing project can join this portfolio without being rewritten. My personal skill `/project-init`, unpublished, has six modes: create a project, check it, update it, fix it, onboard it into the pilot (`onboard`) and list the onboarded projects. Onboarding reads the repository and the pilot's registries, checks that a missions folder exists, then writes only to the pilot's registries, append-only: it rewrites neither the project's instructions nor its history, pushes nothing and makes no decision. This blog existed long before AMW; it joined the registry on 20 November and its first mission ran the same day. [CKAD Dojo](https://github.com/TiPunchLabs/ckad-dojo) is an earlier case: a Claude Code then Codex workflow through Herdr, documented and merged in the repository on 12 November, two days before the pilot station, without being added to the registry.
<!-- Variant A (if D1-CKAD = onboard): "CKAD Dojo, built before AMW, joined the registry on <date> via `/project-init onboard`: it keeps its conventions and gets a `docs/missions/` folder…" -->
Onboarding still takes some adjustments: a project can keep its own review rules, and the step-by-step will be the subject of another episode.

---

## A screen that shows what's waiting for me

Rather than writing an interface, I customised Herdr App, Herdr's desktop application, with a layout and mods: the native-first rule, applied to the screen. The current layout has only been the default since 4 December; I have no usage hindsight to claim.

It serves one purpose: knowing what's waiting for me without watching every session. At the top of the window, an `ATTENTION · N` counter; a click opens the Attention Center, which lists everything waiting for me, project by project and mission by mission. Each decision appears with its question and the pilot's recommendation; the « Voir la décision » ("see the decision") button opens the rest: alternative, consequences and evidence. A notification appears once per new decision or new block.

![Herdr App's Attention Center open on this article's mission: ATTENTION · 4 header, a message from the pilot, then two pending decisions, on how to present CKAD Dojo and on the header image, each with its question, the pilot's recommendation and a « Voir la décision » button](/images/posts/agent_mission_workflow_budget_d_attention-attention.png)

*The Attention Center while this article was being written, on 4 December 2026: a message from the pilot and two of the decisions waiting for me. Screenshot cropped to the Center's window; the interface is in French.*

Episode 1 showed the old layout, where only the followed mission surfaced its decision; today, every open mission feeds the same counter.

---

## When AMW evolves AMW

The loop is always the same: I use it, something bothers me, it becomes a mission, an executor does it, Codex reviews, I decide, and I use it again.

The clearest example fits in one morning, on 2 December. I noticed that an executor's report was sitting there without anyone having processed it; hence a rule: executors signal the pilot themselves when they're done. When Codex tried to send that signal, it failed in its sandbox and asked for a permission no one can grant in my place. The pilot framed an AMW mission, I authorised it in one sentence, Codex reviewed twice, and I merged. The pilot logged about two minutes of my attention, estimated. I no longer have to relay that signal, and the permission stayed mine.

Another example started a longer project. On a screenshot, I saw that the attention panel was hiding real waits: a Codex trust prompt, questions asked in the pilot's conversation. Its diagnosis: the panel can't be more truthful than the registry. An attention tool that lied about attention. That's what led to the layout in the previous section.

The pilot itself was corrected the same way. For a one-line alias request, it had produced far more than needed; I reminded it that my objection was about "what had been produced just to set up an alias", and the rule became: the pilot frames and an executor does the work; proportionality applies to the deliverable, and the workflow, for its part, always applies. Even project onboarding in `/project-init` was built as an AMW mission, with four review cycles.

It's not a system that improves by itself: every change goes through me.

---

## Measuring rather than promising

What exists: an attention log of 315 entries, about 600 minutes, all estimated by the pilot; the count of reviews and their verdicts; the decisions; a statistics panel that computes what it can and lists what it can't.

What's missing: a baseline (I have only one, for a single mission), mission durations (the registry has no start and end timestamps), cost and tokens (no log). A protocol for measuring my real attention is written; it has never been run.

Why I care: in 2025, a METR study of 16 experienced developers found they took [19 % longer](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) with AI, while believing they had gained 20 %. METR has since said this result is out of date: it thinks developers are likely sped up more now, but considers its new data too biased to put a figure on it (["very weak evidence"](https://metr.org/blog/2026-02-24-uplift-update/)). Perceived speed and measured speed can therefore diverge, and I don't trust my impression of being under 20 %.

A fair comparison between Claude Code and Codex used directly, and through AMW, would need baselines per mission type. I haven't done it yet.

The limits, as a list:

- **Framing and capabilities**: an animation for the tales was stopped and archived without being delivered; the result moved pictures around without really animating them. <!-- À CONFIRMER (Xavier): OK to cite this failure and the cancelled tale? -->
- **Abandonments**: a tale was cancelled on the very day it started, on my decision.
- **Statuses**: in my own registry, archived or cancelled missions carry the status "done".
- **Review reliability**: Codex works offline, sometimes without Docker; seven reviews were handed to a fallback Claude session, all started at my request according to the review log.
- **Context and coordination**: an executor keeps its session until the mission ends, and the registry must stay up to date for the screen to tell the truth.
- **Hindsight**: three weeks of history.

---

## The role of vibecoding in this project

Agent Mission Workflow is built with agents: on 4 December 2026, the repository holds 92 commits, every non-merge commit carries the signature of a Claude model, and its 18 pull requests were merged on my decision.

This article followed the same path, as an AMW mission: the pilot framed it, a Claude Code executor gathered the evidence and wrote, a second agent handled the editorial line, and Codex reviewed. Episode 1's lesson still holds: its first draft was "too technical, too detailed". Editorial direction and publication remain my decisions.

---

## So, is my attention the bottleneck?

I have no "before" measurement, so I go back over the five costs as I see them in my practice:

- **Watching**: largely taken over, by the screen and by agents that signal their own state.
- **Being interrupted**: grouped rather than removed, one notification per decision.
- **Framing**: still mine, and heavier on creative work, as with the tales' home page.
- **Verifying**: shared with the reviewer, and the cost I'm tempted to skip, as with the phone tests.
- **Deciding**: kept on purpose, and the first item the pilot logs, without my knowing whether it's the biggest in real time.

The hypothesis holds as a design constraint; I haven't proven it. What would change my mind: a baseline showing more than 20 %, or defects reaching production that I should have caught. <!-- À CONFIRMER (Xavier): your own answer to the title's question, today. -->

What seems transferable to me, with or without these tools:

- **Put state in files**, so that a restarted agent, or you, knows where things stand.
- **Write down the list of decisions you keep for yourself**, and stick to it.
- **Require every question to come with a recommendation and a single alternative.**
- **Have another model review**, with a capped number of reviews.
- **Log your own interventions**, even estimated: it's the only way to see where your time goes.
- **Check that the screen saying "nothing waiting" is fed by the truth.**

The code is open: [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). In Kief Morris's words, I'm trying to stand *on* the loop rather than in it. If you have agents working on several projects, I'm curious where you put your attention: write to me, and let's compare setups.
