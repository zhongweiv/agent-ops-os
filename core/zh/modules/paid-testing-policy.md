---
name: paid-testing-policy
description: Apply before running any paid model inference, image/video/audio API generation test, or billable verification call; prioritizes existing live logs and requires approval for minimal probes.
---

# 付费测试与现网数据优先原则

## 1. 可用性第一、按需申请、绝不浪费
- 发起任何付费调用测试前，须明确说明测试目的、涉及模型/渠道、请求数量及预估极小费用，获得授权后再执行（文本探测严格控制极小 `max_tokens` 与短提示词）。
- 未经授权严禁擅自触发付费模型推理、媒体生成或真实资金操作。

## 2. 先复用现网真实数据与官方文档
- 优先查询近 7 天真实成功结算记录与上游官方账单对账明细验证可用性与毛利。
- 已有近期真实成功证据的路由直接复用，禁止走形式重复花钱。
- 仅在以下场景申请最小化实调：
  1. 目标主路由缺少近期真实成功调用记录；
  2. 刚切换主路由需验证流量命中与正毛利；
  3. 协议参数或文档存在歧义，仅靠静态代码检查无法确认。

## 3. 测试账号与结果留痕
- 获授权后使用指定测试账号（如 `<dedicated-test-account>`）发起探测。
- 测完回查命中渠道、HTTP 状态、结算状态、正毛利、实耗金额与剩余余额，并在交付汇报中如实列出。
