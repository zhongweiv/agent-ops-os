#!/usr/bin/env python3
"""10-gate validator for AgentOps OS: privacy, links/images, parity, budgets, plugin schema, symbols, author, assets, scripts/conflicts, drift."""

from __future__ import annotations

import argparse
import base64
import filecmp
import json
import py_compile
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_adapters  # noqa: E402

PLUGIN_ALLOWED_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

# Encoded private tokens so the validator itself never contains literal sensitive words.
ENCODED_PRIVATE_TOKENS = [
    "d2lsc29u",
    "emhvbmd3ZWl2QGdtYWls",
    "Z2V0YXBp",
    "a2FlbGlz",
    "ZWx1bnZp",
    "aG9uZXlraWQ=",
    "c2hpbmV3YXk=",
    "Z2V0dmlw",
    "d2F3YXp6",
    "eGluaGFua3I=",
    "NTE1NjE4NjEwMjI2",
    "MTY5MjE1MTkxMDEx",
    "Y2MueXp6dA==",
    "YjRkMjAxNg==",
    "NDAwNTE=",
    "b21ldmFp",
    "dHRrZXk=",
    "ODhhcGk=",
]
BANNED_GEO_WORDS = [
    base64.b64decode("5rW35aSW").decode("utf-8"),
    base64.b64decode("5Zu95YaF").decode("utf-8"),
]
ALLOWED_EMAIL_SUFFIXES = ("@users.noreply.github.com", "@example.com", "@example.org")
ARROW_RE = re.compile(r"[\u2190-\u21FF\u27F5-\u27FF\u2900-\u297F]")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
WIN_USER_PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+([A-Za-z0-9._-]+)")
UNIX_USER_PATH_RE = re.compile(r"(?:/Users/|/home/)([A-Za-z0-9._-]+)")
SECRET_RE = re.compile(
    r"(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|rk_live_[A-Za-z0-9]+|pk_live_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
IPV4_RE = re.compile(r"\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b")
SAFE_IPV4_PREFIXES = ("127.", "0.", "192.0.2.", "198.51.100.", "203.0.113.")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
HTML_IMG_SRC_RE = re.compile(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']", re.I)


def iter_repo_text_files() -> list[Path]:
    files: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if ".git" in rel_parts or "__pycache__" in rel_parts:
            continue
        if p.suffix.lower() in {".md", ".mdc", ".json", ".yml", ".yaml", ".py", ".sh", ".ps1", ".svg", ".windsurfrules"}:
            files.append(p)
    return sorted(files)


ALLOWED_ATTRIBUTION_FILES = {
    "README.md",
    "README.zh-CN.md",
    "CHANGELOG.md",
    "mkdocs.yml",
    "docs/index.md",
    "docs/zh/index.md",
}
_PUB_DOMAIN = base64.b64decode("Z2V0YXBpLnBybw==").decode("utf-8")
_PUB_GH_ORG = base64.b64decode("aHR0cHM6Ly9naXRodWIuY29tL2dldGFwaS1wcm8=").decode("utf-8")
PUBLIC_ORIGIN_ALLOWED_RES = [
    re.compile(rf"https://{re.escape(_PUB_DOMAIN)}(?:/models|/docs)?(?![a-z0-9./?_-])", re.I),
    re.compile(rf"{re.escape(_PUB_GH_ORG)}(?![a-z0-9./?_-])", re.I),
    re.compile(rf"built%20by-{re.escape(_PUB_DOMAIN)}(?=-0f172a)", re.I),
    re.compile(rf"(?<![a-z0-9.]){re.escape(_PUB_DOMAIN)}(?![a-z0-9.])", re.I),
]


def gate_privacy(files: list[Path]) -> list[str]:
    errs: list[str] = []
    private_tokens = [base64.b64decode(t).decode("utf-8").lower() for t in ENCODED_PRIVATE_TOKENS]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")
        low = txt.lower()
        if rel in ALLOWED_ATTRIBUTION_FILES:
            for rx in PUBLIC_ORIGIN_ALLOWED_RES:
                low = rx.sub("", low)
            if "utm_" in low:
                errs.append(f"[privacy] {rel}: unexpected UTM parameter in public attribution file")
        for tok in private_tokens:
            if tok in low:
                errs.append(f"[privacy] {rel}: matched forbidden private token (len={len(tok)})")
        for m in EMAIL_RE.findall(txt):
            if not m.lower().endswith(ALLOWED_EMAIL_SUFFIXES):
                errs.append(f"[privacy] {rel}: unexpected email {m}")
        for u in WIN_USER_PATH_RE.findall(txt):
            if u.lower() not in {"user", "yourname", "username", "runner"}:
                errs.append(f"[privacy] {rel}: leaked Windows user path ({u})")
        for u in UNIX_USER_PATH_RE.findall(txt):
            if u.lower() not in {"user", "yourname", "username", "runner"}:
                errs.append(f"[privacy] {rel}: leaked Unix user path ({u})")
        if SECRET_RE.search(txt):
            errs.append(f"[privacy] {rel}: matched secret/key pattern")
        for match in IPV4_RE.finditer(txt):
            ip = match.group(0)
            octets = [int(x) for x in match.groups()]
            if all(0 <= o <= 255 for o in octets) and not ip.startswith(SAFE_IPV4_PREFIXES):
                errs.append(f"[privacy] {rel}: literal IPv4 address {ip}")
    return errs


def gate_links(files: list[Path]) -> list[str]:
    errs: list[str] = []
    for p in files:
        if p.suffix.lower() not in {".md", ".mdc"}:
            continue
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")
        # Skip fenced code blocks
        stripped = re.sub(r"```.*?```", "", txt, flags=re.S)
        for target in MD_LINK_RE.findall(stripped):
            t = target.strip()
            if t.startswith(("http://", "https://", "mailto:", "conversation://", "customization://", "#")):
                continue
            if t.startswith("file:///"):
                errs.append(f"[links] {rel}: hardcoded machine file:/// URL ({t})")
                continue
            resolved = (p.parent / t).resolve()
            if not resolved.exists():
                errs.append(f"[links] {rel}: broken relative link -> {t}")
        for target in HTML_IMG_SRC_RE.findall(stripped):
            t = target.strip()
            if t.startswith(("http://", "https://", "data:")):
                continue
            if t.startswith("file:///"):
                errs.append(f"[links] {rel}: hardcoded machine file:/// image ({t})")
                continue
            resolved = (p.parent / t).resolve()
            if not resolved.exists():
                errs.append(f"[links] {rel}: broken relative image src -> {t}")
    return errs


def gate_assets() -> list[str]:
    errs: list[str] = []
    banner = ROOT / "assets" / "hero-banner.png"
    if not banner.exists():
        errs.append("[assets] missing assets/hero-banner.png")
    else:
        data = banner.read_bytes()
        if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
            errs.append("[assets] assets/hero-banner.png is not a valid PNG file")
        else:
            width, height = struct.unpack(">II", data[16:24])
            if (width, height) != (1280, 640):
                errs.append(f"[assets] assets/hero-banner.png must be 1280x640, got {width}x{height}")

    brand_mark = ROOT / "assets" / "brand-mark.svg"
    if not brand_mark.exists():
        errs.append("[assets] missing assets/brand-mark.svg")

    arch_img = ROOT / "assets" / "architecture-overview.png"
    if not arch_img.exists():
        errs.append("[assets] missing assets/architecture-overview.png")
    else:
        adata = arch_img.read_bytes()
        if len(adata) < 24 or adata[:8] != b"\x89PNG\r\n\x1a\n":
            errs.append("[assets] assets/architecture-overview.png is not a valid PNG file")

    for doc_pair in [
        (ROOT / "docs" / "SELF_EVOLUTION.md", ROOT / "docs" / "SELF_EVOLUTION.zh-CN.md"),
        (ROOT / "docs" / "PROJECT_LIFECYCLE.md", ROOT / "docs" / "PROJECT_LIFECYCLE.zh-CN.md"),
        (ROOT / "docs" / "index.md", ROOT / "docs" / "zh" / "index.md"),
        (ROOT / "docs" / "guide" / "quickstart.md", ROOT / "docs" / "zh" / "guide" / "quickstart.md"),
        (ROOT / "docs" / "guide" / "multi-track.md", ROOT / "docs" / "zh" / "guide" / "multi-track.md"),
        (ROOT / "docs" / "guide" / "role-mastery.md", ROOT / "docs" / "zh" / "guide" / "role-mastery.md"),
        (ROOT / "docs" / "guide" / "rule-zones.md", ROOT / "docs" / "zh" / "guide" / "rule-zones.md"),
        (ROOT / "docs" / "guide" / "self-evolution.md", ROOT / "docs" / "zh" / "guide" / "self-evolution.md"),
        (ROOT / "docs" / "guide" / "clients.md", ROOT / "docs" / "zh" / "guide" / "clients.md"),
        (ROOT / "docs" / "guide" / "tips.md", ROOT / "docs" / "zh" / "guide" / "tips.md"),
        (ROOT / "docs" / "reference" / "cli.md", ROOT / "docs" / "zh" / "reference" / "cli.md"),
        (ROOT / "docs" / "reference" / "architecture.md", ROOT / "docs" / "zh" / "reference" / "architecture.md"),
        (ROOT / "docs" / "reference" / "testing.md", ROOT / "docs" / "zh" / "reference" / "testing.md"),
    ]:
        for dp in doc_pair:
            if not dp.exists():
                errs.append(f"[assets] missing bilingual doc: {dp.relative_to(ROOT).as_posix()}")
    return errs


def gate_bilingual_parity() -> list[str]:
    errs: list[str] = []
    en_files = sorted(p.relative_to(ROOT / "core" / "en").as_posix() for p in (ROOT / "core" / "en").rglob("*.md"))
    zh_files = sorted(p.relative_to(ROOT / "core" / "zh").as_posix() for p in (ROOT / "core" / "zh").rglob("*.md"))
    if en_files != zh_files:
        only_en = sorted(set(en_files) - set(zh_files))
        only_zh = sorted(set(zh_files) - set(en_files))
        if only_en:
            errs.append(f"[parity] missing in core/zh: {only_en}")
        if only_zh:
            errs.append(f"[parity] missing in core/en: {only_zh}")
    return errs


def gate_budgets() -> list[str]:
    errs: list[str] = []
    budget_targets = [
        ROOT / "adapters" / "antigravity" / "rules" / "AGENTS.md",
        ROOT / "adapters" / "antigravity-zh" / "rules" / "AGENTS.md",
        ROOT / "adapters" / "claude-code" / "CLAUDE.md",
        ROOT / "adapters" / "codex" / "AGENTS.md",
        ROOT / "adapters" / "cursor" / "AGENTS.md",
        ROOT / "adapters" / "gemini-cli" / "GEMINI.md",
        ROOT / "adapters" / "universal" / "AGENTS.md",
    ]
    for p in budget_targets:
        if not p.exists():
            errs.append(f"[budget] missing compiled core doc: {p.relative_to(ROOT).as_posix()}")
            continue
        sz = p.stat().st_size
        if sz >= 12_000:
            errs.append(f"[budget] {p.relative_to(ROOT).as_posix()} is {sz}B (must be < 12000B)")
        raw = p.read_text(encoding="utf-8")
        if p.parent.name == "rules" and raw.startswith("---"):
            errs.append(f"[budget] {p.relative_to(ROOT).as_posix()} must not have YAML frontmatter")
    return errs


def gate_plugin_schema() -> list[str]:
    errs: list[str] = []
    for p in [
        ROOT / "adapters" / "antigravity" / "plugin.json",
        ROOT / "adapters" / "antigravity-zh" / "plugin.json",
    ]:
        if not p.exists():
            errs.append(f"[plugin] missing {p.relative_to(ROOT).as_posix()}")
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        extra = set(data.keys()) - PLUGIN_ALLOWED_KEYS
        if extra:
            errs.append(f"[plugin] {p.relative_to(ROOT).as_posix()} has unsupported top-level keys: {sorted(extra)}")
        for req in ("name", "description"):
            if not data.get(req):
                errs.append(f"[plugin] {p.relative_to(ROOT).as_posix()} missing required key '{req}'")
        logo = data.get("logo")
        if logo:
            lp = p.parent / logo
            if not lp.exists():
                errs.append(f"[plugin] {p.relative_to(ROOT).as_posix()} logo not found: {logo}")
        prompts = data.get("suggestedPrompts", [])
        if len(prompts) > 3:
            errs.append(f"[plugin] {p.relative_to(ROOT).as_posix()} suggestedPrompts > 3")
    return errs


def gate_symbols(files: list[Path]) -> list[str]:
    errs: list[str] = []
    for p in files:
        if p.suffix.lower() not in {".md", ".mdc", ".windsurfrules"}:
            continue
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")
        arr = ARROW_RE.findall(txt)
        if arr:
            errs.append(f"[symbols] {rel}: found {len(arr)} Unicode arrow(s)")
        for gw in BANNED_GEO_WORDS:
            if gw in txt:
                errs.append(f"[symbols] {rel}: found banned wording")
    return errs


def gate_git_author(skip: bool) -> list[str]:
    if skip:
        return []
    errs: list[str] = []
    try:
        name = subprocess.check_output(["git", "-C", str(ROOT), "config", "--local", "user.name"], text=True).strip()
        email = subprocess.check_output(["git", "-C", str(ROOT), "config", "--local", "user.email"], text=True).strip()
    except subprocess.CalledProcessError:
        return ["[author] missing local git user.name/user.email config (set public noreply identity)"]
    if not name or "pc" in name.lower():
        errs.append(f"[author] unsafe local git user.name: {name}")
    if not email.endswith("@users.noreply.github.com"):
        errs.append(f"[author] local git user.email should use GitHub noreply address, got: {email}")
    return errs


def compare_dirs(a: Path, b: Path, rel: str = "") -> list[str]:
    diffs: list[str] = []
    dc = filecmp.dircmp(a, b)
    for name in sorted(dc.left_only):
        diffs.append(f"[drift] missing in generated: {rel}{name}")
    for name in sorted(dc.right_only):
        diffs.append(f"[drift] extra in generated: {rel}{name}")
    for name in sorted(dc.common_files):
        fa, fb = a / name, b / name
        if fa.read_bytes() != fb.read_bytes():
            diffs.append(f"[drift] content mismatch: {rel}{name}")
    for sub in sorted(dc.common_dirs):
        diffs.extend(compare_dirs(a / sub, b / sub, f"{rel}{sub}/"))
    return diffs


def gate_adapter_drift() -> list[str]:
    with tempfile.TemporaryDirectory() as td:
        tmp_out = Path(td) / "adapters"
        build_adapters.build_all(tmp_out, lang="en", include_zh_plugin=True)
        return compare_dirs(ROOT / "adapters", tmp_out)


def gate_scripts_and_conflicts() -> list[str]:
    errs: list[str] = []
    import agentops  # noqa: E402

    if agentops.VERSION != build_adapters.VERSION:
        errs.append(f"[version] mismatch: agentops.VERSION={agentops.VERSION} != build_adapters.VERSION={build_adapters.VERSION}")
    with tempfile.TemporaryDirectory() as td:
        for base in (ROOT / "scripts", ROOT / "adapters"):
            for pyf in sorted(base.rglob("*.py")):
                if "__pycache__" in pyf.parts:
                    continue
                cfile = Path(td) / (str(abs(hash(str(pyf)))) + ".pyc")
                try:
                    py_compile.compile(str(pyf), cfile=str(cfile), doraise=True)
                except py_compile.PyCompileError as exc:
                    errs.append(f"[syntax] {pyf.relative_to(ROOT).as_posix()}: {exc.msg}")
    for lang in ("en", "zh"):
        seen: dict[str, str] = {}
        for mod in sorted((ROOT / "core" / lang / "modules").glob("*.md")):
            txt = mod.read_text(encoding="utf-8")
            m = re.search(r"^name:\s*([^\r\n]+)", txt, re.M)
            if not m:
                errs.append(f"[conflict] core/{lang}/modules/{mod.name}: missing frontmatter name")
                continue
            name = m.group(1).strip()
            if name in seen:
                errs.append(f"[conflict] core/{lang}/modules/{mod.name}: duplicate name '{name}' (already in {seen[name]})")
            seen[name] = mod.name
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AgentOps OS repository.")
    parser.add_argument("--check-adapters", action="store_true", help="Fail if adapters/ differs from fresh compile.")
    parser.add_argument("--skip-git-author", action="store_true", help="Skip local git config check (e.g. in CI).")
    parser.add_argument("--run-tests", action="store_true", help="Also run unittest discovery under tests/ after all gates pass.")
    args = parser.parse_args()

    files = iter_repo_text_files()
    all_errs: list[str] = []
    gates = [
        ("1. Privacy & Zero-Leak", gate_privacy(files)),
        ("2. Relative Links & Imgs", gate_links(files)),
        ("3. Bilingual Parity", gate_bilingual_parity()),
        ("4. Context Budgets", gate_budgets()),
        ("5. Plugin Schema", gate_plugin_schema()),
        ("6. Symbol Hygiene", gate_symbols(files)),
        ("7. Git Author Safety", gate_git_author(args.skip_git_author)),
        ("8. Assets & Docs Pair", gate_assets()),
        ("9. Scripts & Conflicts", gate_scripts_and_conflicts()),
    ]
    if args.check_adapters:
        gates.append(("10. Adapter Drift", gate_adapter_drift()))

    for label, errs in gates:
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"  {label:24s} {status}")
        all_errs.extend(errs)

    if all_errs:
        print("\nErrors:")
        for e in all_errs[:50]:
            print("  -", e)
        if len(all_errs) > 50:
            print(f"  ... and {len(all_errs) - 50} more")
        return 1

    print(f"\nALL GATES PASSED across {len(files)} files.")
    if args.run_tests:
        print("\nRunning unittest suite...")
        rc = subprocess.call([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"])
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
