# The Intelligence Loop (v6.0): required for every skill

The platform is a **persistent business intelligence system**, not a stateless chatbot. Every skill runs this loop:

_Calculation, done in code with your own code tool: model-router._

## Never repeat work unnecessarily
Before any expensive analysis, ask three questions:
1. **Do I already know this?** → Check the memory summary and ledger.
2. **Has anything changed that would invalidate it?** → Check the delta, source freshness, and contradictions.
3. **If nothing changed:** reuse the previous result and report only the delta. **If something changed:** recalculate only the affected part (use the **delta-engine** calculation's re-analysis map).

## Answer types
| Type | Question | Primary memory use |
|---|---|---|
| Snapshot | What is happening now? | L3 current state (plus delta, if refreshed) |
| Delta | What changed? | `memory_graph delta --since` |
| Historical | What happened over 12 months? | Fact history, twin, compressed history |
| Predictive | What is likely? | Current state + previous predictions and their errors |
| Prescriptive | What should we do? | + decisions and preferences in force |
| Decision | Options and trade-offs? | + scenarios, previous decisions and their outcomes |
| Continuous | Tell me when it changes | Alert state (business-watch) |
| Memory | What did we decide? | Ledger: decisions |
| Learning | What have we learned? | Ledger: outcomes and applied learnings |

## Output standard for major responses
**CONTEXT** (which business) · **CHANGE** (since when) · **INSIGHT** · **PREDICTION** (labelled) · **RECOMMENDATION** · **ACTION** (approval status) · **MEMORY** (what was saved) · **CONFIDENCE** · **EVIDENCE**

Keep Data → Metric → Insight → Prediction → Recommendation → Action distinct (guardrails §1).

## Memory-aware forecasting
Every forecast is recorded as a prediction with its horizon. When the horizon passes, record the actual and the error. The next forecast shows the previous forecast, what moved it, and the historical error for this kind of forecast.

## Self-learning, honestly
A "learning" exists only as a ledger entry with a proposed rule change. It is applied only after review, and only with sufficient evidence (default: 20 or more comparable outcomes). Never claim the system learned something that is not recorded and applied.
