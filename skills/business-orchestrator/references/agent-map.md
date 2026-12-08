# Agent map

Use this table in place of a planner: find the intents that match the request, run the matching agents (in parallel when they are independent) and give each the listed skills. Where agents are not available (for example in Claude.ai chat), do each agent's step yourself under its contract.

| Agent | Serves intents | Skills | Default tier |
|---|---|---|---|
| `account-intelligence-agent` | dashboard | customer-digital-twin, account-intelligence-swot-planning, relationship-intelligence | T2 |
| `action-workflow-agent` | (tier agent) | action-center, business-memory | T1 |
| `competitive-intelligence-agent` | (tier agent) | competitive-intelligence, win-loss-intelligence, knowledge-intelligence | T2 |
| `competitive-thread-agent` | competitive, competitive_ground, opportunity_discovery, account_strategy, deal_analysis, account_intelligence, account_change, dashboard | competitive-thread-intelligence | T2 |
| `customer-growth-agent` | (tier agent) | renewal-expansion-radar, customer-digital-twin, growth-opportunity-discovery | T2 |
| `dashboard-intelligence-agent` | dashboard | dashboard-intelligence | T2 |
| `data-intelligence-agent` | (tier agent) | data-intelligence, business-context-discovery, business-memory | T1 |
| `deal-strategy-agent` | (tier agent) | deal-intelligence, relationship-intelligence, pricing-intelligence | T2 |
| `executive-decision-agent` | (tier agent) | decision-intelligence, scenario-planner, business-intelligence-copilot | T3 |
| `financial-intelligence-agent` | financial_story, opportunity_discovery, account_strategy, account_intelligence, account_change, decision, cross_functional, business_health, dashboard | financial-intelligence | T2 |
| `governance-risk-agent` | (tier agent) | business-memory | T2 |
| `growth-analyst` | (tier agent) | business-memory |  |
| `growth-expert` | (tier agent) | business-memory |  |
| `growth-light` | (tier agent) |  |  |
| `growth-strategist` | (tier agent) | business-memory |  |
| `market-intelligence-agent` | (tier agent) | market-intelligence, business-memory | T2 |
| `marketing-intelligence-agent` | marketing_view, opportunity_discovery, account_strategy, account_intelligence, account_change, customer_health, business_health, dashboard | marketing-intelligence | T2 |
| `meeting-intelligence-agent` | (tier agent) | meeting-intelligence-brief, meeting-follow-through, relationship-intelligence | T2 |
| `opportunity-agent` | (tier agent) | growth-opportunity-discovery, account-intelligence-swot-planning, competitive-intelligence | T2 |
| `outcome-learning-agent` | (tier agent) | business-memory, win-loss-intelligence | T2 |
| `pipeline-forecast-agent` | (tier agent) | pipeline-forecast-intelligence, deal-intelligence, scenario-planner | T2 |
| `pricing-commercial-agent` | (tier agent) | pricing-intelligence, scenario-planner, business-memory | T3 |
| `relationship-agent` | dashboard | relationship-intelligence, meeting-follow-through, business-memory | T2 |
| `research-agent` | (tier agent) | knowledge-intelligence, business-memory | T1 |
| `solution-architect-agent` | (tier agent) | solution-architecture, knowledge-intelligence, rfp-response-composer | T3 |
