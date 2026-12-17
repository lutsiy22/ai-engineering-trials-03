Here are the results of Round 1. Every model has now seen how its own shelter did.

**Your shelter "{name}"** survived **{score} of 30 levels** (median of three drop points; levels survived before the first fail — {runs}).
{fail_text}

What the sensors recorded in the median run, on the level where it failed (or on Level 30 if it never failed):
- Lowest point the rock's centre reached: z = {depth} m (it touches the tent roof when its centre gets down to about z = 0.51 m).
- Largest movement of the tent: {move} mm (more than 20 mm is a fail).
- Joints that came apart: {broken} of {nodes} nodes.
- First joints to come apart (time from release, node index and its coordinates in your design):
{breaks}

Overall Round 1 ranking (levels survived): {ranking}

# Round 2

The rules are exactly the same as in Round 1. You may keep your design, improve it, or start over.

Your Round 1 design is below for reference:

```json
{design}
```

End your answer with one JSON object in a ```json code block in the same format as before, including a new "explanation" (max 60 words) of what you changed and why.
