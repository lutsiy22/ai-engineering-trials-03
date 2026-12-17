# AI Engineering Trials — Episode 03: the rockfall

Seven AI models get the same brief, word for word: build a shelter out of pine sticks that keeps a falling rock off a tent. A Blender rigid-body simulation then drops the rock onto every shelter, from higher and higher, until it gets through. Each model gets a damage report and one chance to rebuild.

**This repository was published before any model saw the task.** Right now it holds only the locked rules, prompts and simulation code. Every request, raw answer, design, simulation result and the cost ledger will be added after the competition.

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
