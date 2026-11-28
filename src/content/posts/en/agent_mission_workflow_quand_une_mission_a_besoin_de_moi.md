---
title: "Agent Mission Workflow: when does a mission really need me?"
date: "2026-11-28"
author: "Xavier GUERET"
description: "Episode 1 of the 'Agent Mission Workflow' series: a real mission, two echo lines that wrongly validated a lab, and what let the agents move on without me until the decisions that were mine to take."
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
imageAlt: "Crop of Herdr App during this article's mission: the pending PUBLISH decision and the success criteria"
draft: false
toc: true
series: "Agent Mission Workflow"
seriesOrder: 1
---
<!-- À CONFIRMER (Xavier) : en-tête provisoire recadré depuis la capture Herdr ; à remplacer par l'image générée depuis le prompt si tu le souhaites -->
*Episode 1 of the **"Agent Mission Workflow"** series — handing an idea to a pilot, letting agents work, and taking back control when a decision deserves my attention.*

## Two echo lines that validated a lab

On 14 November 2026, **Codex** returns its fourth review on a mission of **GitHub Action Labs**, my local training environment for GitHub Actions. Verdict: `CHANGES_REQUESTED`, on commit `555a230`. One major finding, F1:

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

I didn't find the hole, and I wasn't the first to check it. The pilot cross-checked it in the code, then asked me a question with a recommendation, an alternative and their consequences. My part was the decision. That's what this article is about: how a mission gets to that point without me, and what happens when it does.

---

## The setup: one mission, four roles

The mission is called `2026-11-13-dynamic-workflows-labs`. The 13 November brief: add three labs to GitHub Action Labs ("Piloter la CI", "Tester sur plusieurs environnements", "Réutiliser la configuration"), two guides, `gh` in the image, validators, evidence, a Codex review and a draft PR. Fifteen acceptance criteria, AC1 to AC15. AC12 says how validation must prove what it claims.

Four roles share the work:

- **me**, the owner: the brief and the reserved decisions;
- **the pilot**, a **Claude Code** session named `pilotage`: it keeps the registry, writes the briefs, dispatches, cross-checks findings and prepares my decisions;
- **the executor**, another Claude Code session (agent `exec-gal`), working in the project repository;
- **the reviewer**, Codex (agent `review`), network off, reviewing adversarially.

One point of chronology matters: this mission lived through the birth of the pilot. Reviews 1 to 3 took place on 13 November, before the control station existed. Back then the executor started the Codex reviewer, following the procedure in my `laptop-bootstrap` repository. The station was installed on the morning of the 14th, and the roles were revised during the installation: first Codex as pilot, then Claude Code `pilotage` in charge and Codex reviewing. Everything I describe from review 4 onwards was driven by that session.

The pilot's first test, at 11:31: a brand-new `pilotage` session, with no conversation context, receives "Fais-moi le point" (give me a status). Two minutes later it had found the active missions, the last verifiable versions (`555a230` for this one), the next actions and five pending decisions, **from the files alone**.

---

## Onboarding an existing repository

The pilot guesses nothing. It reads two TOML registries: one for projects, one for missions. `bin/aw check` validates them, `bin/aw point` gives the state, read-only.

GitHub Action Labs was registered by hand by the installation session on 14 November, as the single designated project. Later repositories, including this blog on 20 November, went through `project-init onboard`, starting from a read-only check. Here is the project entry, paths anonymised:

```toml
[[projects]]
id = "github-action-labs"
path = "<workspace>/github-action-labs"
missions_dir = "docs/missions"
family = "course"
workflow_doc = "<workspace>/laptop-bootstrap/docs/agent-workflow.md"
artifact_convention = "laptop-bootstrap-v1"
max_reviews = 3                   # = 2 correction cycles; a 4th needs Xavier's explicit authorization
notes = [
  "Owner lab session: Compose project github-action-labs on 127.0.0.1:8380/8381, volume github-action-labs_home — never touch it from an agent.",
]
```

The project's verification criterion already lives in the repository: each lab ships its `tools/validate.py`, static checks followed by scenarios replayed with **act**. The pilot doesn't have to invent it; it reuses it.

If I had to keep one line, it would be `max_reviews = 3`, with its comment. It's the piece of information I no longer repeat on every mission: how many reviews the agents can chain on their own, and who lifts the limit. The cap was reached after review 3. Reviews 4, 5 and 6 therefore all came through me, as D3, D4 and D5. The note about my running lab session plays the same role: a "never touch" rule written once, not restated in every brief.

---

## The hand-off between Claude Code and Codex

I'll follow a single decision, F1, from the finding to the evidence that closed it.

### The decision request

With D3, I had authorised the fourth review. On F1, the pilot didn't just pass the message on: it cross-checked the finding in `validate.py`, then presented decision D4 in a fixed shape. The question: authorise a correction cycle and a fifth review. The recommendation: "F1 is a real AC12 hole […] Fix is small and named by the reviewer". The alternative: "accept 555a230 with F1 as a documented limitation". The consequences: one executor turn and one review, "~1 min of Xavier". And the path to the evidence, `review-4.md#findings`.

My answer, as recorded in the mission (in French, translated here):

> "D4 yes. I authorise one correction cycle of F1 on AC12 by the same executor, then a fifth Codex review of the corrected commit. I want the evidence of both end-to-end trials with act: expected failure on the integration assertion and rejection by the validator, then success after restoring. If Codex can't run Docker, have the evidence produced in the authorised test environment and ask it to check the diff and that evidence. State who ran each trial and have the executor update report.md. The merge remains my decision."

### The fix

The pilot wrote a correction brief and sent it to **the same executor session**, resumed with its full context. The fix follows what Codex had proposed: break the reference assertion of the integration test in a fresh copy, rerun act, and require the integration job to fail **on that very assertion**. Codex had been clear: "Merely adding another fixed log marker leaves the same defect."

Commit `de6073b` adds `check_integration_really_runs()`. The heart of the change:

```python
INTEGRATION_ASSERT = "    assert float(client.get(KEY)) == 212\n"
INTEGRATION_BROKEN = "    assert float(client.get(KEY)) == 213\n"
INTEGRATION_EVIDENCE = "assert 212.0 == 213"
```

```python
        result.check(
            outcome == "failure"
            and INTEGRATION_EVIDENCE in output
            and INTEGRATION_NODE in output,
```

An `echo` can print "1 passed". It can't make pytest fail on `assert 212.0 == 213`.

### The three trials

Then the laptop rebooted, at 15:50, in the middle of the replay. More on that below. The full replay was restarted and the executor ran three end-to-end trials with act:

- **A**, the variant with the two `echo` lines: the validator exits with code 1. Exact excerpt of its diagnostic (the integration test is not really run):

  ```text
  job success sans `assert 212.0 == 213` sur integration/test_redis_store.py::test_conversion_round_trip_through_redis : le test d'intégration n'est pas réellement exécuté
  ```

- **B**, the assertion broken in the lab: the integration job fails on `AssertionError: assert 212.0 == 213`, the validator rejects;
- **C**, everything restored: code 0.

Together with the non-regression cases from earlier reviews: 31 out of 31 matched.

### The review that closes, and the one that opens

Codex still had no Docker. As asked in D4, it checked the diff, the static results and the interpretation of the archived logs, without running act. Its review 5 attributes each trial to the Claude Code executor, with UTC timestamps, and concludes: "The original echo-only false positive is closed."

Verdict `PASS_WITH_RESERVATIONS`. But the same review opens a reservation, O1: lab 3 has the same hole in its runner job, found by reading the code, outside D4's scope. Codex doesn't use it to request changes: it flags it so that I decide the scope. I answered D5: a targeted cycle on O1 and two minor findings, then a sixth review. Fix `5a208e7`, 36 out of 36 matched, review 6 with no new finding.

---

## What Herdr saved me from building

The gesture I care about here is simple: I come back to the terminal after being away. I want to find the mission, read its state, and know whether a decision is waiting for me.

During the November mission I used **Herdr 0.9.1**, as a TUI. Today the station runs in **Herdr App 0.1.18**. Three contributions need to be kept apart.

**What Herdr provides natively:**

- named terminals and agents, driven from the command line (`herdr agent start`, `prompt`, `read`, `get`);
- after the 14 November reboot, terminal panes, their labels and agent names restored;
- in Herdr App, JSON layouts with built-in blocks (`spaces`, `tabs`, `pane`, `workspace-status`) and hot-reloaded JavaScript mods.

**What I configured:**

- the `tipunch-mission` layout: a 232 px sidebar (01 — Équipe), a centre column, a 320 px column (03 — Validation);
- block 02 — Mission, fixed at 168 px, placed **above** the tabs and the active terminal;
- theme and fonts: Space Grotesk for the UI, JetBrains Mono 14 for the terminals.

**What Agent Mission Workflow's code does:**

- `bin/aw herdr` writes labels on the terminals: `amw.role`, `amw.name`, `amw.mission`;
- `bin/aw` publishes `.amw-herdr.json` from the mission registry;
- four mods share the screen: `tp-brand` draws the static top bar; `tp-team` builds the team from the terminal labels; `tp-decision` and `tp-evidence` load `.amw-herdr.json` and the mission journal through `shared/amw.js`. None of them guesses a role.

A single layout choice answers my question "is a decision waiting for me?": the decision block sits above the terminal, at a fixed height. When I come back, the pending decision is above what the agent is doing, not somewhere in its scrollback.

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

On the code side, a criterion follows a precise path to the screen. The pilot writes it in the registry (`[[missions.criteria]]`), the `herdr_payload()` function in `bin/aw` copies it into `.amw-herdr.json` on every `bin/aw check` (or `ack`, or `herdr publish`), and the `tp-evidence` mod displays it with ✓, ○ or ×. Herdr knows nothing about my missions. Everything "mission" comes from the workflow's files.

### What the panels don't show

I have to be honest about the limits observed on 28 November.

First: `herdr_payload()` skips missions whose status is `done`. A closed mission never shows up. When the pilot is focused on a closed mission, column 02 reads "Mission absente de …/.amw-herdr.json (close ou non publiée : bin/aw herdr publish)." (missing: closed or not published) and column 03 "Aucune mission active." (no active mission).

Second: criteria must be published. That day, none of the eight published missions had any. Column 03 would have read "Aucun critère publié : le pilote les ajoute au registre ([[missions.criteria]]) puis lance bin/aw check." (no criteria published).

A third limit showed up while preparing this screenshot. After switching the mission on display, columns 02 and 03 stayed on "Lecture de la mission…" and "Lecture du dossier de mission…" (loading) for more than thirty minutes, while column 01 kept updating. Reloading the same layout changed nothing; switching to another layout and back to `tipunch-mission` unblocked the panels. The cause is not established.

The GitHub Action Labs mission hits both: it's closed, it has no criteria, and it ran in the TUI. It cannot appear in these panels. So the screenshot below shows something else, live: **the mission that produced this article**, registered with its criteria.

![Herdr App with the tipunch-mission layout: the team on the left (pilot and executor), this article's mission and its pending PUBLISH decision in the centre, its eight criteria and the journal on the right; the pilot's terminal is masked](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr.png)

*The mission that produced this article, live in Herdr App 0.1.18. Column 01 — Équipe: the pilot and the article's executor, shown as "Terminé" (done). Column 02: the mission title and the open PUBLISH decision. Column 03: the eight criteria, all pending, then the journal. The pilot's terminal is masked. This is not the GitHub Action Labs mission, which is closed and therefore absent from the panels.*

![Close-up of column 02: the article's mission and the pending PUBLISH decision, "Publier l'article (push, PR, merge = mise en ligne) ?", with its recommendation](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-mission.png)

![Close-up of column 03: the eight success criteria of the article's mission (AC1 to AC6, AC8, AC9), each pending with its expected evidence, then the start of the journal](/images/posts/agent_mission_workflow_quand_une_mission_a_besoin_de_moi-herdr-validation.png)

*Both close-ups are crops of the same screenshot, with no other edit, so that the text of columns 02 and 03 stays readable.*

---

## Calibrating my interventions

The station has a target: my active time on a mission should stay under **20 %** of what it would be without the workflow. That's a design target, not a result. I have no measurement: `bin/aw attention summary` prints `ratio n/a`, and the baseline itself is an estimate, since I had no figure to give.

What I do have are attested interventions. On this mission, on 14 November, the pilot logged six of them: a status check, D3, D4, the recovery after the reboot, D5, and the merge. It estimated them at one minute each, two for the last one. These are the pilot's estimates, not timed minutes.

### A decision taken alone

The 15:50 reboot killed the running replay. Herdr restored the terminal panes, their labels and the agent names. The pilot then re-dispatched the executor with a precise instruction: rerun the full replay, keep the partial one as `-interrupted.txt`, and remove only the two stopped act containers. Nothing else. On my side, the recovery counted as one intervention, relayed by the installation session; the instruction itself came from the pilot, and the station's rules let it send work back to the same executor without asking me again. The file `replay-review4-de6073b-interrupted.txt` is still among the mission's evidence.

### A moment that needed my judgement

In its D4 request, the pilot recommended giving Codex Docker access, so that the fifth review would run act itself. My answer added something the recommendation didn't cover: if Codex can't run Docker, the executor produces the evidence in the authorised test environment, Codex checks the diff and that evidence, and we state who ran each trial. In the end Codex didn't get Docker, and that fallback is what was used. That's why review 5 attributes each trial to its executor.
<!-- À CONFIRMER (Xavier) : pourquoi as-tu préféré ce protocole à l'accès Docker pour Codex ? -->

Same at closure. I authorised a local merge, no remote, no push, with this sentence: "la fusion ne transforme pas les parcours non vérifiés en parcours validés" (merging does not turn unverified paths into validated ones). The mission's global verdict stays `PARTIAL`, with ten open items.

### A remaining friction

The reviewer had Docker neither in review 4 nor in review 5. For review 4, that means Codex established the defect by inspection and an isolated call, without an end-to-end act run. The answer is a division of labour (the executor runs, the reviewer cross-checks), not a single complete proof. And one limit stays written in black and white: the validators read job output; deliberately forged logs remain out of scope.

---

## The role of vibecoding in this project

Agent Mission Workflow is itself built with agents: as of 28 November 2026, 17 of the repository's 19 commits carry the signature of a Claude model. The station is made of plain files (TOML registries, Markdown artifacts, a `bin/aw` script, Herdr App mods) precisely so that a restarted agent, or a different one, picks up where the last one stopped.

This article follows the same path. The pilot chose the mission and gathered the traces, a Claude Code executor wrote from those traces only, and Codex reviews before I decide on publication. What the agents don't do here, just as in GitHub Action Labs: decide on an extra review, a merge or a publication.

---

## So, when?

A mission needs me when it hits a limit I wrote myself: one review more than planned, a wider scope, a merge. The rest (finding, cross-check, fix, evidence) can move on without me, as long as everything lives in files the pilot knows how to reread.

What remains open: the 20 % target isn't measured, and the mission told here closed on a `PARTIAL` verdict. The next episodes will go further into the station.

The code is open, under the MIT licence: [TiPunchLabs/agent-workflow](https://github.com/TiPunchLabs/agent-workflow).
