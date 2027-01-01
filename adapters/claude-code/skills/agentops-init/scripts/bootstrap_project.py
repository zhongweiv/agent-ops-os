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


CONTROL_TOWER_BUDGET_BYTES = 15_360
ROLE_PLAN_MAX_AGE_DAYS = 14

ROLE_GOVERNANCE: dict[str, dict] = {
    "coordinator": {
        "wave": 4,
        "upstream_deps": ["debug", "infra", "mail", "ads", "ops", "seo", "dist", "dev"],
        "domains": ["executive-cockpit", "track-governance", "mece-arbitration", "cross-track-review"],
        "assets": [".local/control-tower.md", ".local/roles/"],
        "north_star_en": "Net outcome growth, zero multi-track drift, crisp owner decision briefs",
        "north_star_zh": "全局净增长、零多线跑偏失控、每周 1 页高密度决策单",
    },
    "dev": {
        "wave": 3,
        "upstream_deps": ["debug", "ops"],
        "domains": ["main-repo-code", "production-releases", "architecture-roadmap"],
        "assets": ["main-branch", "ci-cd"],
        "north_star_en": "Zero-regression zero-downtime delivery and measurable conversion/perf lift",
        "north_star_zh": "零回归零停机交付，关键链路性能与转化体验持续提升",
    },
    "debug": {
        "wave": 1,
        "upstream_deps": [],
        "domains": ["reliability-triage", "error-radar", "incident-forensics"],
        "assets": ["runtime-logs", "error-telemetry"],
        "north_star_en": "Zero issues discovered by users/owner before internal detection",
        "north_star_zh": "用户与老板先于内部发现的故障数归 0，同类报错复发率持续下降",
    },
    "ops": {
        "wave": 2,
        "upstream_deps": ["debug", "mail", "ads"],
        "domains": ["customer-activation", "retention-community", "support-kb-announcements"],
        "assets": ["support-kb", "announcements", "community-channels"],
        "north_star_en": "Activation rate, first-paid rate, and repeat/retention rate",
        "north_star_zh": "激活率、激活首充率与低余额/沉默老客复购率",
    },
    "seo": {
        "wave": 3,
        "upstream_deps": ["ads", "ops", "debug"],
        "domains": ["search-seo", "generative-geo", "owned-content-authority"],
        "assets": ["sitemap", "webmaster-consoles", "geo-benchmark-suite"],
        "north_star_en": "Organic and AI-referred qualified signups/revenue (not raw post counts)",
        "north_star_zh": "自然搜索与 AI 推荐带来的真实注册/激活/付费（非发稿或推送数量）",
    },
    "dist": {
        "wave": 3,
        "upstream_deps": ["mail", "debug"],
        "domains": ["external-distribution", "ecosystem-integrations", "social-amplification"],
        "assets": ["directory-pool", "oss-ecosystem-prs", "official-social-account"],
        "north_star_en": "Non-paid qualified activations/customers from external ecosystems",
        "north_star_zh": "非付费外部生态产出的真实激活与首充客户（非提交总数）",
    },
    "ads": {
        "wave": 1,
        "upstream_deps": [],
        "domains": ["paid-acquisition", "search-term-mining", "paid-unit-economics"],
        "assets": ["ad-accounts", "conversion-exports"],
        "north_star_en": "Positive-ROI CAC and payback with zero idle spend/patrols",
        "north_star_zh": "正 ROI 获客成本与回本周期（严禁只盯 0 拒审或空转暂停户）",
    },
    "mail": {
        "wave": 1,
        "upstream_deps": [],
        "domains": ["inbox-triage", "partner-crm", "deliverability-health"],
        "assets": ["primary-inbox", "lead-crm-ledger"],
        "north_star_en": "High-value lead/partner closure rate and zero missed alerts",
        "north_star_zh": "高价值商务/大客户/供应商线索闭环率，关键告警零漏报",
    },
    "infra": {
        "wave": 1,
        "upstream_deps": [],
        "domains": ["cloud-finops", "vendor-supply-chain", "dns-storage-quotas"],
        "assets": ["cloud-accounts", "vendor-contracts"],
        "north_star_en": "Predictable unit cost, vendor redundancy, >=14d price-change warnings",
        "north_star_zh": "成本与毛利可控、多通道高可用、上游涨价至少提前 14 天预警",
    },
    "feature": {
        "wave": 3,
        "upstream_deps": ["dev"],
        "domains": ["isolated-feature-branch"],
        "assets": ["feature-worktree"],
        "north_star_en": "Clean isolated delivery with zero shared-component regressions",
        "north_star_zh": "独立分支高质交付，合入前零共享组件回归",
    },
}


def build_starter_prompt(role: str, lang: str, info: dict, preset: str, slug: str = "") -> str:
    spec = ROLES[role]
    gov = ROLE_GOVERNANCE[role]
    title = role_title(role, lang, slug)
    stack_str = ", ".join(info["stack"])
    check_en, check_zh = APP_TYPE_CHECKLIST[info["app_type"]]
    deps = ", ".join(gov["upstream_deps"]) or "(external live truth)"
    domains = ", ".join(gov["domains"])
    if lang == "zh":
        return "\n".join(
            [
                f"1. 规范角色名与唯一北极星：{title}；北极星：{gov['north_star_zh']}（严禁拿动作数量冒充结果）。",
                f"2. MECE 唯一主责域（绝不共管）：{domains}；权限：{spec['zh_scope']}；严禁：{spec['zh_redline']}。收到越界任务必经 `agentops send` 转交唯一主责分线，严禁顺手另起一套进度。",
                f"3. 必读事实源：先读项目 `{info['name']}`（类型：`{info['app_type']}`，预设：`{preset}`）下的 `AGENTS.md`、`DESIGN.md`（如有）、`.local/control-tower.md` 与 `.local/roles/{role}-os.md`（按 7 步一线专家闭环运作，先写明确不做清单，严禁生搬硬套）。",
                f"4. 四波次协作（Wave {gov['wave']}）：上游依赖 `{deps}`；开始前先查 `.local/signals/` 最新水位，完成时更新本线 `.local/signals/{role}.json` 与 14 天滚动计划。",
                f"5. 基线与验收：分支 `{info['branch']}` @ `{info['head_sha']}`，技术栈：{stack_str}；本类型必查：{check_zh}。",
                "6. 开场动作：先读上述文件核查真态，用三段简明汇报确认主责边界、明确不做清单、主动发现的首个机会/盲区与下一步滚动动作；本轮不擅自改代码或外发。",
            ]
        )
    return "\n".join(
        [
            f"1. Role & North Star: {title}; north star: {gov['north_star_en']} (never count raw activity as done).",
            f"2. MECE sole ownership (zero co-management): {domains}; scope: {spec['en_scope']}; never: {spec['en_redline']}. Hand off any out-of-scope task immediately via `agentops send` instead of running parallel state.",
            f"3. Source of truth: Read `AGENTS.md`, `DESIGN.md` (if present), `.local/control-tower.md`, and `.local/roles/{role}-os.md` in `{info['name']}` (type: `{info['app_type']}`, preset: `{preset}`). Operate via the 7-stage expert loop with an explicit Kill-List — never copy tactics blindly from other projects.",
            f"4. 4-wave DAG (Wave {gov['wave']}): upstream inputs `{deps}`. Check `.local/signals/` first and publish `.local/signals/{role}.json` + refresh your 14-day rolling plan on completion.",
            f"5. Baseline & quality bar: branch `{info['branch']}` @ `{info['head_sha']}`, stack: {stack_str}; focus: {check_en}.",
            "6. Opening step: Verify live state and reply in 3 concise parts confirming owned scope, explicit Kill-List, first newly spotted opportunity/gap, and next rolling step; do not edit code or send external actions yet.",
        ]
    )


def build_calibration_prompt(role: str, conv_title: str, lang: str, info: dict, preset: str) -> str:
    spec = ROLES[role]
    gov = ROLE_GOVERNANCE[role]
    target_title = role_title(role, lang)
    domains = ", ".join(gov["domains"])
    if lang == "zh":
        return "\n".join(
            [
                f"【角色校准｜v2.0 升级接管】请将本对话（原名：{conv_title}）升级为 `{target_title}`（项目类型：`{info['app_type']}`，预设：`{preset}`，Wave {gov['wave']}）。",
                f"1. 唯一北极星与职责：{gov['north_star_zh']}；职责：{spec['zh_duty']}。",
                f"2. MECE 唯一主责域：{domains}；红线：{spec['zh_redline']}；越界任务立即经 `agentops send` 转交唯一主责。",
                f"3. 立即核实真态：重读 `AGENTS.md`、`.local/control-tower.md`（<= 15 KB）与 `.local/roles/{role}-os.md`（基线 `{info['branch']}` @ `{info['head_sha']}`），补齐 7 步专家闭环、外部标杆调研与明确不做清单。",
                "4. 反空转与滚动计划：列出当前在途 60/20/20 组合、最近 14 天淘汰了什么低效动作，以及主动发现的下 1 个高杠杆突破口。",
                "5. 回复要求：用三段简明汇报确认接管并核实全部未闭环工单。",
            ]
        )
    return "\n".join(
        [
            f"[Role Calibration | v2.0 Upgrade] Upgrade this conversation (previously: {conv_title}) into `{target_title}` (type: `{info['app_type']}`, preset: `{preset}`, Wave {gov['wave']}).",
            f"1. North Star & duty: {gov['north_star_en']}; duty: {spec['en_duty']}.",
            f"2. MECE sole ownership: {domains}; red line: {spec['en_redline']}; hand off out-of-scope tasks via `agentops send`.",
            f"3. Re-verify live truth: Re-read `AGENTS.md`, `.local/control-tower.md` (<= 15 KB), and `.local/roles/{role}-os.md` (baseline `{info['branch']}` @ `{info['head_sha']}`). Apply the 7-stage loop, external benchmarking, and explicit Kill-List.",
            "4. Rolling plan & culls: Summarize your active 60/20/20 mix, zero-ROI habits killed recently, and top newly spotted leverage opportunity.",
            "5. Reply: Respond with a 3-part summary confirming takeover and verified open tickets.",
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


def ensure_role_os_card(
    project_dir: Path,
    role: str,
    info: dict,
    lang: str,
    preset: str,
    dry_run: bool,
) -> str:
    if role not in ROLE_GOVERNANCE:
        return "skipped"
    target = project_dir / ".local" / "roles" / f"{role}-os.md"
    if target.exists():
        return "kept"
    gov = ROLE_GOVERNANCE[role]
    today = datetime.date.today().isoformat()
    deps_yaml = "[" + ", ".join(gov["upstream_deps"]) + "]"
    domains_yaml = "[" + ", ".join(gov["domains"]) + "]"
    assets_yaml = "[" + ", ".join(gov["assets"]) + "]"
    ns = gov["north_star_zh"] if lang == "zh" else gov["north_star_en"]
    title = role_title(role, lang) if role != "feature" else role_title(role, lang, "branch")

    if lang == "zh":
        content = f"""---
role: {role}
wave: {gov['wave']}
upstream_deps: {deps_yaml}
owned_domains: {domains_yaml}
owned_assets: {assets_yaml}
last_reviewed: {today}
plan_horizon_days: 14
north_star: "{ns}"
---

# {title} · 项目动态作战卡

> 项目：`{info['name']}` ｜ 类型：`{info['app_type']}` ｜ 预设：`{preset}` ｜ 技术栈：{', '.join(info['stack'])}
> 方法论来源：全局 `role-mastery` 7 步专家闭环（严禁照搬其他项目战术）。

## 1. 项目基因适配与明确不做清单（Kill-List）
- 目标买家与决策链：<按本项目实态填写>
- 当前唯一主瓶颈：<按本项目最新真数据填写>
- **明确不适用于本项目的打法（防生搬硬套）**：<列出至少 2 项本项目绝不照抄的渠道/战术>

## 2. 北极星与反虚荣约束
- 北极星：{ns}
- 反虚荣指标：严禁用提交数、发稿篇数、巡检次数或「0 报错」冒充业务成果。

## 3. MECE 唯一主责资产（严禁跨线共管）
- 主责域：{', '.join(gov['domains'])}
- 主责资产：{', '.join(gov['assets'])}
- 越界拦截：收到非本域请求立即 `agentops send` 转交唯一主责分线。

## 4. 外部一线标杆与平台变化笔记
- 最近调研日期：{today}
- 待补对标：联网核查当前行业前 10 标杆与平台算法/规则最新变动。

## 5. 14 天滚动计划与证据卡（60 / 20 / 20）
| 轨 | 事项 | 数据源（证据） | 量化目标 | 验收窗 | 放大 / 淘汰阈值 |
| --- | --- | --- | --- | --- | --- |
| 60% 复利 | <主航道动作> | <实测数据> | <北极星变化> | `D+7/D+14` | <阈值> |
| 20% 热点 | <窗口快捕> | <新发布/热议> | <捕获指标> | `D+3` | <阈值> |
| 20% 拓展 | <ICE 实验> | <缺口分析> | <验证信号> | `D+14` | <阈值> |

## 6. 已淘汰打法与已删除弃用定时记录（Kill Log）
| 日期 | 淘汰项 | 原因与数据 | 替代去向 |
| --- | --- | --- | --- |
| `{today}` | (初始化暂无) | - | - |

## 7. 总控最近一次 6 维深审记录
- 状态：初始化待首轮深审（`agentops audit-track --project . --role {role}`）。
"""
    else:
        content = f"""---
role: {role}
wave: {gov['wave']}
upstream_deps: {deps_yaml}
owned_domains: {domains_yaml}
owned_assets: {assets_yaml}
last_reviewed: {today}
plan_horizon_days: 14
north_star: "{ns}"
---

# {title} - Project Operating Card

> Project: `{info['name']}` | Type: `{info['app_type']}` | Preset: `{preset}` | Stack: {', '.join(info['stack'])}
> Powered by the portable `role-mastery` 7-stage expert loop (never copy tactics blindly from other projects).

## 1. Project Context Fit & Explicit Kill-List
- Primary buyer & buying cycle: <fill from live project truth>
- #1 bottleneck right now: <fill from real metrics>
- **Does NOT Apply Here (anti-copy-paste)**: <list >= 2 tactics/channels explicitly excluded for this project>

## 2. North Star & Anti-Vanity Guardrail
- North Star: {ns}
- Anti-vanity rule: never report submission counts, post counts, or patrol counts as outcomes.

## 3. MECE Sole-Owned Scope (Zero Co-Management)
- Owned domains: {', '.join(gov['domains'])}
- Owned assets: {', '.join(gov['assets'])}
- Misroute rule: hand off out-of-scope requests immediately via `agentops send`.

## 4. External Tier-1 Benchmark Notes
- Last benchmarked: {today}
- Action: research current Top-10 winners and platform algorithm/policy changes via web search.

## 5. 14-Day Rolling Plan & Evidence Cards (60 / 20 / 20)
| Bucket | Initiative | Demand Source | Target Metric | Window | Scale / Kill Line |
| --- | --- | --- | --- | --- | --- |
| 60% Core | <compounding play> | <real data> | <outcome delta> | `D+7/D+14` | <threshold> |
| 20% Trend | <24h capture> | <live spike> | <capture metric> | `D+3` | <threshold> |
| 20% Expand | <ICE experiment> | <gap analysis> | <validation signal> | `D+14` | <threshold> |

## 6. Kill Log (Retired Zero-ROI Tactics & Deleted Deprecated Schedules)
| Date | Retired Item | Evidence / Reason | Replacement |
| --- | --- | --- | --- |
| `{today}` | (none yet) | - | - |

## 7. Last Coordinator 6-Dimension Deep Audit
- Status: initialized, awaiting first review (`agentops audit-track --project . --role {role}`).
"""
    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    return "created"


def parse_simple_frontmatter(path: Path) -> dict[str, object]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", raw, re.S)
    if not m:
        return {}
    meta: dict[str, object] = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            meta[key] = [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
        else:
            meta[key] = val.strip('"').strip("'")
    return meta


def check_role_cards_health(project_dir: Path, stale_days: int = ROLE_PLAN_MAX_AGE_DAYS) -> tuple[list[str], list[str]]:
    """Return (mece_overlaps, stale_or_incomplete_plans) across .local/roles/*-os.md."""
    rdir = project_dir / ".local" / "roles"
    if not rdir.is_dir():
        return [], []
    domain_claims: dict[str, list[str]] = {}
    asset_claims: dict[str, list[str]] = {}
    stale_issues: list[str] = []
    today = datetime.date.today()

    for fp in sorted(rdir.glob("*-os.md")):
        meta = parse_simple_frontmatter(fp)
        role_name = str(meta.get("role") or fp.stem.replace("-os", "")).strip()
        for dom in (meta.get("owned_domains") or []):
            slug = str(dom).strip().lower()
            if slug:
                domain_claims.setdefault(slug, []).append(role_name)
        for asset in (meta.get("owned_assets") or []):
            slug = str(asset).strip().lower()
            if slug:
                asset_claims.setdefault(slug, []).append(role_name)
        rev = str(meta.get("last_reviewed") or "").strip()
        if not rev:
            stale_issues.append(f"{role_name}: missing last_reviewed")
        else:
            try:
                rev_dt = datetime.date.fromisoformat(rev[:10])
                age = (today - rev_dt).days
                if age > stale_days:
                    stale_issues.append(f"{role_name}: plan stale ({age}d > {stale_days}d)")
            except ValueError:
                stale_issues.append(f"{role_name}: invalid last_reviewed '{rev}'")

    overlaps: list[str] = []
    for slug, owners in sorted(domain_claims.items()):
        uniq = sorted(set(owners))
        if len(uniq) > 1:
            overlaps.append(f"domain '{slug}' co-owned by {', '.join(uniq)}")
    for slug, owners in sorted(asset_claims.items()):
        uniq = sorted(set(owners))
        if len(uniq) > 1:
            overlaps.append(f"asset '{slug}' co-owned by {', '.join(uniq)}")
    return overlaps, stale_issues


def check_dag_schedule_inversions(project_dir: Path) -> list[str]:
    """Validate .local/schedules/wave-plan.json has zero upstream->downstream time inversions."""
    plan_path = project_dir / ".local" / "schedules" / "wave-plan.json"
    if not plan_path.is_file():
        return []
    try:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"invalid wave-plan.json: {exc}"]
    issues: list[str] = []
    jobs = data.get("jobs") or []
    by_tier: dict[str, list[dict]] = {}
    for job in jobs:
        if not job.get("enabled", True):
            continue
        tier = str(job.get("tier") or "")
        if tier in {"daily_radar", "weekly_deep"}:
            by_tier.setdefault(tier, []).append(job)
    for tier, items in by_tier.items():
        first_run: dict[str, int] = {}
        for item in items:
            role = str(item.get("owner_role") or "")
            mins = item.get("minute_of_day")
            if role and isinstance(mins, int):
                first_run[role] = min(first_run.get(role, mins), mins)
        for item in items:
            role = str(item.get("owner_role") or "")
            mins = item.get("minute_of_day")
            if not role or not isinstance(mins, int):
                continue
            deps = item.get("upstream_deps")
            if deps is None and role in ROLE_GOVERNANCE:
                deps = ROLE_GOVERNANCE[role]["upstream_deps"]
            for dep in (deps or []):
                if dep in first_run and mins < first_run[dep]:
                    issues.append(f"{tier}: '{role}' ({mins}m) runs before upstream '{dep}' ({first_run[dep]}m)")
    return issues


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
            "| 角色规范名 | 会话直达 | Wave | MECE 主责域 | 作战卡 | 置顶 | 状态 |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for row in roster:
            cid = row.get("id", "")
            link = f"[点击直达](conversation://{cid})" if cid else "(待创建 / 跨端会话)"
            pin = "置顶" if row.get("pinned") else "常规"
            gov = ROLE_GOVERNANCE[row["role"]]
            card_link = f"[{row['role']}-os.md](./roles/{row['role']}-os.md)"
            lines.append(f"| {row['title']} | {link} | W{gov['wave']} | `{', '.join(gov['domains'][:2])}` | {card_link} | {pin} | {row.get('status', 'active')} |")
        lines.extend(
            [
                "",
                "## 2. 实时经营基线与本周瓶颈",
                "",
                f"- 分支：`{info['branch']}` @ `{info['head_sha']}` ｜ 技术栈：{', '.join(info['stack'])}",
                f"- 类型验收重点：{check_zh}",
                "- 驾驶舱纪律：本文件严格 `<= 15 KB`；历史流水归档至 `.local/archive/`。",
                "",
                "## 3. 全局共守红线（MECE + 四波次）",
                "",
                "- 一责一主：每个领域/渠道/资产严格 1 条主责分线；越界任务经 `agentops send` 转交。",
                "- 唯一写入权：仅 `【开发】` 修改主仓与发版；仅 `【总控】` 增开分线并定期 `agentops audit-track` 把关。",
                "- 四波次 DAG：Wave 1 一手信号 -> Wave 2 用户真相 -> Wave 3 增长与工程 -> Wave 4 总控统筹。",
                "",
                "## 4. 在途跨线需求台账（`REQ-XX`，仅留活跃项）",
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
        f"> Last synced: {now} | Type: `{info['app_type']}` | Preset: `{preset}` (executive cockpit <= 15 KB, gitignored)",
        "",
        "## 1. Track Roster (MECE Single-Owner, Coordinator Sole Creator)",
        "",
        "| Normalized Role | Direct Link | Wave | MECE Domains | Operating Card | Pin | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in roster:
        cid = row.get("id", "")
        link = f"[Open track](conversation://{cid})" if cid else "(manual / cross-IDE)"
        pin = "Pinned" if row.get("pinned") else "Standard"
        gov = ROLE_GOVERNANCE[row["role"]]
        card_link = f"[{row['role']}-os.md](./roles/{row['role']}-os.md)"
        lines.append(f"| {row['title']} | {link} | W{gov['wave']} | `{', '.join(gov['domains'][:2])}` | {card_link} | {pin} | {row.get('status', 'active')} |")
    lines.extend(
        [
            "",
            "## 2. Live Baseline & Top Bottlenecks",
            "",
            f"- Branch: `{info['branch']}` @ `{info['head_sha']}` | Stack: {', '.join(info['stack'])}",
            f"- Type quality bar: {check_en}",
            "- Cockpit hygiene: keep this file `<= 15 KB`; archive historical logs under `.local/archive/`.",
            "",
            "## 3. Shared Governance (MECE + 4-Wave DAG)",
            "",
            "- Single owner per domain/channel/asset; hand off misrouted tasks immediately via `agentops send`.",
            "- Single write owner: only `[Dev]` edits main repo and releases; only `[Coordinator]` spawns tracks and runs `agentops audit-track`.",
            "- 4-Wave DAG: Wave 1 Raw Signals -> Wave 2 Customer Truth -> Wave 3 Growth & Build -> Wave 4 Executive Review.",
            "",
            "## 4. Open Cross-Track Request Ledger (`REQ-XX`)",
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
    for rkey in ("coordinator", "dev"):
        print(f"  - .local/roles/{rkey}-os.md: {ensure_role_os_card(project_dir, rkey, info, args.lang, preset, dry_run)}")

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
    for row in roster:
        rkey = str(row.get("role", ""))
        if rkey in ROLE_GOVERNANCE:
            print(f"  - .local/roles/{rkey}-os.md: {ensure_role_os_card(project_dir, rkey, info, args.lang, preset, False)}")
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
    print(f"  - .local/roles/{role}-os.md: {ensure_role_os_card(project_dir, role, info, args.lang, preset, dry_run)}")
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
    if ct.exists():
        ct_sz = ct.stat().st_size
        checks.append((
            "control-tower <= 15 KB",
            ct_sz <= CONTROL_TOWER_BUDGET_BYTES,
            f"{ct_sz}B" if ct_sz <= CONTROL_TOWER_BUDGET_BYTES else f"{ct_sz}B (> {CONTROL_TOWER_BUDGET_BYTES}B); archive history to .local/archive/",
        ))

    mece_overlaps, stale_plans = check_role_cards_health(project_dir)
    if (project_dir / ".local" / "roles").is_dir():
        checks.append(("no MECE domain overlap", not mece_overlaps, "ok" if not mece_overlaps else "; ".join(mece_overlaps)))
        checks.append(("role plans fresh <=14d", not stale_plans, "ok" if not stale_plans else "; ".join(stale_plans)))

    dag_inversions = check_dag_schedule_inversions(project_dir)
    if (project_dir / ".local" / "schedules" / "wave-plan.json").is_file():
        checks.append(("no DAG inversions", not dag_inversions, "ok" if not dag_inversions else "; ".join(dag_inversions)))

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


def cmd_audit_track(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Project directory does not exist: {project_dir}")

    rdir = project_dir / ".local" / "roles"
    if args.role == "all":
        if rdir.is_dir() and any(rdir.glob("*-os.md")):
            roles = [fp.stem.replace("-os", "") for fp in sorted(rdir.glob("*-os.md"))]
        else:
            roles = ["coordinator", "dev"]
    else:
        roles = [args.role]

    mece_overlaps, stale_plans = check_role_cards_health(project_dir, stale_days=args.stale_days)
    dag_inversions = check_dag_schedule_inversions(project_dir)

    tickets: list[dict] = []
    bdir = project_dir / ".local" / "bus"
    if bdir.is_dir():
        for fp in sorted(bdir.glob("*.json")):
            try:
                tickets.append(json.loads(fp.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                continue

    print(f"AgentOps OS Single-Track Deep Audit | Project: {project_dir.name} | Stale Gate: {args.stale_days}d")
    overall_ok = True
    for role in roles:
        findings: list[str] = []
        card_path = rdir / f"{role}-os.md"
        if not card_path.is_file():
            findings.append(f"missing .local/roles/{role}-os.md")
        else:
            raw = card_path.read_text(encoding="utf-8", errors="ignore")
            meta = parse_simple_frontmatter(card_path)
            if not str(meta.get("north_star") or "").strip():
                findings.append("empty north_star in role card")
            if "Kill-List" not in raw and "明确不做" not in raw:
                findings.append("missing explicit Kill-List section")
            if "Evidence" not in raw and "证据卡" not in raw:
                findings.append("missing Evidence Card rolling plan section")

        for item in mece_overlaps:
            if role in item:
                findings.append(f"MECE: {item}")
        for item in stale_plans:
            if item.startswith(f"{role}:"):
                findings.append(f"FRESHNESS: {item}")
        for item in dag_inversions:
            if f"'{role}'" in item:
                findings.append(f"DAG: {item}")

        role_open = [t for t in tickets if t.get("state") != "CLOSED" and role in {str(t.get("to", "")).lower(), str(t.get("from", "")).lower()}]
        pending_relay = [t for t in role_open if t.get("push_status") == "pending_relay"]
        if pending_relay:
            findings.append(f"HANDOFF: {len(pending_relay)} pending_relay ticket(s)")

        sig_path = project_dir / ".local" / "signals" / f"{role}.json"
        sig_note = "signal=present" if sig_path.is_file() else "signal=not-emitted-yet"

        verdict = "PASS" if not findings else "DRIFT_WARN"
        if findings:
            overall_ok = False
        print(f"  [{verdict:10s}] {role:12s} | {sig_note} | open_tickets={len(role_open)}")
        for f in findings:
            print(f"      - {f}")

        if findings and args.emit_ticket:
            bus_script = ROOT / "scripts" / "ticket_bus.py"
            if bus_script.is_file():
                body = "Coordinator 6-dimension deep audit detected drift:\n- " + "\n- ".join(findings) + "\n\nFix within 7 days and emit return receipt."
                subprocess.call([
                    sys.executable, str(bus_script), "send",
                    "--project", str(project_dir),
                    "--id", f"COURSE-CORRECTION-{role}",
                    "--from", "coordinator", "--to", role,
                    "--title", f"Course correction audit ({role})",
                    "--mode", "plan-only", "--body", body, "--no-push",
                ])

    print("\nCoordinator 6-Dimension Qualitative Rubric:")
    print("  1. Outcome vs vanity   2. Evidence cards   3. External benchmarks <=14d")
    print("  4. MECE & handoff      5. Kill discipline  6. Bottleneck alignment")
    return 0 if overall_ok else 1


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

    p_aud = sub.add_parser("audit-track", help="Run Coordinator 6-dimension single-track audit and optional drift ticket.")
    p_aud.add_argument("--project", default=".")
    p_aud.add_argument("--role", default="all", choices=["all", *ROLES.keys()])
    p_aud.add_argument("--lang", choices=["en", "zh"], default="en")
    p_aud.add_argument("--stale-days", type=int, default=ROLE_PLAN_MAX_AGE_DAYS)
    p_aud.add_argument("--emit-ticket", action="store_true", help="Emit COURSE_CORRECTION ticket into .local/bus/ on drift.")

    args = parser.parse_args()
    if args.command == "init":
        return cmd_init(args)
    if args.command == "refactor":
        return cmd_refactor(args)
    if args.command == "spawn":
        return cmd_spawn(args)
    if args.command == "audit-track":
        return cmd_audit_track(args)
    return cmd_doctor(args)


if __name__ == "__main__":
    sys.exit(main())
