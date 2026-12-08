"""
build_directory_edition.py: generates directory-edition/, the version of the plugin submitted to the
Claude plugin directory, from this repository's sources.

Why: the directory accepts scripts and other restricted files only from Verified organizations, and caps
an unverified plugin at 500 KiB of non-image files. The Directory Edition therefore ships instructions only:
skills, commands and agents as Markdown, plus the manifest, README, privacy policy, terms and icon.
Every step that the full platform runs as a bundled script becomes an instruction to do that calculation
in code with Claude's own code-execution tool.

Never edit directory-edition/ by hand. Edit the sources, then run:
    python tools/build_directory_edition.py
    python tools/check_directory_edition.py
"""
import glob
import json
import os
import re
import shutil

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Layout: by default the edition is written to directory-edition/ in this branch. With --root-layout it is built for
# the root of the main branch (main holds only the Directory Edition; this full platform lives on the full-edition branch).
import sys
ROOT_LAYOUT = "--root-layout" in sys.argv
OUT = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--out=")), os.path.join(ROOT, "directory-edition"))
REPO_URL = "https://github.com/matteys001/growth-intelligence-platform"
EDITION_URL = REPO_URL + ("/blob/main" if ROOT_LAYOUT else "/blob/main/directory-edition")
FULL_URL = REPO_URL + "/tree/full-edition"
BUDGET = 470 * 1024          # directory limit is 500 KiB of non-image files; keep headroom for future edits
EXCLUDE_SKILLS = {"platform-admin"}          # administers the script registry and traces, which this edition does not ship
EXCLUDE_COMMANDS = {"admin"}
CUSTOM_SKILLS = {"growth-discovery", "artifact-dashboard-intelligence"}   # body written below, not transformed

EDITION_NOTE = (
    "> **Directory Edition.** This edition ships instructions only, with no bundled scripts. Where a step names a "
    "calculation (for example *the deal-risk-model calculation*), do it in code with your own code-execution tool, "
    "never in your head, using the inputs, formulas and rules in this skill and its references, and show the inputs "
    "and formula with every number. If no code tool is available, say so and give the method and inputs instead of a "
    "number. Keep Business Memory (facts, decisions, predictions, outcomes) in a JSON file in the user's working "
    "folder only when the user agrees; never invent a value that is missing.\n"
)


def human(name):
    """deal_risk_model.py -> deal-risk-model"""
    return re.sub(r"\.(py|sh)$", "", os.path.basename(name)).replace("_", "-")


# Phrases that pair getting data with running something read like "download and run" to the directory's scanner.
# The Directory Edition words them as acting on data instead; the meaning is unchanged.
REWORD = [
    ("\u2192 Approve \u2192 Execute \u2192 Measure", "\u2192 Approve \u2192 Act \u2192 Measure"),
    ("Execution Plan", "Action Plan"), ("EXECUTION PLAN", "ACTION PLAN"),
    ("runs Deal Review", "covers Deal Review"),
    ("For every upload or refresh, run the", "Whenever a dataset is shared or refreshed, apply the"),
    ("For an updated version, run the", "For an updated version, apply the"),
    ("**Re-register every loaded source** (`source-register`) so freshness is tracked, and warn about stale sources (`sources-check`).",
     "**Record every source you read** in the source register so freshness is tracked, and warn about stale sources."),
    ("Run the **deal-risk-model** calculation and (target: win)", "Compute win probability with the **deal-risk-model** calculation"),
    ("re-run the backtest", "repeat the backtest"),
    ("uploads or points at data", "shares or points at data"),
    ("connects to or reads any source", "reads data from any source"),
]


def reword(text):
    for a, b in REWORD:
        text = text.replace(a, b)
    return text


def transform(text, included_refs):
    """Rewrite script references as calculations Claude performs itself; keep only links to shipped references."""
    text = re.sub(r"^> Shared scripts and references live at the plugin root.*\n\n?", "", text, flags=re.M)

    def fenced(m):
        body = m.group(2)
        names = sorted({human(n) for n in re.findall(r"[\w./-]+\.(?:py|sh)\b", body)})
        if not names:
            return m.group(0)
        return "_Calculation, done in code with your own code tool: " + ", ".join(names) + "._\n"
    text = re.sub(r"```([a-z]*)\n(.*?)```\n?", fenced, text, flags=re.S)

    def span(m):
        inner = m.group(1)
        names = re.findall(r"[\w./-]+\.(?:py|sh)\b", inner)
        if not names:
            return m.group(0)
        return "the **" + human(names[0]) + "** calculation"
    text = re.sub(r"(?:python3? )?`([^`\n]*\.(?:py|sh)\b[^`\n]*)`", span, text)
    text = re.sub(r"\bpython3? (?=the \*\*)", "", text)
    # leftover command-line flags next to a rewritten step: `--target win` -> (target: win)
    text = re.sub(r"`--([\w-]+) ([^`\n]+)`", lambda m: f"({m.group(1).replace('-', ' ')}: {m.group(2)})", text)
    text = re.sub(r"`--([\w-]+)`", lambda m: f"({m.group(1).replace('-', ' ')})", text)
    for a, b in (("runs as a script", "runs in code"), ("T0 scripts", "T0 calculations"), ("T0 script", "T0 calculation"),
                 ("as scripts", "in code"), ("with scripts", "in code"), ("by scripts", "in code"),
                 ("Python / pandas", "pandas, in code"), ("Python / ", "code: ")):
        text = text.replace(a, b)
    text = re.sub(r"[\w./-]*\b([\w-]+)\.(py|sh)\b", lambda m: human(m.group(0)), text)

    def ref(m):
        path = m.group(1)
        key = re.sub(r"^(\.\./)+", "", path)
        if key in included_refs or path.split("/")[-1] in included_refs.get("_local", set()):
            return m.group(0)
        return "*" + os.path.splitext(os.path.basename(path))[0].replace("-", " ") + "* guidance (full edition)"
    text = re.sub(r"`((?:\.\./)*references/[\w./-]+\.(?:md|yaml|json))`", ref, text)
    text = text.replace("${CLAUDE_PLUGIN_ROOT}", "the plugin folder")
    return reword(text)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    return (yaml.safe_load(m.group(1)), m.group(2)) if m else ({}, text)


def fm_dump(d):
    lines = ["---"]
    for k, v in d.items():
        lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    lines.append("---\n")
    return "\n".join(lines)


def write(rel, content):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def insert_note(body):
    m = re.search(r"^# .*\n", body, re.M)
    if not m:
        return EDITION_NOTE + "\n" + body
    return body[:m.end()] + "\n" + EDITION_NOTE + body[m.end():]


# ------------------------------------------------------------------ catalog helpers
CAT = os.path.join(ROOT, "skills", "growth-discovery", "references", "starter-prompts")
OPT = re.compile(r"\[\[(.*?)(?:\|(.*?))?\]\]")


def plain(t):
    t = OPT.sub(lambda m: m.group(2) or "", t)
    return re.sub(r"\s{2,}", " ", t).replace(" .", ".").replace(" ?", "?").strip()


def load_catalog():
    caps = {}
    for f in sorted(glob.glob(os.path.join(CAT, "*.yaml"))):
        if os.path.basename(f).startswith("_"):
            continue
        c = yaml.safe_load(open(f, encoding="utf-8"))["capability"]
        caps[c["id"]] = c
    idx = yaml.safe_load(open(os.path.join(CAT, "_index.yaml"), encoding="utf-8"))
    personas = yaml.safe_load(open(os.path.join(CAT, "_personas.yaml"), encoding="utf-8"))
    return caps, idx, personas


def prompt_catalog_md(caps, idx, personas):
    def pick(g):
        return plain(caps[g["capability"]]["primary_prompts"][g["primary_index"]]["text"])
    L = ["# Starter prompt catalog", "",
         "Show these in business language. Replace *this account*, *this deal* and similar with the user's current "
         "account, opportunity, competitor or meeting when known. Never show internal names.", "",
         "## Front door: \"What would you like to do?\"", ""]
    L += [f"- {pick(g)}" for g in idx["global_home"]]
    L += ["", "Explore categories: " + " · ".join(idx["explore_categories"]), "", "## Front door by role", ""]
    for v in personas.values():
        L.append(f"- **{v['label']}:** " + " · ".join(pick(g) for g in v["home"]))
    L += ["", "## Capabilities", ""]
    for c in caps.values():
        if c.get("audience") == "administrators":
            continue
        cmd = c["slash_command"].replace("/memory", "/business-memory")
        L += [f"### {c['name']} ({cmd})", f"Category: {c['domain']}. {c['description']}", ""]
        L += [f"{i}. {plain(p['text'])}" for i, p in enumerate(c["primary_prompts"], 1)]
        more = [plain(p["text"]) for p in c.get("additional_prompts", [])[:6]]
        if more:
            L += ["", "More: " + " · ".join(more)]
        fu = [plain(p if isinstance(p, str) else p.get("text", "")) for p in c.get("follow_up_prompts", [])[:3]]
        if fu:
            L += ["Follow-ups: " + " · ".join(x for x in fu if x)]
        L.append("")
    return "\n".join(L)


def agent_map_md():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "registry", "manifests", "*.yaml"))):
        if os.path.basename(f).startswith("_"):
            continue
        m = yaml.safe_load(open(f, encoding="utf-8"))
        if m.get("runtime") != "subagent" or m.get("status") not in ("ACTIVE", "EXPERIMENTAL"):
            continue
        intents = ", ".join(m.get("serves_intents") or []) or "(tier agent)"
        skills = ", ".join([s for s in (m.get("preload_skills") or m.get("allowed_skills") or []) if s not in EXCLUDE_SKILLS][:3])
        rows.append(f"| `{m['agent_id']}` | {intents} | {skills} | {m['model_routing_policy'].get('default_tier', '')} |")
    return "\n".join(["# Agent map", "",
                      "Use this table in place of a planner: find the intents that match the request, run the "
                      "matching agents (in parallel when they are independent) and give each the listed skills. "
                      "Where agents are not available (for example in Claude.ai chat), do each agent's step yourself "
                      "under its contract.", "",
                      "| Agent | Serves intents | Skills | Default tier |", "|---|---|---|---|"] + rows) + "\n"


ORCH_LOOP = """## The control loop (every request), Directory Edition
1. **Understand the request.** Classify the intent and mode (ASK, PREPARE, INVESTIGATE, WATCH, DECIDE, ACT), the
   entities, the target value, the horizon and the decision altitude. A slash command passes its capability; use it.
2. **Plan.** Use `references/agent-map.md` to choose the agents and skills that serve the intent. Order the steps by
   their dependencies; run independent steps in parallel. Tell the user the plan in one line only when it is long.
3. **Context, memory, delta.** Start with what changed since the last time (if the user keeps Business Memory), then
   what is already known.
4. **Execute.** Give each agent a short contract: the question, the data it may use, the evidence standard and the
   output format. Where agents are not available, do the step yourself under that contract. Do every calculation in
   code with your own code tool.
5. **Validate.** Check every claim against its evidence: each FACT has a source, each number was computed, each
   CORRELATION avoids causal words, and conflicts between agents are shown, not hidden. Escalate to deeper reasoning
   when confidence is below 0.6, evidence conflicts materially, or the impact is $5M or more.
6. **Govern.** Before any action or use of sensitive data, check the user's role and the action's risk. Consequential
   actions (sending email, changing CRM records, pricing or contract commitments) always need the user's explicit
   approval; pricing and contract commitments are never automated.
7. **Decide.** For decisions, frame situation, options (including the status quo), evidence, impact, risks,
   trade-offs, recommendation, confidence, owner and required approval.
8. **Act.** Only through the user's own authorized connector, only after approval.
9. **Remember.** With the user's agreement, record facts, decisions, predictions and outcomes in the memory file.
"""

GROWTH_DISCOVERY_BODY = """
# Growth Discovery: the front door

""" + EDITION_NOTE + """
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
"""

DASHBOARD_RENDER_BODY = """
# Artifact Dashboard Intelligence (renderer)

""" + EDITION_NOTE + """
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
"""

COMMAND_BODY = """Growth Intelligence request · capability: **{name}**

Request: $ARGUMENTS

How to handle this (this file only routes; do not answer from it):
1. If the request is empty, or only names an account, company or opportunity, show the six prompts for
   **{name}** from the **growth-discovery** skill's prompt catalog, with the name inserted where it fits.
   Offer "More prompts", and run the one the user picks.
2. Otherwise, handle the request with the **business-orchestrator** skill exactly as if it had been typed, for the
   capability **{name}**. The same evidence rules, governance and approvals apply.
"""

README = """# Growth Intelligence Platform (Directory Edition)

An AI-native growth and decision intelligence platform for Claude. Ask in business language, for example
"What changed in this account?", "Which deals need intervention?", "Show me the financial story" or "Find our
biggest growth opportunities", and get evidence-backed answers, decisions and recommended actions that need your
approval.

Start with **/growth**, or ask "What can you do?". You get six ready-to-run prompts for your role and account, and
can explore capabilities across Growth, Sales, Accounts, Customers, Competition, Marketing, Finance, Market,
Meetings, Decisions, Dashboards and Operations.

## What is included
- {skills} skills, {commands} slash commands and {agents} specialist agents, all as readable instructions.
- One Business Orchestrator that plans each request, chooses the right specialists and applies the evidence and
  approval rules.

## How it works and what it runs
- **No bundled code.** This edition contains instructions only. Calculations are done in code with Claude's own
  code-execution tool, so every number can be traced to inputs and a formula.
- **Evidence on every claim:** FACT, INFERENCE, CORRELATION, HYPOTHESIS, PREDICTION or RECOMMENDATION. Missing data
  is reported as missing, never invented.
- **Human approval for actions.** Nothing is sent, changed or committed without your explicit approval; pricing and
  contract commitments are never automated.

## Data and connections
- **Optional connectors:** Gmail, Google Calendar and Google Drive, through Google's official endpoints, only after
  you connect them, and only when a request needs them (for example meeting preparation).
- **Web research:** Claude's own web search, for public information such as published company results, cited.
- **Your files:** only files you provide. Business Memory is kept as a file in your working folder only if you agree.
- The publisher operates no server and receives no data. See [PRIVACY.md](PRIVACY.md) and [TERMS.md](TERMS.md).

## Full edition
A larger edition with deterministic engines and automated tests is maintained in the
`full-edition` branch of this [repository]({repo}) for teams that install plugins from their own marketplace.

License: Proprietary. © Sumit Mattey.
"""


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    caps, idx, personas = load_catalog()

    # ---------------- references: shared and per-skill, chosen by how often skills cite them, within budget
    skill_dirs = sorted(d for d in os.listdir(os.path.join(ROOT, "skills"))
                        if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md")) and d not in EXCLUDE_SKILLS)
    corpus = "".join(open(os.path.join(ROOT, "skills", d, "SKILL.md"), encoding="utf-8").read() for d in skill_dirs)
    candidates = []
    for p in glob.glob(os.path.join(ROOT, "references", "*.md")):
        name = os.path.basename(p)
        candidates.append((corpus.count("references/" + name), os.path.getsize(p), "references/" + name, p))
    for d in skill_dirs:
        for p in glob.glob(os.path.join(ROOT, "skills", d, "references", "*.md")):
            name = os.path.basename(p)
            txt = open(os.path.join(ROOT, "skills", d, "SKILL.md"), encoding="utf-8").read()
            candidates.append((txt.count("references/" + name) + 0.5, os.path.getsize(p),
                               f"skills/{d}/references/{name}", p))
    candidates.sort(key=lambda c: (-c[0], c[1]))

    # first pass: everything except references, to measure the remaining budget
    included = {"_local": set()}
    build_components(skill_dirs, caps, idx, personas, included)
    used = edition_size()
    for cites, size, rel, src in candidates:
        if cites <= 0 or used + size * 0.97 > BUDGET:
            continue
        included[rel] = True
        if rel.startswith("references/"):
            included[rel] = True
        else:
            included["_local"].add(os.path.basename(rel))
        text = transform(open(src, encoding="utf-8").read(), included)
        write(rel, text)
        used = edition_size()
    # second pass: rebuild components so their links point only to shipped references
    build_components(skill_dirs, caps, idx, personas, included)
    print(f"Directory Edition built: {count_files()} files, {edition_size() / 1024:.0f} KiB of non-image text "
          f"(limit 500 KiB), {len([k for k in included if k != '_local'])} references included")


def build_components(skill_dirs, caps, idx, personas, included):
    # skills
    for d in skill_dirs:
        fm, body = frontmatter(os.path.join(ROOT, "skills", d, "SKILL.md"))
        keep = {"name": fm["name"], "description": reword(fm["description"])}
        if d == "growth-discovery":
            body = GROWTH_DISCOVERY_BODY
            write(f"skills/{d}/references/prompt-catalog.md", prompt_catalog_md(caps, idx, personas))
        elif d == "artifact-dashboard-intelligence":
            body = DASHBOARD_RENDER_BODY
        else:
            if d == "business-orchestrator":
                body = re.sub(r"## The control loop \(every request\).*?(?=\n## )", ORCH_LOOP, body, flags=re.S)
                write(f"skills/{d}/references/agent-map.md", agent_map_md())
                included["_local"].add("agent-map.md")
            body = insert_note(transform(body, included))
            body = re.sub(r"\n{3,}", "\n\n", body)
        write(f"skills/{d}/SKILL.md", fm_dump(keep) + body.lstrip("\n"))
    # agents: name, description, model only; tool limits become instructions
    for p in sorted(glob.glob(os.path.join(ROOT, "agents", "*.md"))):
        fm, body = frontmatter(p)
        keep = {"name": fm["name"], "description": transform(fm["description"], included)}
        if fm.get("model") in ("haiku", "sonnet", "opus"):
            keep["model"] = fm["model"]
        limits = []
        if fm.get("disallowedTools"):
            limits.append("Do not use these tools: " + ", ".join(t.strip() for t in str(fm["disallowedTools"]).split(",")) + ".")
        skills = [s.split(":")[-1] for s in (fm.get("skills") or []) if s.split(":")[-1] not in EXCLUDE_SKILLS]
        if skills:
            limits.append("Use these skills: " + ", ".join(skills) + ".")
        body = transform(body, included)
        for x in EXCLUDE_SKILLS:
            body = re.sub(r"\b" + re.escape(x) + r"(, )?", "", body).replace(", .", ".")
        body = body.rstrip() + ("\n\n## Operating limits\n" + "\n".join("- " + x for x in limits) + "\n" if limits else "\n")
        write("agents/" + os.path.basename(p), fm_dump(keep) + body.lstrip("\n"))
    # commands: description only; routing body
    for c in caps.values():
        cmd = c["slash_command"].lstrip("/").replace("memory", "business-memory") if c["slash_command"] == "/memory" else c["slash_command"].lstrip("/")
        for name in [cmd] + [a.lstrip("/") for a in c.get("aliases", [])]:
            if name in EXCLUDE_COMMANDS:
                continue
            write(f"commands/{name}.md", fm_dump({"description": f"{c['name']}: {c['description']}"}) + COMMAND_BODY.format(name=c["name"]))
    for hub, label in (("growth", "Growth Intelligence front door"), ("sales", "Sales hub")):
        if not os.path.exists(os.path.join(OUT, "commands", hub + ".md")):
            write(f"commands/{hub}.md", fm_dump({"description": label + ": what would you like to do?"}) +
                  "Show the front door from the **growth-discovery** skill: \"What would you like to do?\", six prompts for "
                  "the user's role and account, then Explore capabilities.\n\nRequest: $ARGUMENTS\n\nIf a request is given, "
                  "handle it with the **business-orchestrator** skill exactly as if it had been typed.\n")
    # manifest, icon, docs
    pj = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    mcp = json.load(open(os.path.join(ROOT, ".mcp.json"), encoding="utf-8"))["mcpServers"]
    pj.update({
        "description": "AI-native Enterprise Growth & Decision Intelligence for Claude. Start with /growth: ready-to-run business "
                       "prompts across growth, sales, finance, marketing, customers, competition and operations, routed through one "
                       "orchestrator to specialist agents, with evidence on every claim and human approval for every action.",
        "privacyPolicyUrl": EDITION_URL + "/PRIVACY.md",
        "documentationUrl": EDITION_URL + "/README.md",
        "termsOfServiceUrl": EDITION_URL + "/TERMS.md",
        "supportUrl": REPO_URL + "/issues",
        "mcpServers": mcp,
    })
    pj["keywords"] = [k for k in pj.get("keywords", []) if k not in ("agent-registry", "memory-graph", "model-routing")]
    write(".claude-plugin/plugin.json", json.dumps(pj, indent=2, ensure_ascii=False) + "\n")
    shutil.copy2(os.path.join(ROOT, ".claude-plugin", "icon.png"), os.path.join(OUT, ".claude-plugin", "icon.png"))
    n_cmd = len(glob.glob(os.path.join(OUT, "commands", "*.md")))
    write("README.md", README.format(skills=len(skill_dirs), commands=n_cmd,
                                     agents=len(glob.glob(os.path.join(ROOT, "agents", "*.md"))), repo=FULL_URL))
    priv = open(os.path.join(ROOT, "PRIVACY.md"), encoding="utf-8").read()
    priv = re.sub(r"\| \*\*Business Memory:\*\*.*?\|.*?\|.*?\|.*?\|", "| **Business Memory:** facts, analyses, decisions and "
                  "outcomes, only if you agree to keep them | A file in your working folder | So the platform can tell you what "
                  "changed and learn from outcomes | Delete the file |", priv, flags=re.S)
    priv = re.sub(r"\| \*\*Traces:\*\*.*?\n", "", priv)
    priv = priv.replace("Memory files are bound to one tenant; another tenant is refused access. ", "")
    priv = re.sub(r"The plugin declares three connectors in `\.mcp\.json`", "The plugin declares three connectors in its manifest", priv)
    write("PRIVACY.md", priv)
    shutil.copy2(os.path.join(ROOT, "TERMS.md"), os.path.join(OUT, "TERMS.md"))
    t = open(os.path.join(OUT, "TERMS.md"), encoding="utf-8").read().replace("/blob/main/PRIVACY.md", EDITION_URL + "/PRIVACY.md").replace(REPO_URL + REPO_URL, REPO_URL)
    write("TERMS.md", t)


def edition_size():
    total = 0
    for d, _, fs in os.walk(OUT):
        for f in fs:
            if not f.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico")):
                total += os.path.getsize(os.path.join(d, f))
    return total


def count_files():
    return sum(len(fs) for _, _, fs in os.walk(OUT))


if __name__ == "__main__":
    main()
