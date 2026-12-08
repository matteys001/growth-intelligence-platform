"""
check_directory_edition.py: checks directory-edition/ against the plugin directory's rules for publishers
that are not a Verified organization (from the developer portal's validation report), then runs Claude Code's
own validator with the directory profile. Exits 1 on any finding.

Usage: python tools/check_directory_edition.py [path]      (default: directory-edition)
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ED = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "directory-edition")
IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico")
TEXT = (".md", ".txt", ".json", ".yaml", ".yml")
ALLOWED_FM = {"skills": {"name", "description"}, "agents": {"name", "description", "model"}, "commands": {"description"}}
MODELS = {"haiku", "sonnet", "opus", "inherit"}
PKG_FILES = re.compile(r"^(package(-lock)?\.json|npm-shrinkwrap\.json|pnpm-(lock|workspace)\.yaml|yarn\.lock|bun\.lockb?|"
                       r"requirements[\w.-]*\.txt|pyproject\.toml|Pipfile(\.lock)?|poetry\.lock|uv\.lock|setup\.(py|cfg)|"
                       r"\.npmrc|bunfig\.toml|uv\.toml|Gemfile(\.lock)?|go\.(mod|sum)|Cargo\.(toml|lock))$", re.I)
BUILD_FILES = re.compile(r"^(Makefile|CMakeLists\.txt|Taskfile\.ya?ml|(docker-)?compose\.ya?ml|Dockerfile|tasks\.json|justfile)$", re.I)
INTERP = re.compile(r"(?<![\w-])(python3?|bash|sh|zsh|node|deno|bun|ruby|perl|pwsh|powershell|cmd)(\.exe)?\s+(-\S+\s+)*"
                    r"[\w${}-]*[./][\w./${}-]*\w", re.I)   # the next token is a path or file name
INSTALL = re.compile(r"\b(curl|wget|pip3? install|npm (i|install)|npx|bunx|pnpm (dlx|add)|yarn (dlx|add)|uvx|pipx|"
                     r"uv (run|pip)|brew install|apt(-get)? install|choco install|winget install|git clone|"
                     r"Invoke-WebRequest|iwr|irm|Invoke-Expression|iex)\b", re.I)
SECRET = re.compile(r"(sk-ant-|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (RSA|OPENSSH) PRIVATE|\$\{?(GITHUB_TOKEN|GH_TOKEN|"
                    r"ANTHROPIC_API_KEY|OPENAI_API_KEY)\b)")
DEVICE = re.compile(r"^(con|prn|aux|nul|com\d|lpt\d)(\..*)?$", re.I)

findings = []


def add(rule, path, detail=""):
    findings.append((rule, os.path.relpath(path, ED), detail))


files = []
for d, dirs, fs in os.walk(ED):
    dirs[:] = [x for x in dirs if x != ".git"]          # Git's own folder is never published
    for name in dirs:
        if name in ("node_modules", ".claude", "bin", "hooks", "egress", "output-styles") or (name == ".claude-plugin" and d != ED):
            add("restricted folder", os.path.join(d, name))
    files += [os.path.join(d, f) for f in fs if f != ".git"]   # a worktree's .git pointer file is never published

seen_lower = {}
total = 0
for p in files:
    rel = os.path.relpath(p, ED)
    base = os.path.basename(p)
    low = rel.lower()
    # names that not every computer keeps
    for part in rel.split(os.sep):
        if re.search(r'[:*?"<>|\\]', part) or part.endswith((".", " ")) or DEVICE.match(part) or any(ord(c) > 127 for c in part):
            add("non-portable file name", p)
    if low in seen_lower:
        add("names differ only by capitalization", p, seen_lower[low])
    seen_lower[low] = rel
    # file types
    if not base.lower().endswith(IMG + TEXT) and base not in (".gitignore", "LICENSE"):
        add("restricted file type", p)
    if PKG_FILES.match(base):
        add("package-manager file", p)
    if BUILD_FILES.match(base) or "/.vscode/" in "/" + rel.replace(os.sep, "/"):
        add("build file", p)
    if base.lower() in ("claude.md", "claude.local.md", "agents.md"):
        add("CLAUDE.md or AGENTS.md", p)
    if base in ("hooks.json", ".lsp.json", "monitors.json", ".mcp.json", ".claude.json", "settings.json", "settings.local.json"):
        add("Claude Code configuration file", p)
    if rel.split(os.sep)[0] == ".claude-plugin" and not (base == "plugin.json" or base.lower().endswith(IMG)):
        add("extra file in .claude-plugin", p)
    size = os.path.getsize(p)
    if base.lower().endswith(IMG):
        if size > 2 * 1024 * 1024:
            add("image over 2 MB", p)
        data = open(p, "rb").read()
        if b"PK\x03\x04" in data:
            add("image looks like it holds a zip archive", p)
        continue
    total += size
    if size > 256 * 1024:
        add("file over 256 KiB", p, f"{size // 1024} KiB")
    raw = open(p, "rb").read()
    if raw.startswith(b"#!"):
        add("starts with #!", p)
    if b"\x00" in raw:
        add("NUL byte", p)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        add("not UTF-8", p)
        continue
    if text.startswith("﻿"):
        add("byte-order mark", p)
    if base.endswith(".json"):
        try:
            obj = json.loads(text)
            keys = json.dumps(obj)
            if base != "plugin.json" and re.search(r'"(hooks|env|permissions|command)"\s*:', keys):
                add("JSON holds settings", p)
        except ValueError as e:
            add("invalid JSON", p, str(e))
    # text rules (outside fenced code blocks where the rule is about prose)
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in INTERP.finditer(prose):
        add("names a file after a shell or interpreter", p, m.group(0))
    for m in INSTALL.finditer(text):
        add("download, install or launcher command", p, m.group(0))
    for m in re.finditer(r"[\w./-]+\.(py|sh|js|ts|ps1|bat|cmd|rb|pl)\b", prose):
        add("mentions a script file", p, m.group(0))
    for m in SECRET.finditer(text):
        add("credential or credential variable", p, m.group(0))
    for m in re.finditer(r"(?<![`\w])@[\w./-]+", re.sub(r"`[^`\n]*`", "", prose)):
        if "@" in m.group(0) and not re.match(r"@\w+\.\w+$", m.group(0)):
            add("@ reference without a backtick", p, m.group(0))
    if re.search(r"^\s*!`", text, re.M):
        add("! shell line", p)
    # frontmatter rules
    kind = rel.split(os.sep)[0]
    if kind in ALLOWED_FM and base.endswith(".md") and (kind != "skills" or base == "SKILL.md"):
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            add("missing or malformed frontmatter", p)
            continue
        fm_text = m.group(1)
        if fm_text.count("[") + fm_text.count("{") > 32:
            add("too many [ and { in frontmatter", p)
        try:
            fm = yaml.safe_load(fm_text)
        except yaml.YAMLError as e:
            add("frontmatter does not parse", p, str(e))
            continue
        extra = set(fm) - ALLOWED_FM[kind]
        if extra:
            add("frontmatter key outside the allowed list", p, ", ".join(sorted(extra)))
        if not isinstance(fm.get("description"), str) or not fm["description"].strip():
            add("description missing or not text", p)
        if "model" in fm and fm["model"] not in MODELS:
            add("model is not a plain model name", p, str(fm["model"]))
        for line in fm_text.split("\n"):
            if line and not re.match(r"^[A-Za-z][\w-]*: \S", line):
                add("frontmatter is not plain key: value lines", p, line[:60])

if total > 500 * 1024:
    add("non-image files over 500 KiB together", ED, f"{total / 1024:.0f} KiB")
if len(files) > 512:
    add("more than 512 files", ED, str(len(files)))

# .gitattributes files that apply to the plugin (in it or in any folder above it, up to the repository root):
# every rule that sets line endings (text, eol, crlf) must say eol=lf on its own line
d = ED
while True:
    ga = os.path.join(d, ".gitattributes")
    if os.path.exists(ga):
        for n, line in enumerate(open(ga, encoding="utf-8").read().splitlines(), 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            attrs = s.split()[1:]
            sets_eol = any(a in ("text", "crlf", "-crlf") or a.startswith(("text=", "eol=", "crlf=")) for a in attrs)
            if sets_eol and "eol=lf" not in attrs:
                add("line-ending rule without eol=lf in .gitattributes", ga, f"line {n}: {s}")
            if any(a.startswith(("filter", "export-ignore", "export-subst")) for a in attrs):
                add(".gitattributes rule that rewrites or hides files", ga, f"line {n}: {s}")
    if os.path.exists(os.path.join(d, ".git")) or os.path.dirname(d) == d:
        break
    d = os.path.dirname(d)

# README and license
readme = os.path.join(ED, "README.md")
if not os.path.exists(readme):
    add("README missing", ED)
else:
    words = len(re.sub(r"```.*?```", "", open(readme, encoding="utf-8").read(), flags=re.S).split())
    if words < 40:
        add("README under 40 words", readme, str(words))
pj = json.load(open(os.path.join(ED, ".claude-plugin", "plugin.json"), encoding="utf-8"))
if not (pj.get("license") or os.path.exists(os.path.join(ED, "LICENSE"))):
    add("license missing", ED)
for key in ("name", "version", "description", "author"):
    if not pj.get(key):
        add("plugin.json missing " + key, ED)
if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?", pj.get("name", "")):
    add("plugin name is not lowercase letters, digits and hyphens", ED, pj.get("name", ""))

# every relative link to a file inside the edition must resolve
for p in files:
    if not p.endswith(".md"):
        continue
    text = open(p, encoding="utf-8").read()
    for target in re.findall(r"`((?:\.\./)*references/[\w./-]+\.(?:md|yaml|json))`", text) + re.findall(r"\]\((?!https?:|#)([^)\s]+)\)", text):
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), target))):
            add("link to a file that is not in the edition", p, target)

# Claude Code's own validator, directory profile, warnings as errors
cli = subprocess.run(["claude", "plugin", "validate", "--profile", "directory", "--strict", ED], capture_output=True, text=True)
if cli.returncode != 0:
    add("claude plugin validate --profile directory --strict failed", ED, (cli.stdout + cli.stderr)[-600:])

print(f"Checked {len(files)} files, {total / 1024:.0f} KiB of non-image text (limit 500 KiB).")
if findings:
    for rule, path, detail in findings:
        print(f"  FINDING  {rule}: {path}" + (f"  [{detail}]" if detail else ""))
    print(f"{len(findings)} finding(s).")
    sys.exit(1)
print("No findings. Claude Code validator (directory profile, strict): passed.")
