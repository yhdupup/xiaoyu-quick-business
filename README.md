# 小于_快速看业务

这是一个需要手动调用的 Codex Skill，用来快速看懂一个陌生业务、细分行业或产品方向。

它不会只堆行业资料，而是优先回答几个真正影响产品判断的问题：

- 龙头公司在卖什么，官网反复宣传什么价值；
- 客户现在最愿意为什么付钱，什么价值最值钱；
- 一门业务从头到尾有哪些环节，每一步是谁在用、怎么用；
- 谁使用、谁决定购买、谁付款，为什么会续费或放弃；
- 企业怎样收费和交付，哪里最容易出问题；
- 最后用一个普通人能听懂的例子，把整个业务讲明白。

## 特点

- 只在你明确写出 `$xiaoyu-quick-business` 时启动，不会自动调用。
- 业务描述不清楚时会先反问，直到确认真正要研究的对象。
- 先看龙头产品、官网价值主张、客户案例和近期动作。
- 区分公司宣传、客观事实、分析判断和仍待验证的问题。
- 默认少而精地引用关键来源，避免为了凑数量浪费时间和 token。
- 最终尽量不用黑话，并以大白话例子收尾。

## 安装

把仓库克隆到 Codex 的用户级 Skills 目录：

```bash
git clone https://github.com/yhdupup/xiaoyu-quick-business.git ~/.codex/skills/xiaoyu-quick-business
```

重启 Codex 或开始一个新任务后，手动调用：

```text
$xiaoyu-quick-business 我想了解药代公司使用的 CRM，目的是做一款 CRM 产品。
```

如果你只写 `$xiaoyu-quick-business`，Skill 会先询问你要了解的业务、范围和目的。

## 仓库结构

```text
xiaoyu-quick-business/
├── SKILL.md                  # Skill 的总说明、启动规则和完整工作流程
├── agents/
│   └── openai.yaml          # 在 Codex 中显示的名称和简介
├── references/              # 研究方法、提问规则和输出要求
│   ├── input-clarification.md
│   ├── leader-first-research.md
│   ├── knowhow-and-failure.md
│   ├── output-modes.md
│   ├── plain-language-delivery.md
│   ├── source-and-tool-policy.md
│   ├── users-scenarios-needs.md
│   └── value-and-business-validation.md
└── scripts/
    └── validate_evidence_pack.py  # 可选的证据包检查脚本
```

## 说明

Skill 涉及现实公司、产品、新闻、价格或趋势时，需要联网核实。公开资料无法证明的内部经验会被标成推测或待验证问题，不会伪装成事实。

## 开源协议

[MIT License](LICENSE)
