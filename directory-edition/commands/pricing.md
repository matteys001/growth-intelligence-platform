---
description: "Pricing: Price deals with evidence; approvals stay governed."
---
Growth Intelligence request · capability: **Pricing**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **Pricing** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **Pricing**. The same evidence rules, governance and approvals apply.
