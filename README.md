# AI Engineering Trials — Episode 03: the rockfall

Seven AI models got the same brief, word for word: build a shelter out of pine sticks that keeps a falling rock off a tent. A Blender rigid-body simulation then dropped the rock onto every shelter, from higher and higher, until it got through. Each model got a damage report and one chance to rebuild.

**The rules, prompts and simulation code were published here before any model saw the task** (tag `lock-1`, 2026-12-17 09:10:13 −0500; the first model request in [`engine/runs/ledger.json`](engine/runs/ledger.json) is at 09:26:32). After the contest we added every request and every raw answer from every model, every design, every simulation result and the cost ledger.

## Results

Round 2 is the final result. The score is the number of levels survived before the first fail, as the median of three drops. A tie goes to the shelter that uses less wood.

| Place | Model | Shelter | Round 2 | Drops (centre / −0.18;−0.12 / +0.18;+0.12) | Wood | Round 1 |
|---|---|---|---|---|---|---|
| 1 | GPT-6.3 Astra | Glancing Blow | 30 | 10 / 30 / 30 | 19.0235 m | 30 |
| 2 | Kimi K3.1 Pro | Twin Pyramid Truss Mk II | 30 | 21 / 30 / 30 | 19.3600 m | 30 |
| 3 | DeepSeek V4.1 | Braced Octa-Pyramid Shelter | 30 | 30 / 30 / 30 | 19.8995 m | 30 |
| 4 | Gemini 4 Carbon | Glancing Arch Space Shield | 30 | 30 / 30 / 30 | 19.9017 m | 29 |
| — | Grok 4.7 | Tripod Crown | disqualified | | | 6 |
| — | Claude Fable 5.2 | — | | | | disqualified |
| — | Qwen4 Max | — | | | | disqualified |

All four finalists survived all 30 levels; the places were decided by wood alone. DeepSeek beat Gemini by 2.2 mm.

- **Claude** and **Qwen** returned no design in Round 1. Both attempts of each ended at the 70,000-token limit while still thinking (`finish_reason: length`). See [`engine/runs/round1/claude/`](engine/runs/round1/claude/) and [`engine/runs/round1/qwen/`](engine/runs/round1/qwen/).
- **Grok** was disqualified in Round 2. Its rebuild broke the new 20° rule; its fix put nodes outside the shelter zone (x = ±0.62 m, z = 1.06 m). See [`engine/runs/round2/grok/`](engine/runs/round2/grok/).
- **DeepSeek**'s first Round 2 answer broke three rules (a 15.5° joint, 21.73 m of wood, a 4.9 cm gap); its fix returned the Round 1 design. **GPT** kept its design unchanged.

Full numbers: [`engine/results/round1.json`](engine/results/round1.json), [`engine/results/round2.json`](engine/results/round2.json).

## Rules in short

The full brief the models will see is in [`engine/prompt_round1.md`](engine/prompt_round1.md); the Round 2 brief is in [`engine/prompt_round2.md`](engine/prompt_round2.md).

- Pine sticks 3 × 3 cm, each 5–80 cm long, 20 m of wood in total.
- Shelter zone 1.2 × 1.2 m, up to 1.0 m tall, at least 3 ground anchors.
- The tent: a 0.6 × 0.6 × 0.4 m box, 30 kg, in the middle. No stick may come within 2.5 cm of it.
- Bolted joints: strong in tension and compression, weak in bending. They are four times as strong as the glued joints of episodes 01 and 02 — with the old ones, no roof stopped even the first drop. Anchors are three times as strong as a joint, but can be torn out.
- Two sticks that don't share a node must stay at least 5 cm apart. **New:** two sticks that share a node must meet at an angle of at least 20°.
- The rock: 3 kg, 24 cm wide. At Level N it is dropped from 1.0 + 0.10·N m. Every level is a fresh drop onto a fresh shelter.
- Out when the rock touches the tent, or debris pushes the tent by more than 2 cm.
- Three drop points per shelter: (0, 0), (−0.18, −0.12) and (+0.18, +0.12). The median counts. Tie → less wood wins.

## Reference designs

Before the lock, the engine was checked on four designs of our own ([`engine/_тест_эталоны/`](engine/_тест_эталоны/)):

| Design | Wood | Score | Drops |
|---|---|---|---|
| Flat grid on posts with braces | 19.92 m | 25 | 30 / 18 / 25 |
| Gable roof | 17.51 m | 7 | 4 / 11 / 7 |
| Triangular trusses | 18.19 m | 3 | 3 / 3 / 6 |
| Four posts, light roof | 8.55 m | 0 | 0 / 0 / 0 |

## Fingerprints

The rules and the engine are locked at tag `lock-1`, and their SHA-256 hashes are in [`LOCK_LOG.md`](LOCK_LOG.md). To check them:

```
python verify_fingerprints.py
```

It checks each file at the git tag `lock-1` and again at `HEAD`. Nothing in the engine changed after the lock.

## Honesty notes

- **Conflict of interest.** The test rig, the scoring scripts and much of the video were built with help from Claude, which is also a contestant. That is why the code was locked and published before the contest, and every judgement call was made by a human and logged in [`LOCK_LOG.md`](LOCK_LOG.md).
- **Judgement calls.** Gemini 4 Neon was replaced by Gemini 4 Carbon before the lock. The account was topped up when it ran dry in the middle of Round 1: that request was refused with HTTP 402 and not charged, so no model lost a turn. Round 2 ran on the same 30-level scale even after it was clear the scale was too short.
- **The scale was too short.** Most models built steep roofs that deflect the rock onto the ground beside the tent, which the rules allow. Our own test shelters were flat or shallow and never tried that, so the scale tops out too early and three of four finalists never failed a single drop.
- **Engine quirk.** Grok's Round 1 design has two sticks lying flat on the ground between anchors (nodes 0–1 and 3–4). In the first frames the simulation knocks them 1–3 cm loose and their anchors count as torn out before the rock falls. We did not find the cause. Re-running Grok's design without those two sticks (18.43 m of wood) gives 7 (1 / 7 / 9) instead of 6 (1 / 6 / 8): same place. This was a diagnostic run, not part of the locked results, and it is not stored here. The official result is unchanged.
- **Token counts.** All models were called through OpenRouter with the same prompt and a 70,000 output-token limit. Grok's answers were billed at 119,745 and 103,035 tokens in Round 1 and 108,110 in its Round 2 fix, above that limit; we don't know why. Gemini's first Round 1 attempt stopped at its provider's 65,536-token ceiling.
- **Simulation, not wood.** This is a Blender rigid-body simulation: a perfectly round rock, a perfectly flat ground, a straight drop. The bolted joints are four times as strong as the glued joints of episodes 01 and 02; that is an assumption, because with glue no roof held even the first drop.
- **Cost.** Total API cost of the contest: $12.55 (18 paid requests, including failed attempts), from [`engine/runs/ledger.json`](engine/runs/ledger.json).
- Model names are shown as text only. No company sponsored or reviewed this video.

## What's where

| Path | What it is |
|---|---|
| `engine/rockfall.py` | The Blender simulation: builds a design, drops the rock, records what happened |
| `engine/validate.py` | Checks an answer against the rules; its error messages are what the models got back |
| `engine/score.py` | Runs the levels for the three drop points and takes the median |
| `engine/run_round.py` | Sends the prompt to every model, validates answers, gives one repair attempt |
| `engine/prompt_round1.md`, `prompt_round2.md`, `models.json` | The briefs and the model list |
| `engine/runs/roundN/<model>/` | `request.json`, raw `response_N.json`, the answer text `answer_N.md`, `errors_N.txt` if the answer broke a rule, `DISQUALIFIED` if it was out |
| `engine/runs/ledger.json` | Every paid request: model, tokens, seconds, cost, time |
| `engine/designs/roundN/` | The accepted designs |
| `engine/sim/roundN/<model>/res_LNN_hK.json` | One simulated drop: level NN, drop point K (0: centre, 1: −0.18; −0.12, 2: +0.18; +0.12) |
| `engine/results/` | Final scores per round |
| `engine/_тест_эталоны/` | The four reference shelters used to check the engine before the lock |
| `engine/score_round2.log` | Console log of the Round 2 scoring, in Russian |
| `LOCK_LOG.md` | The lock log |

To re-run a simulation you need Blender 5.3 (`BLENDER` environment variable, or the default path in `score.py`).
