---
title: "Agent Mission Workflow: when does a mission really need me?"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Episode 1 of the 'Agent Mission Workflow' series: two echo lines that wrongly validated a lab, what moved on without me, and the three moments when the mission really needed me."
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

## Two echo lines that validated a lab

On 14 November 2026, **Codex** returns its fourth review on a mission of **GitHub Action Labs**, my local training environment for GitHub Actions. Verdict: `CHANGES_REQUESTED`. One major finding, F1:

> Printed messages are accepted as proof of a real integration test against Redis.

Lab 4, "Réutiliser la configuration" (reusing configuration), asks the learner to run a real integration test against Redis. The lab's validator looked for two lines in the job output:

```python
exchanged = any(
    "Connexion à Redis : localhost:6379" in o and "1 passed" in o
    for o in outputs
)
```

Codex wrote the counter-example. In a copy of the solution, it replaced the integration step with this:

```yaml
- name: Run the integration test
  run: |
    echo 'Connexion à Redis : localhost:6379'
    echo '1 passed'
```

No pytest, no Redis client. The configuration checks accepted this variant, and `check_run()` concluded "échange avec Redis prouvé" (Redis exchange proven). The existing countercheck caught nothing: it only broke the unit tests.

Codex could not run Docker in its sandbox. It didn't hide it. It called the validation function, unmodified, on synthetic output: `OK`. With the two `echo` lines removed from the same input: failure. And it says so itself: "an end-to-end act exit 0 was not observed".

I didn't find the hole, and I wasn't the first to check it. The pilot cross-checked it in the code, then asked me a question with a recommendation, an alternative and their consequences. My part was the decision.

Here is the answer up front: on this mission, I had to decide at three kinds of moments, and never to find or fix the bug. The rest of the article shows which ones, and what moved on without me in between.

---

## Agent Mission Workflow in one minute

<!-- À CONFIRMER (Xavier) : une ou deux phrases sur ce qui était pénible avant (ce que tu répétais, ce que tu surveillais) ; aucune trace ne le dit -->

Agent Mission Workflow is a repository of plain files: two TOML registries (projects and missions), Markdown artifacts per mission (brief, report, review), a `bin/aw` script that validates and summarises, and mods for Herdr App. Four roles share the work:

- **me**, the owner: the brief and the reserved decisions;
- **the pilot**, a **Claude Code** session named `pilotage`: it keeps the registry, writes briefs, dispatches, cross-checks and prepares my decisions;
- **the executor**, another Claude Code session, working in the project's repository;
- **the reviewer**, **Codex**, network off, reviewing adversarially.

```text
me ───── brief ────────────► pilot (Claude Code "pilotage")
 ▲                             │  TOML registries, bin/aw
 │                             ├── brief ──► executor (Claude Code)
 │                             │                └─► commit + report.md
 │                             └── brief ──► reviewer (Codex, network off)
 │                                              └─► review-N.md
 └── ■ reserved decision ◄──── question, recommendation,
       (extra review,           alternative, consequences
        scope, merge)
```

The ■ marks the human gates. Everything else travels through files. The pilot's first test showed it, on the morning of that same review 4: a brand-new `pilotage` session, with no conversation context, receives "Fais-moi le point" (give me a status update). Two minutes later, it had found the active missions, their last verifiable versions, the next actions and five pending decisions, **from the files alone**.

---

## What moves on without me

The mission is called `2026-11-13-dynamic-workflows-labs`: three new labs for GitHub Action Labs, with their validators, their evidence and a Codex review. Of its fifteen acceptance criteria, only one matters here: AC12, which says how validation must prove what it claims. The first three reviews took place the day before review 4, before the pilot existed; from review 4 on, the pilot ran everything.

### A registry the pilot rereads

The pilot guesses nothing. It reads the project's entry in the registry. Here is GitHub Action Labs', paths anonymised:

```toml
[[projects]]
id = "github-action-labs"
path = "<workspace>/github-action-labs"
missions_dir = "docs/missions"
family = "course"
max_reviews = 3                   # = 2 correction cycles; a 4th needs Xavier's explicit authorization
notes = [
  "Owner lab session: Compose project github-action-labs on 127.0.0.1:8380/8381, volume github-action-labs_home — never touch it from an agent.",
]
```

Two lines earn their keep every day. `max_reviews = 3` says how many reviews the agents can chain on their own, and who lifts the limit. The note forbids any agent from touching my running lab session. I wrote them once; I no longer repeat them in every brief.

The verification criterion was already in the repository: each lab ships its `tools/validate.py`, static checks then scenarios replayed with **act**. The pilot reuses it as is. This project was registered by hand; the ones that followed went through an onboarding command, `project-init onboard`, which will get its own episode.

### A finding cross-checked, a fix sent back

The pilot didn't pass F1 on as is: it reread `validate.py` and confirmed the hole at the line Codex pointed to. Once it had my answer (more on that below), it wrote a correction brief and sent it to **the same executor session**, resumed with its full context. The brief goes through Herdr, with `herdr agent prompt`, and the registry keeps a record of the hand-off: the step carries `dispatched_at`, the time, and `dispatched_to`, the agent and the resumed session.

The fix follows Codex's idea: adding one more marker to the logs would change nothing. The reference assertion of the integration test must be broken in a fresh copy, act rerun, and the job required to fail **on that very assertion**. The fix commit adds `check_integration_really_runs()`, built around three constants:

```python
INTEGRATION_ASSERT = "    assert float(client.get(KEY)) == 212\n"
INTEGRATION_BROKEN = "    assert float(client.get(KEY)) == 213\n"
INTEGRATION_EVIDENCE = "assert 212.0 == 213"
```

An `echo` can print "1 passed". It cannot make pytest fail on `assert 212.0 == 213`.

### A reboot absorbed

Then the computer rebooted in the middle of the replay. Herdr restored the terminal panes, their labels and the agent names. The recovery still cost me one intervention, an estimated minute, relayed by the installation session. The precise instruction, though, came from the pilot, without a new authorisation from me: rerun the full replay, keep the partial one under an `-interrupted.txt` name, and remove only the two stopped act containers. That interrupted file is still in the mission's evidence.

The executor then ran three end-to-end trials with act. **A**, the two-`echo` variant: the validator rejects it, explaining that the integration test is not actually run. **B**, the broken assertion in the lab: the job fails on `AssertionError: assert 212.0 == 213`, the validator rejects. **C**, everything restored: exit code 0. With the regression checks from previous reviews, 31 cases out of 31 as expected.

### An independent review

Why Codex as reviewer? Because it is neither the model that wrote the code nor the one that pilots. Its instructions ask it to be adversarial: don't trust the executor's report, and recheck what matters on the named version. It starts with network access off (`network_access=false` in its launch arguments) and writes only its review file.

So what moves on without me comes down to five mechanisms:

- a registry that holds the project's rules, written once;
- a verification criterion the repository already provides;
- a pilot that cross-checks every finding before escalating it;
- briefs sent to the same session, with the hand-off recorded in the registry;
- an independent reviewer, without network, that doesn't trust the report.

---

## When the mission needs me

### A limit I wrote

The cap of three reviews was reached after review 3. Every extra review therefore went through me: I had authorised the fourth, the one that found F1. For the fifth, the pilot presented its request in a fixed shape, recorded as is in the missions registry:

```toml
[[missions.decisions]]
id = "D4"
question = "Authorize a correction cycle for review-4 F1 plus a fifth Codex review of the fix (authorized budget 4/4 used)?"
recommendation = "Yes: F1 is a real AC12 hole […] Give the fifth reviewer Docker access so act runs end to end (review 4 could not)."
alternative = "No: accept 555a230 with F1 as a documented limitation in report.md and the README, then decide the merge."
consequences = "Yes: one executor turn + one review (~30-45 min agent time, ~1 min of Xavier, plus approving Docker access for the reviewer). No: lab 4 can be validated without running the integration test; AC12 stays failed."
evidence = "docs/missions/2026-11-13-dynamic-workflows-labs/review-4.md#findings"
```

A question, a recommendation, an alternative, the consequences of each option, and the path to the evidence. It is the most reusable pattern of the workflow: I can decide without reopening the review, and I know where to look if I want to. My answer is then copied word for word into the decision's `status` field and into the mission.

### A recommendation to correct

Reread the recommendation: give Codex access to Docker, so that the fifth review runs act itself. It didn't say what to do if that access fell through. My answer added that case (in French, translated here):

> "If Codex can't run Docker, have the evidence produced in the authorised test environment and ask it to check the diff and that evidence. State who ran each trial and have the executor update report.md. The merge remains my decision."

In the end Codex didn't get Docker, and that fallback is what was used. It checked the diff, the static results and the executor's archived logs, without running act. Its fifth review attributes each trial to the Claude Code executor, with UTC timestamps, and concludes that the two-`echo` false positive is closed.

Here, I didn't just open a gate. I completed a plan.

### A scope or a merge

The same review 5 returned `PASS_WITH_RESERVATIONS` and opened a reservation: lab 3 had the same hole in its runner job, found by reading the code. It was outside the scope I had authorised. Codex didn't use it to request changes; it flagged it for me to decide. I authorised one cycle targeted at that point and two minor findings, then a sixth review. After the fix, 36 cases out of 36 as expected, and review 6 found nothing new.

That left the merge. I authorised it locally, no remote, no push, with this sentence: "la fusion ne transforme pas les parcours non vérifiés en parcours validés" (merging does not turn unverified paths into validated ones). The mission's global verdict stays `PARTIAL`, with ten open items. Integrating the code and declaring the work validated are two different decisions, and I only signed the first.

---

## Back at the terminal: what Herdr shows me

The gesture I care about is simple: I come back to the terminal after being away. I want to find the mission, read its state, and know whether a decision is waiting for me.

During the mission, it was **Herdr 0.9.1**, in TUI mode; today, I use **Herdr App 0.1.18**. What I see on screen comes from three sources:

| Source | What it brings |
| --- | --- |
| Herdr, natively | named terminals and agents, driven from the command line; JSON layouts with built-in blocks; JavaScript mods |
| My `tipunch-mission` layout | three columns: team, mission, validation; the decision block pinned **above** the terminal |
| Agent Mission Workflow's code | terminal labels set by `bin/aw herdr`, the `.amw-herdr.json` file published from the registry, and four mods: `tp-brand` shows a static logo and text, `tp-team` reads the terminal labels, `tp-decision` and `tp-evidence` load `.amw-herdr.json` through `shared/amw.js` (plus the journal, for `tp-evidence` only) |

A single layout choice answers "is a decision waiting for me?". The decision block has a fixed height and sits before the tabs and the terminal:

```json
{
  "id": "decision",
  "type": "block",
  "content": {
    "mod": "tp-decision"
  },
  "size": {
    "px": 168
  }
}
```

When I come back, the pending decision sits above what the agent is doing, not buried in its scrollback.

The validation column follows an equally direct path. The pilot writes the criteria in the registry, for example this one, taken from the mission that produced this article:

```toml
[[missions.criteria]]
id = "AC1"
label = "Article FR + EN, frontmatter conforme, épisode 1"
status = "pending"
evidence = "scripts/check-articles.py"
```

`bin/aw` copies them into `.amw-herdr.json`, and the `tp-evidence` mod displays them with ✓, ○ or ×. Herdr knows nothing about my missions: everything "mission" comes from the workflow's files.

These panels have two limits. A closed mission never shows up, and until the pilot has published criteria, the validation column shows only its heading, the message "Aucun critère publié : …" (no criteria published) and the journal if there is one, with no criterion cards. The GitHub Action Labs mission is closed and had no criteria; the screenshot therefore shows this article's mission, live. While preparing it, the mission and validation columns also stayed frozen for more than thirty minutes after a mission change; switching to another layout and back unfroze them, and the cause is not established.

![Herdr App with the tipunch-mission layout: on the left the team (pilot and executor), in the middle this article's mission and its pending PUBLISH decision, on the right its eight criteria and the log; the pilot's terminal is masked](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*The mission that produced this article, in Herdr App 0.1.18: the publication decision waits above the pilot's terminal, masked here.*

![Detail of column 02: the article's mission and the pending PUBLISH decision, "Publier l'article (push, PR, merge = mise en ligne) ?" (publish the article?), with its recommendation](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-mission.png)

---

## Calibrating, without claiming to measure

Agent Mission Workflow has a design target: that my active time on a mission stays under **20 %** of what it would be without it. I have no measurement to check it: `bin/aw attention summary` prints `ratio n/a`.

What I have are recorded interventions. On this mission, on the day of review 4, the pilot logged six: a status update, the authorisation of review 4, that of review 5, the restart after the reboot (relayed by the installation session), the lab 3 cycle, and the merge. It estimated them at one minute each, two for the merge; these are its estimates, I didn't time them.

One friction remains: the reviewer had Docker neither in review 4 nor in review 5, so end-to-end execution relied on the executor, and the review on its evidence. And the validators read the jobs' output: deliberately forged logs stay out of their reach, and the mission says so in black and white.

---

## The role of vibecoding in this project

Agent Mission Workflow is itself built with agents: as of 28 November 2026, 17 of the repository's 19 commits carry a Claude model's signature. It is made of plain files precisely so that a restarted agent, or another agent, picks up where the previous one stopped.

This article follows the same path. The pilot chose the mission and gathered the traces, a Claude Code executor wrote from those traces alone, and Codex reviews before I decide on publication. What the agents don't do here, as in GitHub Action Labs: decide on an extra review, a merge or a publication.

---

## So, when?

On this mission, I had to decide at three kinds of moments:

- when a limit I had written was reached: one more review than planned;
- when the pilot's recommendation didn't cover every case: the fallback if Codex had no Docker;
- when a scope or a merge had to be decided: lab 3, then the local integration on a `PARTIAL` verdict.

The rest, finding, cross-check, fix and evidence, moved on without a decision from me, because everything was in files the pilot knows how to reread. These three kinds of moments are decisions, not my only interventions: the recovery after the reboot took a minute of mine, even though the instruction sent to the executor came from the pilot.

What remains open: the 20 % target is not measured, and the mission told here closed on a `PARTIAL` verdict. The next two episodes are more hands-on: onboarding an existing repository with `project-init`, then reproducing this article's Herdr App layout.

The code is open, under the MIT licence: [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow). If you have several agents working on the same repository, I'm curious to see where you put your own gates: write to me, and let's compare setups.
