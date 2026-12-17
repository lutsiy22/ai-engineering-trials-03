You are one of several AI models competing in an engineering challenge. Every model receives exactly this message. Your design will be built automatically from your answer — exactly as written, with no human corrections — and tested in a physics simulation. The results will be shown publicly in a video.

# The challenge: a shelter that survives a rockfall

Design a shelter made of wooden sticks. It stands over a tent on the ground. A rock falls onto it from above, from higher and higher, until the rock gets through and touches the tent. The shelter that holds against the highest drop wins.

## Materials and rules

- **Sticks:** pine, square cross-section 3 cm × 3 cm, density 500 kg/m³. Every stick is a straight member between two nodes.
- **Stick length:** each stick must be between 0.05 m and 0.80 m long.
- **Material budget:** the total length of all sticks must be at most 20.0 m.
- **Shelter zone:** every node must satisfy −0.60 ≤ x ≤ 0.60, −0.60 ≤ y ≤ 0.60 and 0 ≤ z ≤ 1.00 (metres). The ground is z = 0.
- **The tent:** a box from x = −0.30 to 0.30, y = −0.30 to 0.30, z = 0 to 0.40, standing on the ground, 30 kg. It is not part of your design. **No stick may enter it:** the centre line of every stick must stay at least 2.5 cm away from the tent box.
- **Anchors:** nodes at exactly z = 0 are anchored to the ground. You need at least 3 of them. An anchor is three times as strong as a joint, but it can be torn out.
- **Joints:** sticks are connected only at shared nodes. At a node, every pair of sticks meeting there is bolted together. Joints are strong in tension, compression and shear, but **weak in bending**: a joint resists only a small bending moment before it cracks and starts to behave like a pin (hinge). A joint that is pulled or sheared too hard breaks completely.
- **No crossing sticks:** two sticks that do not share a node must stay at least 5 cm apart (centre line to centre line). If you want two sticks to cross, split them with a shared node at the crossing point.
- **No overlapping sticks:** two sticks that meet at the same node must form an angle of at least 20° between them.
- **Limits:** at most 300 nodes and 400 sticks.

## The test

- **The rock:** a ball 0.24 m in diameter, 3 kg. It is dropped from rest and falls straight down.
- **Levels:** at Level N the rock's centre is released at a height of 1.00 + 0.10·N m above the ground (Level 1: 1.10 m, Level 30: 4.00 m). Without a shelter, the rock hits the tent at every level.
- Every level is a fresh drop onto a fresh, undamaged shelter.
- **Fail:** the rock touches the tent, or debris pushes the tent by more than 2 cm.
- **Score:** the number of levels survived before the first fail (0–30). Each shelter is tested three times, with the rock dropped above three points: (x, y) = (0, 0), (−0.18, −0.12) and (+0.18, +0.12). The median counts.
- **Tie-break:** less total stick length wins.

## What to send back

Think it through as carefully as you like, then end your answer with **one** JSON object in a ```json code block, in exactly this format:

```json
{
  "name": "short name for your shelter, max 30 characters",
  "nodes": [[x, y, z], ...],
  "members": [[i, j], ...],
  "explanation": "why your shelter will hold, max 60 words, plain English"
}
```

- `nodes`: coordinates in metres.
- `members`: each stick as a pair of node indices (0-based, into `nodes`).

Only the last ```json block in your answer is used. If it breaks a rule, you will be told which rule and get **one** chance to send a corrected JSON; a second invalid answer is disqualified.
