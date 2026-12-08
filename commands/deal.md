---
description: "Deal Strategy: Assess a deal, find what could stop it, and plan the win."
---
Growth Intelligence request · capability: **Deal Strategy**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **Deal Strategy** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **Deal Strategy**. The same evidence rules, governance and approvals apply.
