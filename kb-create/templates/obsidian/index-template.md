---
type: index
tags: [index, _知识库]
created: {date}
updated: {date}
status: active
---

# {vault_name} - 知识库主页

> [!info] 知识库概览
> 本知识库专注于 **{vault_description}**。
> 共涵盖 {module_count} 个核心模块，{note_count}+ 篇笔记。
> 最后更新：{date}

---

## 导航表

| 模块名称 | 入口文件 | 当前焦点 |
|----------|----------|----------|
| [[{module_1_moc}]] | [[{module_1_entry}]] | {module_1_focus} |
| [[{module_2_moc}]] | [[{module_2_entry}]] | {module_2_focus} |
| [[{module_3_moc}]] | [[{module_3_entry}]] | {module_3_focus} |
| [[{module_4_moc}]] | [[{module_4_entry}]] | {module_4_focus} |
| [[{incubation_moc}]] | [[{incubation_entry}]] | 孵化区 |

---

## 快速链接

> [!tip] 常用入口
> - [[{daily_note_template}]] — 每日笔记
> - [[{project_index}]] — 项目索引
> - [[{reading_list}]] — 阅读清单
> - [[{glossary}]] — 术语表

---

## 最近更新

```dataview
TABLE WITHOUT ID
  file.link AS "笔记",
  updated AS "更新日期",
  status AS "状态"
FROM #_知识库
SORT updated DESC
LIMIT 10
```

---

## 知识库统计

```dataview
TABLE WITHOUT ID
  choice(length(file.outlinks) = 0, "孤立", "已连接") AS "链接状态",
  count(rows) AS "数量"
FROM #_知识库
GROUP BY choice(length(file.outlinks) = 0, "孤立", "已连接")
SORT count(rows) DESC
```

### 笔记成熟度分布

```dataview
TABLE WITHOUT ID
  maturity AS "成熟度",
  count(rows) AS "数量"
FROM #_知识库
WHERE maturity
GROUP BY maturity
SORT count(rows) DESC
```

---

## 使用指南

> [!abstract] 快速开始
> 1. 从**导航表**选择感兴趣的模块
> 2. 进入模块的 MOC 页面，按学习路径阅读
> 3. 在阅读过程中，通过 `[[wikilink]]` 跳转相关笔记
> 4. 有新想法时，先写入 `_孵化/` 目录，成熟后整理到正式模块

> [!example] 笔记生命周期
> `原始想法` → `_孵化/` → `整理完善` → `正式模块` → `定期回顾`

---

## 变更记录

| 日期 | 变更内容 |
|------|----------|
| {date} | 知识库初始化 |
