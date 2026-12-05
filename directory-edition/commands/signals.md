---
description: "Growth Signals: Connect signals across functions into growth and risk patterns."
---
Growth Intelligence request · capability: **Growth Signals**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **Growth Signals** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **Growth Signals**. The same evidence rules, governance and approvals apply.
