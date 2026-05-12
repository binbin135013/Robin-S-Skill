<!-- SiYuan 知识库主页模板 -->
<!-- 使用说明：每个笔记本的根文档使用此模板作为入口 -->

**类型**：${type=index}
**标签**：${tags=index, _知识库}
**创建时间**：${created={date}}
**更新时间**：${updated={date}}
**状态**：${status=active}

---

# {vault_name} - 知识库主页

> **知识库概览**
> 本知识库专注于 **{vault_description}**。
> 共涵盖 {module_count} 个核心模块，{note_count}+ 篇笔记。
> 最后更新：{date}

---

## 导航表

| 模块名称 | 入口文件 | 当前焦点 |
|----------|----------|----------|
| {module_1_moc} | {module_1_entry} | {module_1_focus} |
| {module_2_moc} | {module_2_entry} | {module_2_focus} |
| {module_3_moc} | {module_3_entry} | {module_3_focus} |
| {module_4_moc} | {module_4_entry} | {module_4_focus} |
| {incubation_moc} | {incubation_entry} | 孵化区 |

---

## 快速链接

> **常用入口**
> - {daily_note_link} — 每日笔记
> - {project_index_link} — 项目索引
> - {reading_list_link} — 阅读清单
> - {glossary_link} — 术语表

---

## 最近更新

<!-- SQL 查询：最近更新的文档 -->
!{{SELECT content, updated FROM blocks WHERE type = 'd' AND box = '{notebook_id}' AND ial LIKE '%_知识库%' ORDER BY updated DESC LIMIT 10}}

---

## 知识库统计

<!-- SQL 查询：笔记数量统计 -->
!{{SELECT COUNT(*) AS "总笔记数" FROM blocks WHERE type = 'd' AND box = '{notebook_id}'}}

<!-- SQL 查询：各状态笔记数量 -->
!{{SELECT
  CASE
    WHEN ial LIKE '%status=draft%' THEN '草稿'
    WHEN ial LIKE '%status=active%' THEN '活跃'
    WHEN ial LIKE '%status=review%' THEN '审阅中'
    WHEN ial LIKE '%status=refined%' THEN '精炼'
    WHEN ial LIKE '%status=archived%' THEN '归档'
    ELSE '未标记'
  END AS "状态",
  COUNT(*) AS "数量"
FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
GROUP BY status
ORDER BY "数量" DESC}}

---

## 使用指南

> **快速开始**
> 1. 从**导航表**选择感兴趣的模块
> 2. 进入模块的 MOC 页面，按学习路径阅读
> 3. 在阅读过程中，通过块引用 `((block-id))` 跳转相关内容
> 4. 有新想法时，先写入孵化区文档，成熟后整理到正式模块

> **笔记生命周期**
> `原始想法` → `孵化区` → `整理完善` → `正式模块` → `定期回顾`

---

## 变更记录

| 日期 | 变更内容 |
|------|----------|
| {date} | 知识库初始化 |
