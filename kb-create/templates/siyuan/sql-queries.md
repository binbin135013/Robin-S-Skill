# SiYuan SQL 查询片段集

> [!info] 使用说明
> - 以下查询基于 SiYuan 内置 SQL 引擎
> - 在 SiYuan 中通过 **SQL 查询块** 执行（输入 `/sql` 或 `/query`）
> - `blocks` 是核心表，包含所有块数据
> - `box` 字段为笔记本 ID，可在 URL 或设置中查看
> - `hpath` 为人类可读路径，`path` 为系统路径
> - `ial` 为块的属性 JSON 字符串

---

## 1. 列出笔记本中所有文档

```sql
SELECT
  id,
  content,
  hpath AS "路径",
  updated AS "更新时间"
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
ORDER BY updated DESC
LIMIT 50
```

### 按文件夹分组统计

```sql
SELECT
  substr(hpath, 1, instr(hpath, '/') - 1) AS "文件夹",
  COUNT(*) AS "文档数"
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND hpath LIKE '%/%'
GROUP BY "文件夹"
ORDER BY "文档数" DESC
```

---

## 2. 按属性值查找文档

```sql
SELECT
  content,
  hpath,
  updated
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND ial LIKE '%type=concept%'
ORDER BY updated DESC
```

### 查找特定状态的笔记

```sql
SELECT content, hpath, updated
FROM blocks
WHERE type = 'd'
  AND ial LIKE '%status=draft%'
  AND box = '{notebook_id}'
ORDER BY updated ASC
```

### 查找高优先级笔记

```sql
SELECT content, hpath, ial
FROM blocks
WHERE type = 'd'
  AND (ial LIKE '%priority=critical%' OR ial LIKE '%priority=high%')
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

---

## 3. 查找孤立块（无反向链接）

```sql
SELECT
  b.id,
  b.content AS "内容",
  b.hpath AS "路径"
FROM blocks b
WHERE b.type = 'd'
  AND b.box = '{notebook_id}'
  AND b.id NOT IN (
    SELECT refs.block_id FROM refs
  )
ORDER BY b.updated DESC
LIMIT 20
```

### 查找无出链的文档

```sql
SELECT content, hpath, updated
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND id NOT IN (
    SELECT block_id FROM refs WHERE def_block_id IS NOT NULL
  )
ORDER BY updated DESC
```

---

## 4. 最近更新的文档

```sql
SELECT
  content,
  hpath,
  date(updated / 1000, 'unixepoch', 'localtime') AS "更新时间"
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
ORDER BY updated DESC
LIMIT 15
```

### 最近 7 天更新的文档

```sql
SELECT
  content,
  hpath,
  date(updated / 1000, 'unixepoch', 'localtime') AS "更新时间"
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND updated >= (strftime('%s', 'now', '-7 days') * 1000)
ORDER BY updated DESC
```

---

## 5. 内容统计

### 文档总数

```sql
SELECT COUNT(*) AS "文档总数" FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
```

### 块类型分布

```sql
SELECT
  type AS "块类型",
  COUNT(*) AS "数量"
FROM blocks
WHERE box = '{notebook_id}'
GROUP BY type
ORDER BY "数量" DESC
```

### 文档长度分布

```sql
SELECT
  CASE
    WHEN length(content) < 200 THEN '短 (<200字)'
    WHEN length(content) < 500 THEN '中 (200-500字)'
    WHEN length(content) < 1000 THEN '长 (500-1000字)'
    ELSE '超长 (>1000字)'
  END AS "长度区间",
  COUNT(*) AS "数量"
FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
GROUP BY "长度区间"
ORDER BY "数量" DESC
```

---

## 6. 标签相关查询

### 按标签统计

```sql
SELECT
  CASE
    WHEN ial LIKE '%tags=%' THEN
      substr(ial, instr(ial, 'tags=') + 5,
        CASE WHEN instr(substr(ial, instr(ial, 'tags=') + 5), '"') > 0
          THEN instr(substr(ial, instr(ial, 'tags=') + 5), '"') - 1
          ELSE instr(substr(ial, instr(ial, 'tags=') + 5), '\n') - 1
        END)
    ELSE '未标记'
  END AS "标签",
  COUNT(*) AS "数量"
FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
GROUP BY "标签"
ORDER BY "数量" DESC
```

### 包含特定标签的文档

```sql
SELECT content, hpath, updated
FROM blocks
WHERE type = 'd'
  AND ial LIKE '%_知识库%'
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

---

## 7. 全文搜索

### 搜索包含关键词的块

```sql
SELECT
  content,
  hpath,
  type,
  id
FROM blocks
WHERE box = '{notebook_id}'
  AND content LIKE '%{keyword}%'
  AND type IN ('d', 'p', 'h')
ORDER BY updated DESC
LIMIT 20
```

### 搜索标题包含关键词的文档

```sql
SELECT content, hpath, updated
FROM blocks
WHERE type = 'h'
  AND box = '{notebook_id}'
  AND content LIKE '%{keyword}%'
ORDER BY updated DESC
```

### 搜索代码块

```sql
SELECT
  content,
  hpath,
  length(content) AS "代码长度"
FROM blocks
WHERE type = 'code'
  AND box = '{notebook_id}'
  AND content LIKE '%{keyword}%'
ORDER BY updated DESC
```

---

## 8. 块引用分析

### 被引用最多的块

```sql
SELECT
  def_block_id AS "被引用块ID",
  COUNT(*) AS "引用次数"
FROM refs
WHERE box = '{notebook_id}'
  AND def_block_id != ''
GROUP BY def_block_id
ORDER BY "引用次数" DESC
LIMIT 20
```

### 引用最多的文档

```sql
SELECT
  d.content AS "文档标题",
  d.hpath AS "路径",
  COUNT(r.id) AS "被引用次数"
FROM refs r
JOIN blocks d ON d.id = r.def_block_id
WHERE r.box = '{notebook_id}'
  AND d.type = 'd'
GROUP BY d.id
ORDER BY "被引用次数" DESC
LIMIT 15
```

---

## 9. 属性组合过滤

### 活跃且成熟的笔记

```sql
SELECT content, hpath, updated, ial
FROM blocks
WHERE type = 'd'
  AND ial LIKE '%status=active%'
  AND ial LIKE '%maturity=mature%'
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

### 按状态和成熟度交叉统计

```sql
SELECT
  CASE
    WHEN ial LIKE '%status=draft%' THEN '草稿'
    WHEN ial LIKE '%status=active%' THEN '活跃'
    WHEN ial LIKE '%status=refined%' THEN '精炼'
    ELSE '其他'
  END AS "状态",
  CASE
    WHEN ial LIKE '%maturity=seed%' THEN '种子'
    WHEN ial LIKE '%maturity=sprout%' THEN '发芽'
    WHEN ial LIKE '%maturity=growing%' THEN '成长'
    WHEN ial LIKE '%maturity=mature%' THEN '成熟'
    WHEN ial LIKE '%maturity=evergreen%' THEN '常青'
    ELSE '未标记'
  END AS "成熟度",
  COUNT(*) AS "数量"
FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
GROUP BY "状态", "成熟度"
ORDER BY "数量" DESC
```

---

## 10. 跨笔记本查询

### 所有笔记本的文档统计

```sql
SELECT
  box AS "笔记本ID",
  COUNT(*) AS "文档数"
FROM blocks
WHERE type = 'd'
GROUP BY box
ORDER BY "文档数" DESC
```

### 跨笔记本搜索

```sql
SELECT
  b.content,
  b.hpath,
  nb.name AS "笔记本"
FROM blocks b
JOIN notebooks nb ON nb.id = b.box
WHERE b.type = 'd'
  AND b.content LIKE '%{keyword}%'
ORDER BY b.updated DESC
LIMIT 20
```

### 各笔记本最近更新

```sql
SELECT
  nb.name AS "笔记本",
  MAX(b.updated) AS "最近更新",
  COUNT(*) AS "文档数"
FROM blocks b
JOIN notebooks nb ON nb.id = b.box
WHERE b.type = 'd'
GROUP BY b.box
ORDER BY "最近更新" DESC
```

---

## 附录：SiYuan blocks 表常用字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | TEXT | 块 ID（20位字符串） |
| `parent_id` | TEXT | 父块 ID |
| `root_id` | TEXT | 根块（文档）ID |
| `box` | TEXT | 笔记本 ID |
| `path` | TEXT | 系统路径 |
| `hpath` | TEXT | 人类可读路径 |
| `content` | TEXT | 块文本内容 |
| `type` | TEXT | 块类型（d/p/h/code/table 等） |
| `created` | INTEGER | 创建时间（Unix 毫秒时间戳） |
| `updated` | INTEGER | 更新时间（Unix 毫秒时间戳） |
| `ial` | TEXT | 块属性 JSON 字符串 |
