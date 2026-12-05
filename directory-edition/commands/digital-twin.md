---
description: "Customer Digital Twin: The customer's current state, history, forecast and what-ifs."
---
Growth Intelligence request · capability: **Customer Digital Twin**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **Customer Digital Twin** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **Customer Digital Twin**. The same evidence rules, governance and approvals apply.
