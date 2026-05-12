# SiYuan 自定义属性规范

> [!info] 使用说明
> 本规范定义了知识库中所有文档的块属性（Block Attributes / IAL）标准。
> SiYuan 使用 `{: key=value}` 语法为块设置属性。
> 属性在 SQL 查询中通过 `ial` 字段匹配。

---

## 属性定义

### type — 笔记类型

- **说明**：笔记类型，决定笔记在知识库中的角色
- **必填**：是
- **取值范围**：

| 值 | 含义 | 说明 |
|----|------|------|
| `concept` | 概念笔记 | 解释一个概念或术语 |
| `principle` | 原理笔记 | 阐述一个原理或机制 |
| `practice` | 实践笔记 | 记录实际操作或案例 |
| `faq` | 问答笔记 | 常见问题与解答 |
| `moc` | 知识地图 | 模块索引与导航页 |
| `index` | 索引页 | 知识库主页或分类索引 |
| `project` | 项目笔记 | PARA 中的项目 |
| `area` | 领域笔记 | PARA 中的领域 |
| `resource` | 资源笔记 | 参考材料 |
| `incubation` | 孵化笔记 | 未成熟的原始素材 |
| `daily` | 日记 | 每日记录 |

- **SQL 查询示例**：

```sql
SELECT * FROM blocks
WHERE type = 'd'
  AND ial LIKE '%type=concept%'
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

---

### tags — 笔记标签

- **说明**：笔记标签，用于分类和检索。第一个标签为领域标签，其余为细粒度标签
- **必填**：是
- **命名规范**：

| 类型 | 前缀 | 示例 |
|------|------|------|
| 领域标签 | 无前缀 | `frontend`, `devops` |
| 系统标签 | `_` 前缀 | `_知识库`, `_孵化` |
| 状态标签 | `-` 前缀 | `-进行中`, `-已完成` |

- **SQL 查询示例**：

```sql
SELECT * FROM blocks
WHERE type = 'd'
  AND ial LIKE '%tags=%frontend%'
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

---

### created — 创建时间

- **说明**：笔记创建日期
- **必填**：是
- **格式**：`YYYY-MM-DD`

---

### updated — 更新时间

- **说明**：笔记最后更新日期
- **必填**：是
- **格式**：`YYYY-MM-DD`

---

### status — 笔记状态

- **说明**：笔记当前状态
- **必填**：否（默认 `draft`）
- **取值范围**：

| 值 | 含义 |
|----|------|
| `draft` | 草稿：初始创建，内容不完整 |
| `active` | 活跃：内容基本完整，持续更新 |
| `review` | 审阅中：等待复核 |
| `refined` | 精炼：经过多轮迭代，质量较高 |
| `archived` | 归档：不再活跃维护 |
| `raw` | 原始：孵化区未处理素材 |

- **SQL 查询示例**：

```sql
SELECT content, updated FROM blocks
WHERE type = 'd'
  AND ial LIKE '%status=draft%'
  AND box = '{notebook_id}'
ORDER BY updated ASC
```

---

### maturity — 内容成熟度

- **说明**：内容成熟度，反映笔记的完善程度
- **必填**：否
- **取值范围**：

| 值 | 含义 | 比喻 |
|----|------|------|
| `seed` | 种子 | 仅有标题或一句话 |
| `sprout` | 发芽 | 有基本框架 |
| `growing` | 成长中 | 内容逐步丰富 |
| `mature` | 成熟 | 内容完整且有实践验证 |
| `evergreen` | 常青 | 经过多次迭代和验证 |

- **SQL 查询示例**：

```sql
SELECT
  CASE
    WHEN ial LIKE '%maturity=seed%' THEN '种子'
    WHEN ial LIKE '%maturity=sprout%' THEN '发芽'
    WHEN ial LIKE '%maturity=growing%' THEN '成长中'
    WHEN ial LIKE '%maturity=mature%' THEN '成熟'
    WHEN ial LIKE '%maturity=evergreen%' THEN '常青'
    ELSE '未标记'
  END AS "成熟度",
  COUNT(*) AS "数量"
FROM blocks
WHERE type = 'd' AND box = '{notebook_id}'
GROUP BY maturity
ORDER BY "数量" DESC
```

---

### priority — 优先级

- **说明**：笔记优先级，用于决定处理顺序
- **必填**：否
- **取值范围**：

| 值 | 含义 |
|----|------|
| `critical` | 关键：立即处理 |
| `high` | 高：近期处理 |
| `medium` | 中：计划处理 |
| `low` | 低：有空时处理 |
| `someday` | 将来：暂不处理 |

- **SQL 查询示例**：

```sql
SELECT * FROM blocks
WHERE type = 'd'
  AND ial LIKE '%priority=critical%'
  AND box = '{notebook_id}'
ORDER BY updated DESC
```

---

## 属性设置方式

### 方式一：文档属性（推荐）

在文档开头使用属性语法：

```
**类型**：${type=concept}
**标签**：${tags=frontend, react, _知识库}
**状态**：${status=active}
**成熟度**：${maturity=growing}
```

### 方式二：块属性

在任意块后添加属性标记：

```markdown
# 我的笔记标题
{: type=concept status=draft maturity=seed}
```

---

## 与 Obsidian Frontmatter 对照

| SiYuan 属性 | Obsidian 字段 | 说明 |
|-------------|---------------|------|
| `type` | `type` | 笔记类型 |
| `tags` | `tags` | 标签列表 |
| `created` | `created` | 创建日期 |
| `updated` | `updated` | 更新日期 |
| `status` | `status` | 状态 |
| `maturity` | `maturity` | 成熟度 |
| `priority` | `priority` | 优先级 |
| — | `links` | SiYuan 通过块引用替代 |
| — | `aliases` | SiYuan 通过文档命名替代 |
