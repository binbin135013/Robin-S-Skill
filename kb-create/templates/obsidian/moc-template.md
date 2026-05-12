---
type: moc
tags: [{domain}, moc]
created: {date}
updated: {date}
status: active
---

# {module_name} - 知识地图 (MOC)

> [!info] 模块定位
> 本模块涵盖 **{module_description}** 的核心知识体系。
> 上级模块：[[{parent_moc}]] | 同级模块：[[{sibling_moc_1}]]、[[{sibling_moc_2}]]

---

## 知识树

### 基础概念

> [!tip] 入门顺序：从上到下依次阅读
> - [[{concept_note_1}]] — {concept_1_description}
> - [[{concept_note_2}]] — {concept_2_description}
> - [[{concept_note_3}]] — {concept_3_description}

### 核心原理

> [!note] 深入理解
> - [[{principle_note_1}]] — {principle_1_description}
> - [[{principle_note_2}]] — {principle_2_description}
> - [[{principle_note_3}]] — {principle_3_description}

### 实践应用

> [!example] 动手实践
> - [[{practice_note_1}]] — {practice_1_description}
> - [[{practice_note_2}]] — {practice_2_description}
> - [[{practice_note_3}]] — {practice_3_description}

### 常见问题

> [!warning] 易错点
> - [[{faq_note_1}]] — {faq_1_description}
> - [[{faq_note_2}]] — {faq_2_description}

---

## 跨库链接

> [!quote] 外部资源
> - [{external_resource_1}]({url_1}) — {external_description_1}
> - [{external_resource_2}]({url_2}) — {external_description_2}

---

## 学习路径

| 阶段 | 目标 | 涉及笔记 | 预计时间 |
|------|------|----------|----------|
| 入门 | 掌握基础概念 | [[{concept_note_1}]], [[{concept_note_2}]] | {time_1} |
| 进阶 | 理解核心原理 | [[{principle_note_1}]], [[{principle_note_2}]] | {time_2} |
| 实战 | 能独立应用 | [[{practice_note_1}]], [[{practice_note_2}]] | {time_3} |
| 精通 | 解决复杂问题 | [[{faq_note_1}]], [[{advanced_note_1}]] | {time_4} |

---

## 状态追踪

```dataview
TABLE status, updated AS "最近更新"
FROM [[{module_name}]] AND #_知识库
SORT updated DESC
```

---

## 变更记录

| 日期 | 变更内容 |
|------|----------|
| {date} | 初始创建 |
