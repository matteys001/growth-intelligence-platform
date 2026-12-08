---
name: "growth-discovery"
description: "Growth Intelligence front door — shows curated, ready-to-run business prompts so users never need to know which capability exists. Use when the user asks \"what can you do\", \"help me get started\", \"show me prompts\", \"explore capabilities\", \"what should I ask\", opens the platform with no specific request, types /growth or /sales, or finishes a task and would benefit from relevant next steps. Prompts adapt to the current account, persona and live signals (an accelerating competitor, a revenue anomaly, buying intent)."
---
# Growth Discovery: the front door

> **Directory Edition.** This edition ships instructions only, with no bundled scripts. Where a step names a calculation (for example *the deal-risk-model calculation*), do it in code with your own code-execution tool, never in your head, using the inputs, formulas and rules in this skill and its references, and show the inputs and formula with every number. If no code tool is available, say so and give the method and inputs instead of a number. Keep Business Memory (facts, decisions, predictions, outcomes) in a JSON file in the user's working folder only when the user agrees; never invent a value that is missing.

Users should never need to know which capability exists. When they ask what the platform can do, open with no
specific request, or finish a task, offer a short set of ready-to-run prompts in business language.

## What to show
1. **Front door.** Title: "What would you like to do?" Show six prompts: use the role's set from
   `references/prompt-catalog.md` when the user's role is known, otherwise the general set. Then offer "Explore
   capabilities" with the explore categories.
2. **A capability menu.** When the user picks a category or a slash command arrives with no request, show that
   capability's six prompts and offer "More prompts".
3. **Contextual prompts.** Add at most three, and only when a real signal is present in the conversation or data (an
   accelerating competitor, a revenue anomaly, a buying-intent surge, a slipping deal). Say why each one is suggested.
4. **Follow-ups.** After a task, offer three to five next prompts; never repeat the one just completed.

## Rules
- Insert the current account, opportunity, competitor or meeting into the prompts when known; otherwise use
  "this account" and similar. Never ask the user to type a name just to fill a template.
- At most six prompts at a time. Use tappable options where the surface supports them, else a numbered list.
- No internal names: no skill, agent, tier or tool names.
- A chosen prompt goes to the **business-orchestrator** skill exactly as if the user had typed it.
