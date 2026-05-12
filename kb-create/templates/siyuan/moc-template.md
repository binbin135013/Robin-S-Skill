<!-- SiYuan MOC（知识地图）模板 -->
<!-- 使用说明：MOC 页面用于聚合一个模块下的所有笔记，提供导航和学习路径 -->

**类型**：${type=moc}
**标签**：${tags={domain}, moc}
**创建时间**：${created={date}}
**更新时间**：${updated={date}}
**状态**：${status=active}

---

# {module_name} - 知识地图 (MOC)

> **模块定位**
> 本模块涵盖 **{module_description}** 的核心知识体系。
> 上级模块：(( {parent_moc_block_id} )) {parent_moc} | 同级模块：(( {sibling_moc_block_id_1} )) {sibling_moc_1}、(( {sibling_moc_block_id_2} )) {sibling_moc_2}

---

## 知识树

### 基础概念

> **入门顺序：从上到下依次阅读**
> - (( {concept_block_id_1} )) {concept_note_1} — {concept_1_description}
> - (( {concept_block_id_2} )) {concept_note_2} — {concept_2_description}
> - (( {concept_block_id_3} )) {concept_note_3} — {concept_3_description}

### 核心原理

> **深入理解**
> - (( {principle_block_id_1} )) {principle_note_1} — {principle_1_description}
> - (( {principle_block_id_2} )) {principle_note_2} — {principle_2_description}
> - (( {principle_block_id_3} )) {principle_note_3} — {principle_3_description}

### 实践应用

> **动手实践**
> - (( {practice_block_id_1} )) {practice_note_1} — {practice_1_description}
> - (( {practice_block_id_2} )) {practice_note_2} — {practice_2_description}
> - (( {practice_block_id_3} )) {practice_note_3} — {practice_3_description}

### 常见问题

> **易错点**
> - (( {faq_block_id_1} )) {faq_note_1} — {faq_1_description}
> - (( {faq_block_id_2} )) {faq_note_2} — {faq_2_description}

---

## 内容聚合

<!-- 使用 SiYuan 嵌入块动态展示子笔记内容 -->

!{{SELECT * FROM blocks WHERE type = 'd' AND ial LIKE '%type=concept%' AND box = '{notebook_id}' ORDER BY updated DESC LIMIT 5}}

---

## 学习路径

| 阶段 | 目标 | 涉及笔记 | 预计时间 |
|------|------|----------|----------|
| 入门 | 掌握基础概念 | {concept_note_1}, {concept_note_2} | {time_1} |
| 进阶 | 理解核心原理 | {principle_note_1}, {principle_note_2} | {time_2} |
| 实战 | 能独立应用 | {practice_note_1}, {practice_note_2} | {time_3} |
| 精通 | 解决复杂问题 | {faq_note_1}, {advanced_note_1} | {time_4} |

---

## 状态追踪

<!-- SQL 查询：本模块下所有笔记的状态 -->
!{{SELECT content, ial, updated FROM blocks WHERE type = 'd' AND hpath LIKE '%{module_name}%' AND ial LIKE '%_知识库%' ORDER BY updated DESC}}

---

## 变更记录

| 日期 | 变更内容 |
|------|----------|
| {date} | 初始创建 |
