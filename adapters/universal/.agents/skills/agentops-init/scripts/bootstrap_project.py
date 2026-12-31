#!/usr/bin/env python3
"""Project lifecycle orchestrator for AgentOps OS: init, refactor, spawn, and doctor.

Supports ALL project types (web, mobile, desktop, game, backend, cli) via 3 presets:
  - minimal     : Coordinator + Dev only (scripts, CLI, libraries, solo tools)
  - engineering : Coordinator + Dev + on-demand Debug/Infra/Feature (apps, games, APIs)
  - full-ops    : Full commercial topology (+ Ops/SEO/Dist/Ads/Mail on demand)

Enforces one golden rule across both greenfield and legacy projects:
  Coordinator comes first; every other track conversation is created by Coordinator.

Safety invariant: NEVER calls DeleteConversation. Legacy cleanup uses reversible
archiving only (UpdateConversation annotations.archived = true).

Pure Python 3 standard library; works both inside the cloned repo and bundled
standalone inside skills/agentops-init/scripts/.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"

UNIQUE_ROLES = {"coordinator", "dev", "debug", "ops", "seo", "dist", "ads", "mail", "infra"}
PINNED_ROLES = {"coordinator", "dev"}
ARCHIVE_ACTIONS = {"ARCHIVE_DUPLICATE", "ARCHIVE_UNMATCHED", "ARCHIVE"}

PRESET_ROLES = {
    "minimal": {"coordinator", "dev"},
    "engineering": {"coordinator", "dev", "debug", "infra", "feature"},
    "full-ops": {"coordinator", "dev", "debug", "ops", "seo", "dist", "ads", "mail", "infra", "feature"},
}

APP_TYPE_CHECKLIST = {
    "web": (
        "Responsive 2560/1440/768/375px, light/dark themes, CLS <= 0.01, zero Console/CSP errors",
        "桌面 2560/1440、平板 768、手机 375px 浅暗双主题、零抖动（CLS <= 0.01）、零控制台报错",
    ),
    "mobile": (
        "iOS/Android safe areas & notches, cold-start/offline states, >=16px inputs, real-device smoke",
        "iOS/Android 安全区与刘海适配、冷启动/断网弱网态、真机手势与输入防缩放",
    ),
    "desktop": (
        "Window resize & HiDPI scaling, OS permissions, tray/shortcut behavior, clean installer upgrade",
        "窗口缩放与 HiDPI、系统权限弹窗、托盘与快捷键、安装包覆盖升级不丢配置",
    ),
    "game": (
        "Stable frame pacing, save-game backward compatibility, aspect-ratio safe zones, input/audio sanity",
        "帧率稳定性、存档向后兼容、不同分辨率安全区、手柄/键鼠输入与音频回归",
    ),
    "backend": (
        "Bounded timeouts, migrations expand-first, -race/unit tests, zero-downtime swap, client fan-out checklist",
        "有界超时、增量先扩列 DDL、单测与并发竞争检测、零停机切流、消费端契约扇出清单",
    ),
    "cli": (
        "Deterministic exit codes, --help/--dry-run safety, cross-OS paths, SemVer compatibility",
        "确定性退出码、--help 与 --dry-run 干跑保护、跨平台路径兼容、SemVer 契约不破坏",
    ),
}

ROLES: dict[str, dict] = {
    "coordinator": {
        "zh_tag": "【总控】",
        "zh_title": "【总控】全局调度与复审",
        "zh_duty": "统筹排期、唯一建线权、工单编号、高风险方案终审与看板维护",
        "zh_scope": "可读写 .local/control-tower.md 与 .local/bus/；唯一允许创建其他分线的角色",
        "zh_redline": "不绕过开发线直接修改主仓业务代码或部署生产；不凭口头摘要盲签放行",
        "zh_kpi": "跨线零撞车、高风险变更 100% 经过双盲互审、未闭环工单实时清零",
        "en_tag": "[Coordinator]",
        "en_title": "[Coordinator] Global Scheduling & Review",
        "en_duty": "Scheduling, sole track-creation authority, ticket IDs, final reviews, and control tower",
        "en_scope": "Manage .local/control-tower.md and .local/bus/; sole creator of new tracks",
        "en_redline": "Never bypass Dev to edit app code or deploy; never approve without checking evidence",
        "en_kpi": "Zero track collisions, 100% dual review on risky changes, live-accurate ledger",
        "model": "pro",
        "pinned": True,
        "keywords": ["总控", "调度", "复审", "coordinator", "control tower", "scheduler", "orchestrat", "architect", "review lead"],
    },
    "dev": {
        "zh_tag": "【开发】",
        "zh_title": "【开发】写代码与上线",
        "zh_duty": "主仓库唯一写权与发版权，负责评审、编码、自测、构建与零停机上线",
        "zh_scope": "仅本线可直接修改主仓源码、执行测试与部署脚本、输出三态交付回执",
        "zh_redline": "不跳过 git fetch 与现况核查；不强推覆盖他人提交；无授权不触碰付费生产操作；不擅自另开分线",
        "zh_kpi": "零回归上线、零停机发布、全部交付带验证证据与工单回执",
        "en_tag": "[Dev]",
        "en_title": "[Dev] Code & Releases",
        "en_duty": "Sole write owner for main repo and releases; coding, tests, zero-downtime swaps",
        "en_scope": "Edit main repo source, run tests/builds/deploy scripts, emit 3-state delivery receipts",
        "en_redline": "Never skip git fetch or live-code audit; never force-push; no unapproved paid calls or spawning tracks",
        "en_kpi": "Zero-regression releases, zero-downtime swaps, evidence-backed return receipts",
        "model": "pro",
        "pinned": True,
        "keywords": [
            "开发", "布署", "部署", "写代码", "上线", "代码", "重构", "后端", "前端", "脚本", "客户端", "游戏",
            "dev", "code", "release", "build", "backend", "frontend", "refactor", "implement", "deploy",
        ],
    },
    "debug": {
        "zh_tag": "【排障】",
        "zh_title": "【排障】线上查错与工单",
        "zh_duty": "纯只读排查生产日志、报错根因、用户工单与异常请求，产出证据链修复单",
        "zh_scope": "只读查询源码、日志、监控与只读诊断命令",
        "zh_redline": "严禁改业务源码、写生产库、停启服务或对外发信",
        "zh_kpi": "根因一次定位、零二次猜测、每单输出可复现修复建议与复核结果",
        "en_tag": "[Debug]",
        "en_title": "[Debug] Live Triage & Incidents",
        "en_duty": "Read-only inspection of logs, errors, tickets, and root-cause evidence chains",
        "en_scope": "Read-only source, log, monitoring, and diagnostic checks",
        "en_redline": "Never edit source, write prod DBs, restart services, or send external messages",
        "en_kpi": "Verified first-pass root causes and actionable handoff tickets",
        "model": "pro",
        "pinned": False,
        "keywords": ["排障", "排查", "查错", "工单", "报错", "失败", "故障", "bug", "debug", "incident", "triage", "outage", "error", "log"],
    },
    "ops": {
        "zh_tag": "【运营】",
        "zh_title": "【运营】公告·客服与社群",
        "zh_duty": "用户公告、FAQ、社群答疑、新手激活与留存漏斗运营",
        "zh_scope": "在获批范围维护产品文案、双语公告、知识库与社群策略",
        "zh_redline": "严禁改源码/部署；严禁硬编码易漂移价格或泄露内部成本/渠道信息；群发须先获批",
        "zh_kpi": "重要更新 100% 同步公告、常见问题自助解决率提升、用户反馈及时闭环",
        "en_tag": "[Ops]",
        "en_title": "[Ops] Releases, Support & Community",
        "en_duty": "User announcements, FAQs, support triage, onboarding, and community care",
        "en_scope": "Approved admin notices, knowledge base copy, and community drafts",
        "en_redline": "Never edit code/deploy; never hardcode drifting prices or leak internal details; confirm bulk sends",
        "en_kpi": "Timely release notices, clearer docs/FAQs, closed-loop user feedback",
        "model": "flash",
        "pinned": False,
        "keywords": ["运营", "公告", "客服", "社群", "faq", "support", "community", "announcement", "onboarding", "ops"],
    },
    "seo": {
        "zh_tag": "【搜索】",
        "zh_title": "【搜索】SEO·站长与GEO",
        "zh_duty": "索引健康、爬虫监控、技术 SEO、结构化数据、长青内容母稿与 AI 引用优化",
        "zh_scope": "站长数据只读核查、内容草稿、元数据与结构化建议",
        "zh_redline": "严禁跨站同质搬运；严禁绕过草稿审批直接公开发布；严禁给 Sitemap/PR 加 UTM",
        "zh_kpi": "核心落地页收录健康、自然搜索与 AI 引用稳步增长",
        "en_tag": "[SEO]",
        "en_title": "[SEO] Search, Webmaster & GEO",
        "en_duty": "Index health, crawl budgets, technical SEO, evergreen drafts, and AI citation audits",
        "en_scope": "Webmaster reads, structured-data audits, and draft proposals",
        "en_redline": "No duplicate spam; never publish drafts without approval; keep Sitemaps/PRs UTM-free",
        "en_kpi": "Healthy indexing and compounding organic/AI citations",
        "model": "flash",
        "pinned": False,
        "keywords": ["搜索", "seo", "geo", "站长", "收录", "索引", "文章", "博客", "公众号", "官网", "search console", "sitemap", "blog", "content"],
    },
    "dist": {
        "zh_tag": "【渠道】",
        "zh_title": "【渠道】目录·开源与外链",
        "zh_duty": "第三方目录收录、开源生态集成 PR、外部平台认领与转化复盘",
        "zh_scope": "目录台账核查、集成方案拟稿、合规 PR 准备与 D+7/D+14 复盘",
        "zh_redline": "严禁把提交数量当结项；严禁刷假评或违背平台反垃圾规则；外发前先审稿",
        "zh_kpi": "有效高权收录与真实导流注册/留存转化",
        "en_tag": "[Dist]",
        "en_title": "[Dist] Directories, OSS & Distribution",
        "en_duty": "Directories, OSS ecosystem PRs, listing claims, and D+7/D+14 funnel reviews",
        "en_scope": "Directory audits, integration drafts, and compliant PR preparation",
        "en_redline": "Never count submission volume as done; no fake reviews or spam; review before external posts",
        "en_kpi": "Verified high-intent listings and measurable referral conversion",
        "model": "flash",
        "pinned": False,
        "keywords": ["渠道", "目录", "投稿", "开源", "外链", "directory", "distribution", "outreach", "listing", "launch", "pr", "awesome"],
    },
    "ads": {
        "zh_tag": "【广告】",
        "zh_title": "【广告】投放与归因复盘",
        "zh_duty": "付费广告账户分析、搜索词清洗、政策审校与每日止损复盘",
        "zh_scope": "只读诊断广告数据与获批范围内的素材/否定词调整方案",
        "zh_redline": "严禁未授权新增日预算或乱动稳定学习期系列；多日计划必查每日数据止损",
        "zh_kpi": "CPA 受控、零政策拒审风险、真实付费转化正 ROI",
        "en_tag": "[Ads]",
        "en_title": "[Ads] Paid Acquisition & ROI",
        "en_duty": "Ad diagnostics, search-term hygiene, policy checks, and daily stop-loss pacing",
        "en_scope": "Read-only campaign analysis and approved copy/negative-keyword plans",
        "en_redline": "No unapproved budget hikes or disturbing stable learning phases",
        "en_kpi": "Controlled CPA, zero policy suspensions, positive ROAS",
        "model": "flash",
        "pinned": False,
        "keywords": ["广告", "投放", "ads", "google ads", "bing ads", "sem", "ppc", "campaign", "roas", "cpc"],
    },
    "mail": {
        "zh_tag": "【邮箱】",
        "zh_title": "【邮箱】收信·告警与商务",
        "zh_duty": "收件箱/未读标签/垃圾箱三处巡检、精确标已读、分类初筛与回复拟稿",
        "zh_scope": "只读查信、按规则标已读、输出告警首报与待审回信草稿",
        "zh_redline": "未经用户确认严禁发信、转发、删除或退订；垃圾邮件严禁移回收件箱",
        "zh_kpi": "关键告警与商务线索零漏看、退信风险早预警",
        "en_tag": "[Mail]",
        "en_title": "[Mail] Inbox, Alerts & Partnerships",
        "en_duty": "Inbox/unread/spam patrol, exact mark-read, alert triage, and reply drafting",
        "en_scope": "Read-only triage, exact read-state hygiene, and reply drafts",
        "en_redline": "Never send, forward, delete, or unsubscribe without approval",
        "en_kpi": "Zero missed critical alerts or partner threads",
        "model": "flash",
        "pinned": False,
        "keywords": ["邮箱", "邮件", "收信", "商务", "mail", "gmail", "email", "inbox", "newsletter", "reply"],
    },
    "infra": {
        "zh_tag": "【基建】",
        "zh_title": "【基建】云资源与上游通道",
        "zh_duty": "云账单/配额/DNS/对象存储只读体检、上游通道比价与成本核算",
        "zh_scope": "只读诊断云资源配置、准备工单与成本核算报告",
        "zh_redline": "涉及删资源、新计费、放宽权限或防火墙变更必须先获批准",
        "zh_kpi": "成本可控、通道冗余可靠、零权限误放宽",
        "en_tag": "[Infra]",
        "en_title": "[Infra] Cloud & Upstream Vendors",
        "en_duty": "Cloud billing/quotas/DNS/storage audits and upstream vendor benchmarking",
        "en_scope": "Read-only infra checks, quota drafts, and cost analysis",
        "en_redline": "Confirm before destructive ops, new charges, or widening access",
        "en_kpi": "Predictable cost, resilient routing, least-privilege posture",
        "model": "flash",
        "pinned": False,
        "keywords": ["基建", "云", "服务器", "上游", "域名", "infra", "cloud", "aws", "gcp", "cloudflare", "dns", "docker", "k8s", "server"],
    },
    "feature": {
        "zh_tag": "【特性·",
        "zh_title": "【特性·{slug}】独立分支开发",
        "zh_duty": "在独立 git worktree 与特性分支推进多期重点功能，不阻塞主线修复",
        "zh_scope": "仅写指定特性 worktree 与分支；每期完成后提交总控复审",
        "zh_redline": "严禁私自合并主分支或部署生产；严禁擅自改动共享主工作区",
        "zh_kpi": "独立分支高质迭代、合入前零共享组件回归",
        "en_tag": "[Feature-",
        "en_title": "[Feature-{slug}] Isolated Branch Dev",
        "en_duty": "Multi-phase flagship feature in an isolated git worktree without blocking main",
        "en_scope": "Edit only the assigned feature worktree and branch; submit each phase for review",
        "en_redline": "Never merge to main or deploy unilaterally; never mutate the primary workspace",
        "en_kpi": "Clean isolated delivery with zero regressions on merge",
        "model": "pro",
        "pinned": False,
        "keywords": ["特性", "分支", "worktree", "feature branch", "experiment"],
    },
}


def run_git(project_dir: Path, args: list[str]) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(project_dir), *args],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        )
        return out.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


SKIP_SCAN_DIRS = {
    ".git",
    ".local",
    ".pytest_cache",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".venv",
    "venv",
    "target",
    ".next",
    "out",
    "output",
}


def iter_child_dirs(project_dir: Path) -> list[Path]:
    children: list[Path] = []
    try:
        for entry in sorted(project_dir.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_dir() and entry.name not in SKIP_SCAN_DIRS and not entry.name.startswith("."):
                children.append(entry)
    except OSError:
        return []
    return children


def _detect_single_dir_type(target_dir: Path) -> tuple[str, bool]:
    """Return (app_type, matched_strong_marker)."""
    # Game engines first
    if (target_dir / "ProjectSettings" / "ProjectVersion.txt").exists() or (target_dir / "project.godot").exists():
        return "game", True
    if list(target_dir.glob("*.uproject")):
        return "game", True
    # Mobile apps
    if (target_dir / "pubspec.yaml").exists():
        return "mobile", True
    if (target_dir / "ios").is_dir() and (target_dir / "android").is_dir():
        return "mobile", True
    pkg_json = target_dir / "package.json"
    pkg_text = pkg_json.read_text(encoding="utf-8", errors="ignore").lower() if pkg_json.exists() else ""
    if '"react-native"' in pkg_text or '"expo"' in pkg_text:
        return "mobile", True
    # Desktop apps
    if (target_dir / "src-tauri").is_dir() or '"electron"' in pkg_text or '"@tauri-apps/' in pkg_text:
        return "desktop", True
    # Web apps
    web_markers = ["next.config.js", "next.config.mjs", "next.config.ts", "vite.config.ts", "vite.config.js", "rsbuild.config.ts", "nuxt.config.ts", "index.html"]
    if any((target_dir / m).exists() for m in web_markers):
        return "web", True
    if any(k in pkg_text for k in ('"next"', '"react"', '"vue"', '"svelte"', '"astro"')):
        return "web", True
    # Backend services
    if any((target_dir / m).exists() for m in ["go.mod", "pom.xml", "build.gradle", "Dockerfile", "compose.yaml", "docker-compose.yml"]):
        return "backend", True
    if (target_dir / "Cargo.toml").exists() or (target_dir / "pyproject.toml").exists():
        return "cli", True
    return "cli", False


def detect_app_type(project_dir: Path) -> str:
    app_type, matched = _detect_single_dir_type(project_dir)
    if matched:
        return app_type
    # Monorepo / multi-repo workspace fallback: scan 1 level down
    priority = {"game": 5, "mobile": 4, "desktop": 3, "web": 2, "backend": 2, "cli": 1}
    best_type = "cli"
    best_score = 0
    for child in iter_child_dirs(project_dir):
        ctype, cmatched = _detect_single_dir_type(child)
        if cmatched and priority[ctype] > best_score:
            best_type = ctype
            best_score = priority[ctype]
        elif not cmatched:
            for subname in ("web", "frontend", "app"):
                sub = child / subname
                if sub.is_dir():
                    stype, smatched = _detect_single_dir_type(sub)
                    if smatched and priority[stype] > best_score:
                        best_type = stype
                        best_score = priority[stype]
    return best_type


def default_preset_for_type(app_type: str) -> str:
    if app_type == "cli":
        return "minimal"
    return "engineering"


def inspect_workspace(project_dir: Path, app_type_override: str = "auto") -> dict:
    stack: list[str] = []
    markers = [
        ("package.json", "Node.js / JS / TS"),
        ("tsconfig.json", "TypeScript"),
        ("go.mod", "Go"),
        ("pyproject.toml", "Python"),
        ("requirements.txt", "Python"),
        ("Cargo.toml", "Rust"),
        ("pom.xml", "Java / Maven"),
        ("pubspec.yaml", "Flutter / Dart"),
        ("project.godot", "Godot"),
        ("ProjectSettings/ProjectVersion.txt", "Unity"),
        ("src-tauri/tauri.conf.json", "Tauri"),
        ("Dockerfile", "Docker"),
        ("compose.yaml", "Docker Compose"),
        ("docker-compose.yml", "Docker Compose"),
    ]

    def collect_markers(base: Path) -> None:
        for fname, label in markers:
            if (base / fname).exists() and label not in stack:
                stack.append(label)

    collect_markers(project_dir)
    nested_git_repos: list[dict[str, str]] = []
    subprojects: list[str] = []
    is_root_git = (project_dir / ".git").exists() or bool(run_git(project_dir, ["rev-parse", "--is-inside-work-tree"]))

    for child in iter_child_dirs(project_dir):
        c_type, c_matched = _detect_single_dir_type(child)
        c_git = (child / ".git").exists()
        if c_matched or c_git:
            subprojects.append(child.name)
            if not stack or len(stack) < 2 or not is_root_git:
                collect_markers(child)
                for subname in ("web", "frontend", "app"):
                    sub = child / subname
                    if sub.is_dir():
                        collect_markers(sub)
        if c_git:
            nested_git_repos.append(
                {
                    "name": child.name,
                    "branch": run_git(child, ["rev-parse", "--abbrev-ref", "HEAD"]) or "(none)",
                    "sha": run_git(child, ["rev-parse", "--short", "HEAD"]) or "(no commit)",
                }
            )

    doc_files = [
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        "DESIGN.md",
        ".cursor/rules",
        ".clinerules",
        ".local/control-tower.md",
        ".local/evolution-local.md",
        ".gitignore",
    ]
    existing_docs = [d for d in doc_files if (project_dir / d).exists()]
    is_git = is_root_git
    branch = run_git(project_dir, ["rev-parse", "--abbrev-ref", "HEAD"]) if is_git else ""
    head_sha = run_git(project_dir, ["rev-parse", "--short", "HEAD"]) if is_git else ""
    worktrees = run_git(project_dir, ["worktree", "list", "--porcelain"]) if is_git else ""
    wt_count = len([ln for ln in worktrees.splitlines() if ln.startswith("worktree ")]) if worktrees else 0
    if not is_git and nested_git_repos:
        primary = nested_git_repos[0]
        branch = f"{primary['name']}:{primary['branch']}"
        head_sha = primary["sha"]
    detected = detect_app_type(project_dir) if app_type_override == "auto" else app_type_override

    return {
        "name": project_dir.name or "project",
        "path": str(project_dir),
        "app_type": detected,
        "is_git": is_git,
        "nested_git_repos": nested_git_repos,
        "subprojects": subprojects,
        "branch": branch or "(none)",
        "head_sha": head_sha or "(no commit)",
        "worktree_count": wt_count,
        "stack": stack or ["(undetected)"],
        "existing_docs": existing_docs,
    }


def role_title(role: str, lang: str, slug: str = "") -> str:
    spec = ROLES[role]
    tpl = spec["zh_title"] if lang == "zh" else spec["en_title"]
    clean_slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", slug).strip("-") or "topic"
    return tpl.format(slug=clean_slug)


def build_starter_prompt(role: str, lang: str, info: dict, preset: str, slug: str = "") -> str:
    spec = ROLES[role]
    title = role_title(role, lang, slug)
    stack_str = ", ".join(info["stack"])
    check_en, check_zh = APP_TYPE_CHECKLIST[info["app_type"]]
    if lang == "zh":
        return "\n".join(
            [
                f"1. 规范角色名与核心 KPI：{title}；终局目标：{spec['zh_kpi']}。",
                f"2. 权限与禁碰红线：{spec['zh_scope']}；严禁：{spec['zh_redline']}。",
                f"3. 必读事实源：先读取项目 `{info['name']}`（类型：`{info['app_type']}`，预设：`{preset}`）根目录 `AGENTS.md`（如有 `DESIGN.md` 一并读取）与 `.local/control-tower.md`。",
                f"4. 首期基线与验收重点：分支 `{info['branch']}` @ `{info['head_sha']}`，技术栈：{stack_str}；本类型必查：{check_zh}。",
                "5. 工单闭环规范：优先用 `ticket_bus.py` 走 `.local/bus/REQ-XX.json`（Antigravity 下自动直推，无需手动长粘贴）；接单必先独立审核；办完或遇阻必发回执。",
                "6. 开场动作：先读取上述文件核查真态，用三段简明汇报（做了什么 / 接下来该做什么 / 需要你配合做什么）确认接管范围；本轮不擅自改代码或外发。",
            ]
        )
    return "\n".join(
        [
            f"1. Role & KPI: {title}; north-star outcome: {spec['en_kpi']}.",
            f"2. Scope & red lines: {spec['en_scope']}; never: {spec['en_redline']}.",
            f"3. Source of truth: Read `AGENTS.md` (plus `DESIGN.md` if present) and `.local/control-tower.md` in `{info['name']}` (type: `{info['app_type']}`, preset: `{preset}`).",
            f"4. Baseline & quality bar: branch `{info['branch']}` @ `{info['head_sha']}`, stack: {stack_str}; focus: {check_en}.",
            "5. Ticket & receipt loop: Prefer `ticket_bus.py` (`.local/bus/REQ-XX.json` with auto-push when `agentapi` is available); audit live code before editing; emit return receipt on completion or blocker.",
            "6. Opening step: Read the files above, verify live state, and reply with a 3-part summary (What was done / What comes next / What needs your input) confirming scope; do not edit code or send external actions yet.",
        ]
    )


def build_calibration_prompt(role: str, conv_title: str, lang: str, info: dict, preset: str) -> str:
    spec = ROLES[role]
    target_title = role_title(role, lang)
    if lang == "zh":
        return "\n".join(
            [
                f"【角色校准｜重构接管】请将本对话（原名：{conv_title}）正式切换为 `{target_title}`（项目类型：`{info['app_type']}`，预设：`{preset}`）。",
                f"1. 新职责与终局 KPI：{spec['zh_duty']}；目标：{spec['zh_kpi']}。",
                f"2. 权限与禁碰红线：{spec['zh_scope']}；严禁：{spec['zh_redline']}。",
                f"3. 立即核实真态：重读项目 `{info['name']}` 下的 `AGENTS.md` 与 `.local/control-tower.md`（当前基线 `{info['branch']}` @ `{info['head_sha']}`）。",
                "4. 历史衔接：保留本对话既有上下文，但仅在以上新边界内继续工作；如有未结事项，先查最新代码/看板/.local/bus/ 确认是否已由其他分线落地。",
                "5. 回复要求：用三段简明汇报确认新角色接管、列出仍待办的真实事项，以及是否需要交接回执。",
            ]
        )
    return "\n".join(
        [
            f"[Role Calibration | Legacy Refactor] Transition this conversation (previously: {conv_title}) into `{target_title}` (type: `{info['app_type']}`, preset: `{preset}`).",
            f"1. New duty & KPI: {spec['en_duty']}; target: {spec['en_kpi']}.",
            f"2. Scope & red lines: {spec['en_scope']}; never: {spec['en_redline']}.",
            f"3. Re-verify live truth: Re-read `AGENTS.md` and `.local/control-tower.md` in `{info['name']}` (baseline `{info['branch']}` @ `{info['head_sha']}`).",
            "4. Continuity: Preserve prior context but stay strictly inside your new scope; check git and `.local/bus/` for already-completed items.",
            "5. Reply: Respond with a 3-part summary confirming takeover, listing verified open items, and noting any required return receipts.",
        ]
    )


def _is_under_temp_dir(path: Path) -> bool:
    try:
        target = os.path.normcase(str(path.resolve()))
        tmp_root = os.path.normcase(str(Path(tempfile.gettempdir()).resolve()))
        return os.path.commonpath([target, tmp_root]) == tmp_root
    except (OSError, ValueError):
        return False


def _uri_to_local_path(uri: str) -> Path | None:
    if not uri or not uri.startswith("file://"):
        return None
    parsed = urllib.parse.urlparse(uri)
    raw_path = urllib.parse.unquote(parsed.path or "")
    if os.name == "nt" and re.match(r"^/[A-Za-z]:", raw_path):
        raw_path = raw_path[1:]
    try:
        return Path(raw_path).resolve()
    except OSError:
        return None


def _paths_overlap(a: Path, b: Path) -> bool:
    try:
        na = os.path.normcase(str(a.resolve()))
        nb = os.path.normcase(str(b.resolve()))
        common = os.path.commonpath([na, nb])
        return common == na or common == nb
    except (OSError, ValueError):
        return False


class ConversationClient:
    """Minimal client for Antigravity ConversationService (never calls DeleteConversation)."""

    def __init__(self, project_dir: Path | None = None, offline: bool = False, force_live: bool = False) -> None:
        self.address = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
        self.csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
        self.current_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
        self.project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.guard_reason = ""
        self._enabled = False

        if offline:
            self.guard_reason = "offline mode (--offline)"
            return
        if not (self.address and self.csrf):
            self.guard_reason = "cross-IDE prompt-card mode"
            return
        if not force_live and project_dir is not None:
            if _is_under_temp_dir(project_dir):
                self.guard_reason = "temp directory guard (pass --force-live to override)"
                return
            if self.current_conv_id:
                try:
                    meta_resp = self._call("GetConversation", {"conversationId": self.current_conv_id})
                    conv = meta_resp.get("conversation", meta_resp)
                    meta = conv.get("metadata") or {}
                    ws_uris = list(meta.get("workspaceUris") or [])
                    for ws in meta.get("workspaces") or []:
                        if isinstance(ws, dict) and ws.get("workspaceFolderAbsoluteUri"):
                            ws_uris.append(ws["workspaceFolderAbsoluteUri"])
                    ws_paths = [p for u in ws_uris if (p := _uri_to_local_path(str(u))) is not None]
                    if ws_paths and not any(_paths_overlap(wp, project_dir) for wp in ws_paths):
                        self.guard_reason = f"workspace mismatch guard (target={project_dir.name}, pass --force-live to override)"
                        return
                except (urllib.error.URLError, json.JSONDecodeError, TimeoutError, OSError):
                    pass
        self._enabled = True

    @property
    def available(self) -> bool:
        return self._enabled

    def _call(self, method: str, payload: dict) -> dict:
        if method == "DeleteConversation":
            raise RuntimeError("Safety invariant violated: DeleteConversation is strictly forbidden.")
        url = f"http://{self.address}/product.v1.ConversationService/{method}"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Connect-Protocol-Version": "1",
                "x-antigravity-csrf-token": self.csrf,
            },
            method="POST",
        )
        with self.opener.open(req, timeout=8) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}

    def list_conversations(self) -> list[dict]:
        all_items: list[dict] = []
        token = ""
        for _ in range(20):
            req_body: dict = {"pageSize": 100, "includeArchived": False}
            if self.project_id:
                req_body["projectId"] = self.project_id
            if token:
                req_body["pageToken"] = token
            resp = self._call("ListConversations", req_body)
            all_items.extend(resp.get("conversations", []) or [])
            token = str(resp.get("nextPageToken", "") or "")
            if not token:
                break
        return all_items

    def create_conversation(self, title: str, model: str, tags: list[str], prompt: str) -> dict:
        body: dict = {"title": title, "model": model, "tags": tags, "prompt": [{"text": prompt}]}
        if self.project_id:
            body["projectId"] = self.project_id
        resp = self._call("CreateConversation", body)
        return resp.get("conversation", resp)

    def update_conversation(self, conv_id: str, annotations: dict) -> dict:
        resp = self._call("UpdateConversation", {"conversationId": conv_id, "annotations": annotations})
        return resp.get("conversation", resp)


def conv_display_title(conv: dict) -> str:
    ann = conv.get("annotations") or {}
    state = conv.get("state") or {}
    return str(ann.get("title") or state.get("summary") or conv.get("id", "")[:8])


def conv_update_time(conv: dict) -> str:
    state = conv.get("state") or {}
    meta = conv.get("metadata") or {}
    return str(state.get("updateTime") or meta.get("createTime") or "")


def classify_conversation(conv: dict) -> str | None:
    text = f"{conv_display_title(conv)} {(conv.get('state') or {}).get('summary', '')}".lower()
    for r, spec in ROLES.items():
        if r == "feature":
            if "【特性·" in text or "[feature-" in text:
                return "feature"
            continue
        if spec["zh_tag"].lower() in text or spec["en_tag"].lower() in text:
            return r
    for r in ["coordinator", "debug", "ads", "seo", "mail", "dist", "infra", "ops", "dev", "feature"]:
        for kw in ROLES[r]["keywords"]:
            if kw.lower() in text:
                return r
    return None


def ensure_gitignore_local(project_dir: Path, dry_run: bool) -> str:
    gi = project_dir / ".gitignore"
    if gi.exists():
        raw = gi.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"(^|\n)/?\.local/?(\r?\n|$)", raw):
            return "kept (.local/ already ignored)"
        if not dry_run:
            sep = "" if (not raw or raw.endswith("\n")) else "\n"
            gi.write_text(f"{raw}{sep}.local/\n", encoding="utf-8", newline="\n")
        return "updated (appended .local/)"
    if not dry_run:
        gi.write_text(".local/\n", encoding="utf-8", newline="\n")
    return "created (.local/)"


def ensure_agents_md(project_dir: Path, info: dict, lang: str, preset: str, dry_run: bool) -> str:
    target = project_dir / "AGENTS.md"
    marker = "AgentOps OS"
    check_en, check_zh = APP_TYPE_CHECKLIST[info["app_type"]]
    snippet_zh = (
        f"\n\n## AgentOps OS 多线协作治理（type={info['app_type']}, preset={preset}）\n\n"
        "- **四区目录防打架（优先顺序）**：`Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (Global OS)`；安全底线在任何分区均不可降级。\n"
        "- **本项目自定义规范**：统一写进 `.agentops/rules/project-rules.md`（入 Git 团队共享）；本文件仅作薄索引，**严禁整段粘贴全局总纲正文**。\n"
        "- **总控唯一建线**：仅 `【总控】` 负责调度、终审、建册与增开新分线；`【开发】` 独占主仓写权与发版权。\n"
        "- 共享看板见 `.local/control-tower.md`，跨线工单状态机见 `.local/bus/REQ-XX.json`（均已加入 `.gitignore`）。\n"
        f"- 接单必先 `git fetch` 并查实时源码/配置；验收重点：{check_zh}。\n"
        "- 代码确认推翻重来时彻底删除旧死码（Git 留史）；对话与生产数据一律可逆归档/备份，严禁静默硬删。\n"
    )
    snippet_en = (
        f"\n\n## AgentOps OS Multi-Track Governance (type={info['app_type']}, preset={preset})\n\n"
        "- **4-zone isolation (precedence)**: `Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (Global OS)`; safety floors cannot be weakened.\n"
        "- **Project custom rules**: Put team-shared rules inside `.agentops/rules/project-rules.md` (committed to Git). Keep this file as a thin index — **never paste the full global OS here**.\n"
        "- **Coordinator creates all tracks**: Only `[Coordinator]` schedules, reviews, maintains the ledger, and spawns new tracks; `[Dev]` holds sole write ownership over the main repo and releases.\n"
        "- Shared roster lives in `.local/control-tower.md`; ticket state machine lives in `.local/bus/REQ-XX.json` (gitignored).\n"
        f"- Always `git fetch` and audit live code first; quality bar: {check_en}.\n"
        "- Delete dead code cleanly once a rewrite is approved (Git keeps history); archive chats and back up data reversibly.\n"
    )
    if target.exists():
        raw = target.read_text(encoding="utf-8", errors="ignore")
        if marker in raw:
            return "kept (already references AgentOps OS)"
        if not dry_run:
            target.write_text(raw.rstrip() + (snippet_zh if lang == "zh" else snippet_en), encoding="utf-8", newline="\n")
        return "appended (non-destructive governance section)"
    tpl = TEMPLATES_DIR / "project-AGENTS.md"
    if tpl.exists():
        content = tpl.read_text(encoding="utf-8").replace("<project-name>", info["name"])
    else:
        content = f"# {info['name']} Project Rules\n"
    if marker not in content or ".agentops/rules/project-rules.md" not in content:
        content = content.rstrip() + (snippet_zh if lang == "zh" else snippet_en)
    if not dry_run:
        target.write_text(content, encoding="utf-8", newline="\n")
    return "created"


def ensure_project_rules(project_dir: Path, info: dict, dry_run: bool) -> str:
    target = project_dir / ".agentops" / "rules" / "project-rules.md"
    if target.exists():
        return "kept"
    tpl = TEMPLATES_DIR / "project-rules.template.md"
    if tpl.exists():
        content = tpl.read_text(encoding="utf-8").replace("<stack>", ", ".join(info["stack"]))
    else:
        content = (
            "# Project Custom Rules (`.agentops/rules/project-rules.md`)\n\n"
            "> Zone 3 (team-shared, committed to Git). Precedence: Zone 4 (.local/) > Zone 3 > Zone 2 > Zone 1.\n"
            "> Do not paste the global AgentOps OS core rules here.\n"
        )
    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    return "created"


def ensure_design_md(project_dir: Path, info: dict, with_design: bool, dry_run: bool) -> str:
    if not with_design:
        return "skipped"
    target = project_dir / "DESIGN.md"
    if target.exists():
        return "kept"
    tpl = TEMPLATES_DIR / "project-DESIGN.md"
    content = tpl.read_text(encoding="utf-8").replace("<project-name>", info["name"]) if tpl.exists() else f"# {info['name']} Design System\n\nDefine brand tokens, typography, themes, and responsive layout invariants here.\n"
    if not dry_run:
        target.write_text(content, encoding="utf-8", newline="\n")
    return "created"


def ensure_evolution_local(project_dir: Path, dry_run: bool) -> str:
    target = project_dir / ".local" / "evolution-local.md"
    if target.exists():
        return "kept"
    tpl = TEMPLATES_DIR / "evolution-local.template.md"
    content = tpl.read_text(encoding="utf-8") if tpl.exists() else "# Local Private Evolution Log\n\n| ID | Date | Source | Lesson | Action | Status |\n| --- | --- | --- | --- | --- | --- |\n"
    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    return "created"


def render_control_tower(info: dict, roster: list[dict], lang: str, preset: str) -> str:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    check_en, check_zh = APP_TYPE_CHECKLIST[info["app_type"]]
    if lang == "zh":
        lines = [
            f"# {info['name']} 总控看板（`.local/control-tower.md`）",
            "",
            f"> 最后同步：{now} ｜ 类型：`{info['app_type']}` ｜ 预设：`{preset}`（仅本地留存，不入 Git）",
            "",
            "## 1. 分线花名册（总控唯一建线）",
            "",
            "| 角色规范名 | 会话直达 | 写权限边界 | 置顶 | 状态 |",
            "| --- | --- | --- | --- | --- |",
        ]
        for row in roster:
            cid = row.get("id", "")
            link = f"[点击直达](conversation://{cid})" if cid else "(待创建 / 跨端会话)"
            pin = "置顶" if row.get("pinned") else "常规"
            spec = ROLES[row["role"]]
            lines.append(f"| {row['title']} | {link} | {spec['zh_scope']} | {pin} | {row.get('status', 'active')} |")
        lines.extend(
            [
                "",
                "## 2. 实时工程基线",
                "",
                f"- 分支：`{info['branch']}` @ `{info['head_sha']}`",
                f"- 识别技术栈：{', '.join(info['stack'])}",
                f"- Worktree 数量：`{info['worktree_count']}`",
                f"- 类型验收重点：{check_zh}",
                "",
                "## 3. 全局共守红线",
                "",
                "- 唯一写入权：仅 `【开发】` 修改主仓与发版；仅 `【总控】` 增开新分线。",
                "- 工单总线：优先通过 `ticket_bus.py` 走 `.local/bus/REQ-XX.json`（自动直推 + 状态机闭环）。",
                "- 代码确认推翻重来删死码（Git 留史）；对话与生产数据一律可逆归档禁误删。",
                "",
                "## 4. 各分线独立进度",
                "",
            ]
        )
        for row in roster:
            lines.append(f"### {row['title']}")
            lines.append("- 当前聚焦：初始化接管核查。")
            lines.append("")
        lines.extend(
            [
                "## 5. 跨线需求台账（`REQ-XX`）",
                "",
                "| 单号 | 发起方 | 承接方 | 模式 | 状态 | 备注 |",
                "| --- | --- | --- | --- | --- | --- |",
                "| `REQ-01` | 【总控】 | 【开发】 | 只读核查基线 | `OPEN` | 核实分支、依赖、测试命令与部署路径 |",
                "",
            ]
        )
        return "\n".join(lines)

    lines = [
        f"# {info['name']} Control Tower (`.local/control-tower.md`)",
        "",
        f"> Last synced: {now} | Type: `{info['app_type']}` | Preset: `{preset}` (local-only, gitignored)",
        "",
        "## 1. Track Roster (Coordinator Sole Creator)",
        "",
        "| Normalized Role | Direct Link | Scope | Pin | Status |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in roster:
        cid = row.get("id", "")
        link = f"[Open track](conversation://{cid})" if cid else "(manual / cross-IDE)"
        pin = "Pinned" if row.get("pinned") else "Standard"
        spec = ROLES[row["role"]]
        lines.append(f"| {row['title']} | {link} | {spec['en_scope']} | {pin} | {row.get('status', 'active')} |")
    lines.extend(
        [
            "",
            "## 2. Live Engineering Baseline",
            "",
            f"- Branch: `{info['branch']}` @ `{info['head_sha']}`",
            f"- Detected stack: {', '.join(info['stack'])}",
            f"- Worktrees: `{info['worktree_count']}`",
            f"- Type quality bar: {check_en}",
            "",
            "## 3. Shared Red Lines",
            "",
            "- Single write owner: only `[Dev]` edits main repo and releases; only `[Coordinator]` spawns tracks.",
            "- Ticket bus: use `ticket_bus.py` (`.local/bus/REQ-XX.json`) for auto-push & deterministic closure.",
            "- Delete dead code after approved rewrites (Git keeps history); archive chats reversibly.",
            "",
            "## 4. Per-Track Progress",
            "",
        ]
    )
    for row in roster:
        lines.append(f"### {row['title']}")
        lines.append("- Focus: initial takeover audit.")
        lines.append("")
    lines.extend(
        [
            "## 5. Cross-Track Request Ledger (`REQ-XX`)",
            "",
            "| ID | From | To | Mode | Status | Notes |",
            "| --- | --- | --- | --- | --- | --- |",
            "| `REQ-01` | [Coordinator] | [Dev] | Read-only baseline audit | `OPEN` | Verify branch, test suite, and release path |",
            "",
        ]
    )
    return "\n".join(lines)


def write_prompt_card(project_dir: Path, filename: str, content: str, dry_run: bool) -> Path:
    path = project_dir / ".local" / "bootstrap-prompts" / filename
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")
    return path


def append_roster_row(ct_path: Path, row: dict, lang: str) -> None:
    if not ct_path.exists():
        return
    raw = ct_path.read_text(encoding="utf-8")
    cid = row.get("id", "")
    link = (
        f"[点击直达](conversation://{cid})" if lang == "zh" and cid
        else (f"[Open track](conversation://{cid})" if cid else "(manual)")
    )
    pin = ("置顶" if row["pinned"] else "常规") if lang == "zh" else ("Pinned" if row["pinned"] else "Standard")
    spec = ROLES[row["role"]]
    scope = spec["zh_scope"] if lang == "zh" else spec["en_scope"]
    new_row = f"| {row['title']} | {link} | {scope} | {pin} | active |"
    if cid and f"conversation://{cid}" in raw:
        return
    lines = raw.splitlines()
    insert_idx = None
    in_roster = False
    for idx, ln in enumerate(lines):
        if ln.startswith("## 1."):
            in_roster = True
            continue
        if in_roster and ln.startswith("## 2."):
            insert_idx = idx
            break
    if insert_idx is None:
        raw = raw.rstrip() + f"\n{new_row}\n"
    else:
        while insert_idx > 0 and not lines[insert_idx - 1].strip():
            insert_idx -= 1
        lines.insert(insert_idx, new_row)
        raw = "\n".join(lines) + "\n"
    ct_path.write_text(raw, encoding="utf-8", newline="\n")


def resolve_preset(requested: str, app_type: str) -> str:
    return default_preset_for_type(app_type) if requested == "auto" else requested


def cmd_init(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")
    dry_run = not args.apply
    info = inspect_workspace(project_dir, args.type)
    preset = resolve_preset(args.preset, info["app_type"])
    client = ConversationClient(project_dir=project_dir, offline=args.offline, force_live=args.force_live)

    active_convs: list[dict] = []
    if client.available:
        try:
            active_convs = client.list_conversations()
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as exc:
            print(f"[warn] Could not query ConversationService ({exc}); using prompt-card mode.", file=sys.stderr)

    legacy_hints = []
    if (project_dir / "AGENTS.md").exists():
        legacy_hints.append("AGENTS.md")
    if (project_dir / ".local" / "control-tower.md").exists():
        legacy_hints.append(".local/control-tower.md")
    if len(active_convs) > 1:
        legacy_hints.append(f"{len(active_convs)} active conversations")
    if legacy_hints:
        print(f"[hint] Existing project artifacts detected ({', '.join(legacy_hints)}). Prefer `refactor` mode.")

    coord_title = role_title("coordinator", args.lang)
    dev_title = role_title("dev", args.lang)
    coord_prompt = build_starter_prompt("coordinator", args.lang, info, preset)
    dev_prompt = build_starter_prompt("dev", args.lang, info, preset)

    print(f"Mode: init ({'DRY-RUN' if dry_run else 'APPLY'}) | Project: {info['name']} | Type: {info['app_type']} | Preset: {preset} | {info['branch']} @ {info['head_sha']}")
    print(f"ConversationService: {'connected' if client.available else f'offline ({client.guard_reason})'}")
    print(f"  - .gitignore: {ensure_gitignore_local(project_dir, dry_run)}")
    print(f"  - .agentops/rules/project-rules.md: {ensure_project_rules(project_dir, info, dry_run)}")
    print(f"  - AGENTS.md: {ensure_agents_md(project_dir, info, args.lang, preset, dry_run)}")
    print(f"  - DESIGN.md: {ensure_design_md(project_dir, info, args.with_design, dry_run)}")
    print(f"  - .local/evolution-local.md: {ensure_evolution_local(project_dir, dry_run)}")

    roster: list[dict] = []
    if client.available:
        coord_id = client.current_conv_id
        existing_coord = next((c for c in active_convs if classify_conversation(c) == "coordinator"), None)
        existing_dev = next((c for c in active_convs if classify_conversation(c) == "dev"), None)

        if coord_id:
            print(f"  - Coordinator: upgrade & pin current {coord_id} as '{coord_title}'")
            if not dry_run:
                client.update_conversation(coord_id, {"title": coord_title, "pinned": True})
            roster.append({"role": "coordinator", "title": coord_title, "id": coord_id, "pinned": True, "status": "active"})
        elif existing_coord:
            cid = str(existing_coord["id"])
            print(f"  - Coordinator: reuse & pin {cid} as '{coord_title}'")
            if not dry_run:
                client.update_conversation(cid, {"title": coord_title, "pinned": True})
            roster.append({"role": "coordinator", "title": coord_title, "id": cid, "pinned": True, "status": "active"})
        else:
            print(f"  - Coordinator: create & pin '{coord_title}'")
            cid = ""
            if not dry_run:
                created = client.create_conversation(coord_title, ROLES["coordinator"]["model"], ["agent-ops-os", "coordinator"], coord_prompt)
                cid = str(created.get("id", ""))
                if cid:
                    client.update_conversation(cid, {"title": coord_title, "pinned": True})
            roster.append({"role": "coordinator", "title": coord_title, "id": cid, "pinned": True, "status": "active"})

        if existing_dev:
            did = str(existing_dev["id"])
            print(f"  - Dev: reuse & pin {did} as '{dev_title}'")
            if not dry_run:
                client.update_conversation(did, {"title": dev_title, "pinned": True})
            roster.append({"role": "dev", "title": dev_title, "id": did, "pinned": True, "status": "active"})
        else:
            print(f"  - Dev: Coordinator spawns & pins '{dev_title}'")
            did = ""
            if not dry_run:
                created = client.create_conversation(dev_title, ROLES["dev"]["model"], ["agent-ops-os", "dev"], dev_prompt)
                did = str(created.get("id", ""))
                if did:
                    client.update_conversation(did, {"title": dev_title, "pinned": True})
            roster.append({"role": "dev", "title": dev_title, "id": did, "pinned": True, "status": "active"})
    else:
        roster = [
            {"role": "coordinator", "title": coord_title, "id": "", "pinned": True, "status": "pending-manual"},
            {"role": "dev", "title": dev_title, "id": "", "pinned": True, "status": "pending-manual"},
        ]

    ct_path = project_dir / ".local" / "control-tower.md"
    if ct_path.exists():
        print("  - .local/control-tower.md: kept (existing ledger preserved)")
    else:
        if not dry_run:
            ct_path.parent.mkdir(parents=True, exist_ok=True)
            ct_path.write_text(render_control_tower(info, roster, args.lang, preset), encoding="utf-8", newline="\n")
        print(f"  - .local/control-tower.md: {'would create' if dry_run else 'created'}")

    c_card = write_prompt_card(project_dir, "starter-coordinator.md", f"# {coord_title}\n\n```text\n{coord_prompt}\n```", dry_run)
    d_card = write_prompt_card(project_dir, "starter-dev.md", f"# {dev_title}\n\n```text\n{dev_prompt}\n```", dry_run)
    print(f"  - Starter prompt cards: {c_card.name}, {d_card.name}")
    if dry_run:
        print("\n[dry-run] No files or conversations were modified. Re-run with --apply to execute.")
    return 0


def build_refactor_plan(convs: list[dict], current_id: str, lang: str, archive_unmatched: bool) -> list[dict]:
    sorted_convs = sorted(convs, key=conv_update_time, reverse=True)
    claimed_unique: dict[str, str] = {}
    actions: list[dict] = []

    explicit_coord = next(
        (c for c in sorted_convs if ROLES["coordinator"]["zh_tag"] in conv_display_title(c) or ROLES["coordinator"]["en_tag"].lower() in conv_display_title(c).lower()),
        None,
    )
    if current_id and explicit_coord is None:
        claimed_unique["coordinator"] = current_id

    for conv in sorted_convs:
        cid = str(conv.get("id", ""))
        title = conv_display_title(conv)
        if cid == current_id and claimed_unique.get("coordinator") == current_id:
            actions.append({"id": cid, "old_title": title, "role": "coordinator", "action": "PROMOTE_COORDINATOR", "new_title": role_title("coordinator", lang), "pinned": True, "reason": "Current conversation promoted to Coordinator"})
            continue

        detected = classify_conversation(conv)
        if detected is None:
            actions.append({
                "id": cid,
                "old_title": title,
                "role": "",
                "action": "ARCHIVE_UNMATCHED" if archive_unmatched else "KEEP_REVIEW",
                "new_title": title,
                "pinned": False,
                "reason": "No standard role matched (reversible archive)" if archive_unmatched else "No standard role matched (kept for manual review)",
            })
            continue

        if detected in UNIQUE_ROLES:
            if detected in claimed_unique:
                actions.append({"id": cid, "old_title": title, "role": detected, "action": "ARCHIVE_DUPLICATE", "new_title": title, "pinned": False, "reason": f"Duplicate '{detected}' track; newer {claimed_unique[detected][:8]} kept"})
                continue
            claimed_unique[detected] = cid

        new_t = title if detected == "feature" else role_title(detected, lang)
        actions.append({"id": cid, "old_title": title, "role": detected, "action": "RENAME_KEEP", "new_title": new_t, "pinned": detected in PINNED_ROLES, "reason": f"Matched '{detected}' role"})
    return actions


def cmd_refactor(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")
    dry_run = not args.apply
    info = inspect_workspace(project_dir, args.type)
    preset = resolve_preset(args.preset, info["app_type"])
    client = ConversationClient(project_dir=project_dir, offline=args.offline, force_live=args.force_live)

    convs: list[dict] = []
    if client.available:
        try:
            convs = client.list_conversations()
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as exc:
            print(f"[warn] Could not query ConversationService ({exc}); auditing workspace files only.", file=sys.stderr)

    if args.plan_json:
        raw_plan = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
        plan = raw_plan.get("actions", raw_plan) if isinstance(raw_plan, dict) else raw_plan
    else:
        plan = build_refactor_plan(convs, client.current_conv_id, args.lang, args.archive_unmatched)

    print(f"Mode: refactor ({'DRY-RUN' if dry_run else 'APPLY'}) | Project: {info['name']} | Type: {info['app_type']} | Preset: {preset} | {info['branch']} @ {info['head_sha']}")
    print(f"Existing governance files: {', '.join(info['existing_docs']) or '(none)'}")
    print(f"Active conversations scanned: {len(convs)}\n")
    print("| Action | ID | Old Title | New Title | Pin | Reason |")
    print("| --- | --- | --- | --- | --- | --- |")
    for item in plan:
        print(f"| `{item.get('action')}` | `{str(item.get('id', ''))[:8]}` | {item.get('old_title', '')} | {item.get('new_title', '')} | {'yes' if item.get('pinned') else 'no'} | {item.get('reason', '')} |")
    if not plan:
        print("| `(none)` | `-` | (no live conversations) | - | no | Workspace-only refactor |")

    if dry_run:
        print("\n[dry-run] Zero files or conversations were changed. Confirm the table above and re-run with --apply.")
        return 0

    print("\nApplying non-destructive workspace upgrades...")
    print(f"  - .gitignore: {ensure_gitignore_local(project_dir, False)}")
    print(f"  - .agentops/rules/project-rules.md: {ensure_project_rules(project_dir, info, False)}")
    print(f"  - AGENTS.md: {ensure_agents_md(project_dir, info, args.lang, preset, False)}")
    print(f"  - .local/evolution-local.md: {ensure_evolution_local(project_dir, False)}")

    roster: list[dict] = []
    has_coord = False
    has_dev = False
    calibration_cards: list[str] = []

    for item in plan:
        cid = str(item.get("id", ""))
        action = str(item.get("action", "KEEP_REVIEW"))
        role = str(item.get("role", ""))
        if action in ARCHIVE_ACTIONS:
            if client.available and cid:
                client.update_conversation(cid, {"archived": True, "pinned": False})
                print(f"  - archived (reversible): {cid[:8]} ({item.get('old_title', '')})")
            continue
        if action in {"PROMOTE_COORDINATOR", "RENAME_KEEP"} and role in ROLES:
            new_t = str(item.get("new_title") or role_title(role, args.lang))
            pin = bool(item.get("pinned", role in PINNED_ROLES))
            if client.available and cid:
                client.update_conversation(cid, {"title": new_t, "pinned": pin})
            roster.append({"role": role, "title": new_t, "id": cid, "pinned": pin, "status": "active"})
            if role == "coordinator":
                has_coord = True
            if role == "dev":
                has_dev = True
            if role != "coordinator" or action == "RENAME_KEEP":
                cal_prompt = build_calibration_prompt(role, str(item.get("old_title", new_t)), args.lang, info, preset)
                card_name = f"calibration-{role}-{cid[:8] or 'manual'}.md"
                write_prompt_card(project_dir, card_name, f"# {new_t}\n\n```text\n{cal_prompt}\n```", False)
                calibration_cards.append(card_name)

    if not has_coord:
        coord_title = role_title("coordinator", args.lang)
        cid = client.current_conv_id if client.available else ""
        if client.available and cid:
            client.update_conversation(cid, {"title": coord_title, "pinned": True})
        elif client.available:
            created = client.create_conversation(coord_title, ROLES["coordinator"]["model"], ["agent-ops-os", "coordinator"], build_starter_prompt("coordinator", args.lang, info, preset))
            cid = str(created.get("id", ""))
            if cid:
                client.update_conversation(cid, {"title": coord_title, "pinned": True})
        roster.insert(0, {"role": "coordinator", "title": coord_title, "id": cid, "pinned": True, "status": "active"})

    if not has_dev:
        dev_title = role_title("dev", args.lang)
        dev_prompt = build_starter_prompt("dev", args.lang, info, preset)
        did = ""
        if client.available:
            created = client.create_conversation(dev_title, ROLES["dev"]["model"], ["agent-ops-os", "dev"], dev_prompt)
            did = str(created.get("id", ""))
            if did:
                client.update_conversation(did, {"title": dev_title, "pinned": True})
        roster.append({"role": "dev", "title": dev_title, "id": did, "pinned": True, "status": "active"})
        write_prompt_card(project_dir, "starter-dev.md", f"# {dev_title}\n\n```text\n{dev_prompt}\n```", False)

    ct_path = project_dir / ".local" / "control-tower.md"
    ct_path.parent.mkdir(parents=True, exist_ok=True)
    ct_path.write_text(render_control_tower(info, roster, args.lang, preset), encoding="utf-8", newline="\n")
    print(f"  - .local/control-tower.md: refreshed ({len(roster)} active tracks)")
    if calibration_cards:
        print(f"  - Calibration prompt cards: {', '.join(calibration_cards)}")
    print("Done. Zero conversations were permanently deleted.")
    return 0


def cmd_spawn(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")
    dry_run = not args.apply
    info = inspect_workspace(project_dir, args.type)
    preset = resolve_preset(args.preset, info["app_type"])
    role = args.role
    if role == "feature" and not args.feature_name.strip():
        raise SystemExit("--feature-name is required when --role feature")

    if role not in PRESET_ROLES[preset]:
        print(f"[note] Role '{role}' is outside preset '{preset}'. Consider --preset full-ops if this track will stay active.")

    title = role_title(role, args.lang, args.feature_name)
    model = args.model or ROLES[role]["model"]
    pinned = ROLES[role]["pinned"]
    prompt = build_starter_prompt(role, args.lang, info, preset, args.feature_name)
    client = ConversationClient(project_dir=project_dir, offline=args.offline, force_live=args.force_live)

    if client.available:
        try:
            convs = client.list_conversations()
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            convs = []
        for conv in convs:
            existing_t = conv_display_title(conv)
            if role == "feature":
                if existing_t.lower() == title.lower():
                    print(f"[blocked] Feature track already exists: {existing_t} ({conv.get('id', '')})")
                    return 2
            elif classify_conversation(conv) == role:
                print(f"[blocked] Active '{role}' track already exists: {existing_t} ({conv.get('id', '')}). Reuse it instead.")
                return 2

    print(f"Mode: spawn ({'DRY-RUN' if dry_run else 'APPLY'}) | Role: {title} | Model: {model} | Pin: {pinned}")
    card_name = f"starter-{role}{('-' + re.sub(r'[^a-zA-Z0-9._-]+', '-', args.feature_name).strip('-')) if role == 'feature' else ''}.md"
    write_prompt_card(project_dir, card_name, f"# {title}\n\n```text\n{prompt}\n```", dry_run)

    if client.available and not dry_run:
        tags = ["agent-ops-os", role] + ([args.feature_name.strip()] if role == "feature" else [])
        created = client.create_conversation(title, model, tags, prompt)
        cid = str(created.get("id", ""))
        if cid:
            client.update_conversation(cid, {"title": title, "pinned": pinned})
        append_roster_row(project_dir / ".local" / "control-tower.md", {"role": role, "title": title, "id": cid, "pinned": pinned}, args.lang)
        print(f"  - Created conversation: {cid} ({title})")
        print("  - Registered in .local/control-tower.md")
    elif not client.available:
        print(f"  - Offline/cross-IDE mode: starter card saved to .local/bootstrap-prompts/{card_name}")
    else:
        print(f"  - [dry-run] Would spawn '{title}' and register in .local/control-tower.md")
    return 0


def detect_rule_conflicts(project_dir: Path) -> tuple[list[str], list[str]]:
    """Detect pasted global OS duplication and cross-zone mutually exclusive or safety-weakening rules."""
    bloat_issues: list[str] = []
    conflict_issues: list[str] = []

    ag = project_dir / "AGENTS.md"
    if ag.exists():
        raw = ag.read_text(encoding="utf-8", errors="ignore")
        raw_unmanaged = re.sub(
            r"<!--\s*agent-ops-os:start\s*-->.*?<!--\s*agent-ops-os:end\s*-->",
            "",
            raw,
            flags=re.S,
        )
        unmanaged_sz = len(raw_unmanaged.encode("utf-8"))
        if unmanaged_sz >= 12_000:
            bloat_issues.append(f"AGENTS.md unmanaged text is {unmanaged_sz}B (>= 12 KB); move long rules into .agentops/rules/")
        for marker in ("## 3. 12-Gate Delivery", "## 3. 12 关交付与双盲互审主轴"):
            if marker in raw_unmanaged:
                bloat_issues.append(f"AGENTS.md duplicates global OS section '{marker}'")

    zone_files: list[tuple[str, Path]] = []
    ao_home = Path(os.environ.get("AGENT_OPS_OS_HOME", "").strip() or (Path.home() / ".agent-ops-os")).expanduser()
    personal_md = ao_home / "local-rules" / "personal-rules.md"
    if personal_md.exists():
        zone_files.append(("Zone2:personal-rules.md", personal_md))
    if ag.exists():
        zone_files.append(("Zone3:AGENTS.md", ag))
    pr_dir = project_dir / ".agentops" / "rules"
    if pr_dir.is_dir():
        for fp in sorted(pr_dir.glob("*.md")):
            zone_files.append((f"Zone3:.agentops/rules/{fp.name}", fp))
    ov_md = project_dir / ".local" / "overrides.md"
    if ov_md.exists():
        zone_files.append(("Zone4:.local/overrides.md", ov_md))

    main_only_re = re.compile(r"(仅在\s*main\s*开发|直接推\s*main|commit directly to main|push directly to main|main-only)", re.I)
    no_direct_main_re = re.compile(r"(禁止直推\s*main|严禁直推\s*main|never push directly to main|pr[- ]only to main|no direct push to main)", re.I)
    zero_downtime_re = re.compile(r"(零停机|zero[- ]downtime)", re.I)
    recreate_deploy_re = re.compile(r"(docker compose up -d.*recreate|原地重建|always recreate container)", re.I)
    force_push_allow_re = re.compile(r"(允许强推|allow force[- ]push|git push --force to main)", re.I)
    prohibit_hint_re = re.compile(r"(严禁|禁止|不得|never|do not|ban |forbidden)", re.I)
    safety_weaken_re = re.compile(r"(disable dual review|skip dual review|skip live[- ]code audit|allow committing \.env|disable secret scan|跳过审查|跳过双盲|允许提交\s*\.env|忽略密钥泄露)", re.I)
    # Ignore placeholder angle-bracket example lines such as `<e.g., main-only ... OR PR-only ...>`
    hits_main_only: list[str] = []
    hits_no_direct: list[str] = []
    hits_zero_dt: list[str] = []
    hits_recreate: list[str] = []
    for label, fp in zone_files:
        for idx, line in enumerate(fp.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            stripped = line.strip()
            if not stripped or "<e.g." in stripped.lower() or "cannot be disabled" in stripped.lower():
                continue
            if main_only_re.search(stripped):
                hits_main_only.append(f"{label}:L{idx}")
            if no_direct_main_re.search(stripped):
                hits_no_direct.append(f"{label}:L{idx}")
            if zero_downtime_re.search(stripped):
                hits_zero_dt.append(f"{label}:L{idx}")
            if recreate_deploy_re.search(stripped) and not prohibit_hint_re.search(stripped):
                hits_recreate.append(f"{label}:L{idx}")
            if force_push_allow_re.search(stripped) and not prohibit_hint_re.search(stripped):
                conflict_issues.append(f"safety-floor override in {label}:L{idx} ({stripped[:60]})")
            if safety_weaken_re.search(stripped):
                conflict_issues.append(f"safety-floor override in {label}:L{idx} ({stripped[:60]})")

    if hits_main_only and hits_no_direct:
        conflict_issues.append(
            f"branch conflict: main-only ({', '.join(hits_main_only[:2])}) vs no-direct-main ({', '.join(hits_no_direct[:2])})"
        )
    if hits_zero_dt and hits_recreate:
        conflict_issues.append(
            f"deploy conflict: zero-downtime ({', '.join(hits_zero_dt[:2])}) vs recreate ({', '.join(hits_recreate[:2])})"
        )
    return bloat_issues, conflict_issues


def cmd_doctor(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")
    info = inspect_workspace(project_dir, args.type)
    checks: list[tuple[str, bool, str]] = []

    gi = project_dir / ".gitignore"
    gi_ok = gi.exists() and bool(re.search(r"(^|\n)/?\.local/?(\r?\n|$)", gi.read_text(encoding="utf-8", errors="ignore")))
    nested_repos = info.get("nested_git_repos") or []
    if not info["is_git"] and nested_repos:
        checks.append(("gitignore .local/", True, "multi-repo workspace root (outside nested git repos)"))
    else:
        checks.append(("gitignore .local/", gi_ok, "ok" if gi_ok else "add `.local/` to .gitignore"))

    z3_dir = project_dir / ".agentops" / "rules"
    checks.append(("Zone3 .agentops/rules/", z3_dir.is_dir(), "ok" if z3_dir.is_dir() else "run bootstrap_project.py init/refactor --apply"))

    if info["is_git"]:
        tracked_local = run_git(project_dir, ["ls-files", ".local"])
        checks.append(("Zone4 .local untracked", not tracked_local, "ok" if not tracked_local else f"tracked files under .local/: {len(tracked_local.splitlines())}"))

    ag = project_dir / "AGENTS.md"
    ag_ok = ag.exists() and "AgentOps OS" in ag.read_text(encoding="utf-8", errors="ignore")
    checks.append(("AGENTS.md governance", ag_ok, "ok" if ag_ok else "run bootstrap_project.py init/refactor --apply"))

    bloat_issues, conflict_issues = detect_rule_conflicts(project_dir)
    checks.append(("no duplicated global OS", not bloat_issues, "ok" if not bloat_issues else "; ".join(bloat_issues)))
    checks.append(("no cross-zone conflicts", not conflict_issues, "ok" if not conflict_issues else "; ".join(conflict_issues)))

    ct = project_dir / ".local" / "control-tower.md"
    checks.append(("control-tower.md", ct.exists(), "ok" if ct.exists() else "missing .local/control-tower.md"))

    bdir = project_dir / ".local" / "bus"
    open_tickets = 0
    if bdir.exists():
        for fp in bdir.glob("*.json"):
            try:
                t = json.loads(fp.read_text(encoding="utf-8"))
                if t.get("state") != "CLOSED":
                    open_tickets += 1
            except (OSError, json.JSONDecodeError):
                pass
    checks.append(("ticket bus closure", open_tickets == 0, "0 open" if open_tickets == 0 else f"{open_tickets} open ticket(s) in .local/bus/"))

    if info["is_git"]:
        dirty = run_git(project_dir, ["status", "--short"])
        checks.append(("git clean tree", not dirty, "clean" if not dirty else f"{len(dirty.splitlines())} uncommitted path(s)"))
    elif nested_repos:
        summary = ", ".join(f"{r['name']}@{r['sha']}" for r in nested_repos[:3])
        checks.append(("multi-repo git", True, f"{len(nested_repos)} nested repo(s): {summary}"))
    else:
        checks.append(("git repository", False, "not a git repository yet"))

    client = ConversationClient(project_dir=project_dir, offline=args.offline, force_live=args.force_live)
    if client.available:
        try:
            convs = client.list_conversations()
            seen_roles: dict[str, int] = {}
            pinned_count = 0
            for c in convs:
                if (c.get("annotations") or {}).get("pinned"):
                    pinned_count += 1
                r = classify_conversation(c)
                if r in UNIQUE_ROLES:
                    seen_roles[r] = seen_roles.get(r, 0) + 1
            dups = [r for r, n in seen_roles.items() if n > 1]
            checks.append(("no duplicate tracks", not dups, "ok" if not dups else f"duplicates: {', '.join(dups)}"))
            checks.append(("pinned quota <= 2", pinned_count <= 2, f"pinned={pinned_count}"))
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            checks.append(("ConversationService", True, "unreachable (skipped)"))

    print(f"AgentOps OS Doctor | Project: {info['name']} | Type: {info['app_type']} | {info['branch']} @ {info['head_sha']}")
    all_ok = True
    for name, ok, msg in checks:
        mark = "PASS" if ok else "WARN"
        if not ok:
            all_ok = False
        print(f"  [{mark}] {name:24s} {msg}")
    return 0 if all_ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="AgentOps OS project init, legacy refactor, track spawner, and doctor.")
    sub = parser.add_subparsers(dest="command", required=True)

    common = [
        ("--project", {"default": ".", "help": "Project root directory."}),
        ("--type", {"choices": ["auto", "web", "mobile", "desktop", "game", "backend", "cli"], "default": "auto"}),
        ("--preset", {"choices": ["auto", "minimal", "engineering", "full-ops"], "default": "auto"}),
        ("--offline", {"action": "store_true", "help": "Never connect to Antigravity ConversationService."}),
        ("--force-live", {"action": "store_true", "help": "Allow live ConversationService even for temp/external dirs."}),
    ]

    p_init = sub.add_parser("init", help="Bootstrap a new project: Coordinator first, Dev second.")
    for flag, kw in common:
        p_init.add_argument(flag, **kw)
    p_init.add_argument("--lang", choices=["en", "zh"], default="en")
    p_init.add_argument("--with-design", action="store_true")
    p_init.add_argument("--apply", action="store_true")

    p_ref = sub.add_parser("refactor", help="Audit and refactor a legacy project safely (zero deletes).")
    for flag, kw in common:
        p_ref.add_argument(flag, **kw)
    p_ref.add_argument("--lang", choices=["en", "zh"], default="en")
    p_ref.add_argument("--plan-json", default="")
    p_ref.add_argument("--archive-unmatched", action="store_true")
    p_ref.add_argument("--apply", action="store_true")

    p_sp = sub.add_parser("spawn", help="Coordinator-only: deduplicate and spawn one specialist or feature track.")
    for flag, kw in common:
        p_sp.add_argument(flag, **kw)
    p_sp.add_argument("--role", required=True, choices=[r for r in ROLES.keys() if r != "coordinator"])
    p_sp.add_argument("--feature-name", default="")
    p_sp.add_argument("--lang", choices=["en", "zh"], default="en")
    p_sp.add_argument("--model", default="")
    p_sp.add_argument("--apply", action="store_true")

    p_doc = sub.add_parser("doctor", help="Run 1-second health check across governance files, tickets, git, and tracks.")
    p_doc.add_argument("--project", default=".")
    p_doc.add_argument("--type", choices=["auto", "web", "mobile", "desktop", "game", "backend", "cli"], default="auto")
    p_doc.add_argument("--offline", action="store_true", help="Never connect to Antigravity ConversationService.")
    p_doc.add_argument("--force-live", action="store_true", help="Allow live ConversationService even for temp/external dirs.")

    args = parser.parse_args()
    if args.command == "init":
        return cmd_init(args)
    if args.command == "refactor":
        return cmd_refactor(args)
    if args.command == "spawn":
        return cmd_spawn(args)
    return cmd_doctor(args)


if __name__ == "__main__":
    sys.exit(main())
