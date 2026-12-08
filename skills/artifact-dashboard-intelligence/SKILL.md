---
name: "artifact-dashboard-intelligence"
description: "Artifact Dashboard renderer — turns a Dashboard Contract (schemas/dashboard.schema.json) into the Enterprise Growth Command Center, an interactive, self-contained Claude Artifact in the Growth Intelligence Design System (light/dark, 12-column grid, KPI strip, state of the business, what changed, trends, growth drivers, opportunity radar, risk matrix, competitive threads and timeline, financial, marketing, relationship map, SWOT, health, actions, scenario lab, comparisons, drill-down, evidence drawer, cross-filtering, Ask Intelligence). Use after dashboard-intelligence has built a contract, when the user wants to see or publish the dashboard. Contains no business logic."
---
# Artifact Dashboard Intelligence (renderer)

> **Directory Edition.** This edition ships instructions only, with no bundled scripts. Where a step names a calculation (for example *the deal-risk-model calculation*), do it in code with your own code-execution tool, never in your head, using the inputs, formulas and rules in this skill and its references, and show the inputs and formula with every number. If no code tool is available, say so and give the method and inputs instead of a number. Keep Business Memory (facts, decisions, predictions, outcomes) in a JSON file in the user's working folder only when the user agrees; never invent a value that is missing.

Turn a Dashboard Contract built by the **dashboard-intelligence** skill into the Enterprise Growth Command Center:
one self-contained, interactive HTML page published as a Claude Artifact where the surface supports it.

## Rules
- **Display only.** Every number, delta, label and colour meaning comes from the contract. Compute nothing here.
- **Missing data shows "Not available"** with what is needed, never zero.
- **Evidence on every number:** a small provenance mark opens source, date, confidence and claim type.
- **Same value everywhere:** a figure shown in two widgets must match.
- **Label demo data** with a visible banner when the contract says the data is demonstration data.

## Layout
Header (entity, segment, period, as-of date, confidence) · view tabs · KPI strip (value, delta, previous, sparkline,
confidence) · state of the business (claims tagged FACT / INFERENCE / HYPOTHESIS) · what changed · trends · growth
drivers · opportunity radar · risk matrix · competitive threads with timeline · financial, marketing and relationship
panels · health dimensions (no single composite score) · actions marked "needs approval" · scenario lab.

## Design
Follow `../dashboard-intelligence/references/dashboard-design-system.md` when it is included; otherwise use a calm
institutional style: graphite and cool-white surfaces, one blue-teal accent (#0F5C78), red only for risk, tabular
numerals, a 12-column grid, light and dark themes, no gradients or emoji.

## Before publishing
Check at 1280, 1440 and 1920 px: no horizontal overflow, no truncated values, no overlapping labels.
