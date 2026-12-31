---
name: seo-geo-content-standards
description: Apply when writing, editing, auditing, illustrating, or distributing SEO/GEO content, technical blog posts, community answers, social threads, or directory submissions.
---

# SEO / GEO 与站外内容发布硬规范

## 1. 严禁虚构与硬模板化
- 没有真实一手实测数据、报错日志、抓包记录或明确工程问题不开写。
- 删掉自家产品链接后正文仍须对真实读者有独立参考价值。
- 砍掉万能痛点开头、对称三段式、空泛总结与推销腔，经去 AI 味审稿清洗，不以正则检查代替真实可读性审核。

## 2. 跨平台差异化与防风控熔断
- **严禁各渠道发一样的内容**（即便平台支持 `canonical_url`）：每平台独立选题、独立结构、独立侧重与独立封面图。
- 单篇外部技术长文自链严控 `0–2` 条；高风控社区严控频次（如每周 `<=1` 篇）。
- 一旦出现删帖、限流、禁言或拒审告警，立即熔断停止该方向全部外发，待明确解封后再恢复。

## 3. 只存草稿不擅发 & 标签页卫生
- 外部编辑器做好排版、标签与封面图后**只保存草稿（Save draft）**，未经明确指令严禁点击公开发布。
- 遇平台反自动化机制阻断时严禁绕过，备好终稿交用户在普通浏览器完成最后一步。
- 每完成一个渠道核验立即关闭本次新建临时标签页（联动 [browser-tab-cleanup.md](../browser-tab-cleanup/SKILL.md)）。

## 4. 视觉配图与平台比例对齐
- 博客长封面：`1000x420` 或 `1600x840` / `16:9`；宽幅资讯头图：`2.35:1`；竖卡：`3:4` 满画幅。
- 联动 [visual-generation-craft.md](../visual-generation-craft/SKILL.md) 与 [mobile-content-formatting.md](../mobile-content-formatting/SKILL.md)，上传前高清逐张验收。

## 5. SEO 与 GEO 双轨结构
- 唯一规范链接（`canonical`）、清晰单 H1 与语义层级、自定义摘要与结构化 Schema。
- 每个核心小节提供可独立引用的具体事实句（含测试条件、版本、日期与前后对比数据），坦诚写明限制与权衡。
- 短期促销绝不污染 SSR、`llms*.txt`、目录或开源 PR；推广链接使用纯小写短 UTM，目录/PR/Sitemap/IndexNow 保持干净规范 URL。
