# Dataview 查询片段集

> [!info] 使用说明
> - 以下查询均基于 [Dataview 插件](https://github.com/blacksmithgu/obsidian-dataview)
> - DQL (Dataview Query Language) 查询直接在代码块中使用
> - DataviewJS 查询使用 `dataviewjs` 代码块
> - 请根据实际 vault 结构调整路径和标签

---

## 1. 列出文件夹内所有文件

```dataview
TABLE file.link AS "笔记", file.ctime AS "创建时间", file.mtime AS "修改时间"
FROM "{folder_path}"
SORT file.name ASC
```

### 带标签过滤

```dataview
TABLE file.link AS "笔记", status AS "状态"
FROM "{folder_path}" AND #{tag_name}
SORT file.mtime DESC
```

---

## 2. 活跃项目表格

```dataview
TABLE WITHOUT ID
  file.link AS "项目",
  status AS "状态",
  maturity AS "成熟度",
  updated AS "最近更新",
  choice(updated >= date(today) - dur(7 days), "🟢", "🔴") AS "活跃度"
FROM #project AND #_知识库
WHERE status != "archived"
SORT updated DESC
```

---

## 3. 最近更新的文件

```dataview
TABLE WITHOUT ID
  file.link AS "笔记",
  dateformat(file.mtime, "yyyy-MM-dd HH:mm") AS "更新时间",
  tags AS "标签"
FROM #_知识库
SORT file.mtime DESC
LIMIT 15
```

### 最近 7 天更新的文件

```dataview
TABLE file.link AS "笔记", dateformat(file.mtime, "MM-dd") AS "更新日期"
FROM #_知识库
WHERE file.mtime >= date(today) - dur(7 days)
SORT file.mtime DESC
```

---

## 4. 孤立文件（无入链）

```dataview
LIST WITHOUT ID file.link AS "孤立笔记", tags AS "标签"
FROM #_知识库
WHERE length(file.inlinks) = 0 AND !contains(file.folder, "_模板")
SORT file.mtime DESC
```

### 统计孤立文件数量

```dataview
TABLE WITHOUT ID
  count(rows) AS "孤立笔记数"
FROM #_知识库
WHERE length(file.inlinks) = 0
```

---

## 5. 按标签分组统计

```dataview
TABLE WITHOUT ID
  tag AS "标签",
  count(rows) AS "笔记数"
FROM #_知识库
FLATTEN file.tags AS tag
GROUP BY tag
SORT count(rows) DESC
```

### 指定标签下的笔记

```dataview
TABLE file.link AS "笔记", status AS "状态", maturity AS "成熟度"
FROM #{tag_name} AND #_知识库
SORT file.mtime DESC
```

---

## 6. 按状态分组

```dataview
TABLE WITHOUT ID
  status AS "状态",
  count(rows) AS "数量",
  choice(count(rows) > 0, "●", "○") AS "指示"
FROM #_知识库
WHERE status
GROUP BY status
SORT count(rows) DESC
```

### 草稿笔记列表

```dataview
LIST file.link AS "草稿笔记"
FROM #_知识库
WHERE status = "draft"
SORT file.mtime ASC
```

---

## 7. 任务聚合

```dataview
TASK
FROM #_知识库
WHERE !completed
GROUP BY file.link
```

### 按项目分组的未完成任务

```dataview
TASK
FROM #project AND #_知识库
WHERE !completed AND text LIKE "{keyword}"
```

### 最近完成的项目任务

```dataview
TASK
FROM #project
WHERE completed AND completion >= date(today) - dur(7 days)
SORT completion DESC
```

---

## 8. 内容成熟度分布

```dataview
TABLE WITHOUT ID
  maturity AS "成熟度",
  choice(maturity = "evergreen", "🌳", choice(maturity = "mature", "🌲", choice(maturity = "growing", "🌱", choice(maturity = "sprout", "🌰", "🫘")))) AS "阶段",
  count(rows) AS "数量"
FROM #_知识库
WHERE maturity
GROUP BY maturity
SORT count(rows) DESC
```

### 成熟度待提升的笔记

```dataview
TABLE file.link AS "笔记", maturity AS "当前成熟度", updated AS "更新日期"
FROM #_知识库
WHERE maturity = "seed" OR maturity = "sprout"
SORT file.mtime ASC
LIMIT 10
```

---

## 9. 模块统计

```dataview
TABLE WITHOUT ID
  links AS "所属模块",
  count(rows) AS "笔记数",
  length(filter(rows, (r) => r.status = "active")) AS "活跃",
  length(filter(rows, (r) => r.maturity = "mature" OR r.maturity = "evergreen")) AS "成熟"
FROM #_知识库
WHERE links
GROUP BY links
SORT count(rows) DESC
```

### 各模块最近更新时间

```dataview
TABLE WITHOUT ID
  links AS "模块",
  max(rows.file.mtime) AS "最近更新",
  count(rows) AS "笔记数"
FROM #_知识库
WHERE links
GROUP BY links
SORT max(rows.file.mtime) DESC
```

---

## 10. 跨库引用分析

```dataview
TABLE WITHOUT ID
  file.link AS "笔记",
  length(file.outlinks) AS "出链数",
  length(file.inlinks) AS "入链数",
  length(file.outlinks) + length(file.inlinks) AS "总连接数"
FROM #_知识库
SORT length(file.outlinks) + length(file.inlinks) DESC
LIMIT 15
```

### 连接最密集的笔记（枢纽节点）

```dataviewjs
dv.table(
  ["笔记", "出链", "入链", "总连接"],
  dv.pages('#_知识库')
    .sort(p => p.file.outlinks.length + p.file.inlinks.length, 'desc')
    .limit(20)
    .map(p => [
      p.file.link,
      p.file.outlinks.length,
      p.file.inlinks.length,
      p.file.outlinks.length + p.file.inlinks.length
    ])
)
```

---

## 11. 每周创作统计（DataviewJS）

```dataviewjs
const pages = dv.pages('#_知识库');
const now = dv.date('today');
const weekAgo = dv.date(today) - dur(7 days);

const createdThisWeek = pages.where(p => p.file.ctime >= weekAgo).length;
const updatedThisWeek = pages.where(p => p.file.mtime >= weekAgo).length;

dv.paragraph(`📊 **本周统计**（最近 7 天）`);
dv.paragraph(`- 新建笔记：${createdThisWeek} 篇`);
dv.paragraph(`- 更新笔记：${updatedThisWeek} 篇`);
dv.paragraph(`- 总笔记数：${pages.length} 篇`);
```

---

## 12. 按日期范围查询

```dataview
TABLE file.link AS "笔记", created AS "创建日期", status AS "状态"
FROM #_知识库
WHERE created >= date("{start_date}") AND created <= date("{end_date}")
SORT created DESC
```
