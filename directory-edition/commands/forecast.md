---
description: "Pipeline & Forecast: Review pipeline health, build the forecast and stress-test it."
---
Growth Intelligence request · capability: **Pipeline & Forecast**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **Pipeline & Forecast** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **Pipeline & Forecast**. The same evidence rules, governance and approvals apply.
