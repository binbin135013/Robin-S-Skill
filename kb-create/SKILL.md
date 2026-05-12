---
name: kb-create
description: |
  通用知识库创建工具 - 从零到一构建任意领域的知识库，支持Obsidian和思源笔记双平台适配。

  ⚠️ 触发边界（重要）：
  - ✅ 启用：用户提到「建库」「创建知识库」「新建知识库」「知识管理」且未明确涉及指标/报表/KPI
  - ❌ 不启用：用户明确提到「指标库」「指标体系」「KPI」「报表拆解」→ 此时使用 obsidian-metrics-kb 系列skill
  - ❌ 不启用：用户提到「政策知识库」「法规知识库」「信创知识库」→ 此时使用 obsidian-policy-kb

  当用户提到以下场景时必须使用此skill：
  - 需要从零开始建设一个新知识库（非指标库、非政策库）
  - 需要为某个领域创建知识管理体系
  - 提到"建库"、"创建知识库"、"新建知识库"、"知识管理"且上下文不涉及指标体系
  - 需要选择Obsidian还是思源笔记作为知识库平台
  - 需要将现有笔记整理为结构化知识库

  核心功能：
  - 三种方法论选择（PARA/IMF/混合）
  - 双平台适配（Obsidian/思源笔记）
  - 从需求分析到质量验证的完整五阶段流程
  - 10个可复用设计模式

argument-hint: "<领域名称> [--platform obsidian|siyuan] [--methodology para|imf|hybrid]"
level: 7
---

# Knowledge Base Creator

## 概述

通用知识库创建工具，从零到一为任意领域构建结构化知识库。核心特色是**平台无关的方法论 + 平台特定的适配器**——同一套架构设计可输出为 Obsidian 或思源笔记格式。

本工具基于"90-百宝箱"Obsidian知识库（PARA + IMF + Evergreen Notes 混合方法论）和多领域知识库建设实践，提取出可复用的创建模式和设计模式。

**核心流程**: `需求分析 → 架构设计 → 平台适配 → 内容脚手架 → 质量验证`

> **规范预防**: 本skill负责架构设计和建库执行。建库前/建库中的规范预防（编号冲突、链接失效、内容重复等）由 `kb-methodology` 提供，建议在建库前先查阅其踩坑预防清单。

```
┌─────────────────────────────────────────────────────────────────────┐
│                  通用知识库创建流程（五阶段）                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌─────────────────────────────────────────────────────────┐      │
│   │       Phase 1: 需求分析                                   │      │
│   │  - 领域边界确定                                          │      │
│   │  - 用户画像与使用场景                                    │      │
│   │  - 平台选择（Obsidian / SiYuan）                         │      │
│   │  - 方法论推荐（PARA / IMF / 混合）                       │      │
│   └─────────────────────────────────────────────────────────┘      │
│                            ↓                                       │
│   ┌─────────────────────────────────────────────────────────┐      │
│   │       Phase 2: 架构设计                                   │      │
│   │  - 目录结构规划                                          │      │
│   │  - 编号体系设计                                          │      │
│   │  - 链接策略制定                                          │      │
│   │  - 标签/属性体系                                         │      │
│   └─────────────────────────────────────────────────────────┘      │
│                            ↓                                       │
│   ┌─────────────────────────────────────────────────────────┐      │
│   │       Phase 3: 平台适配                                   │      │
│   │  - Obsidian: wikilinks/Dataview/Canvas/frontmatter      │      │
│   │  - SiYuan: 块引用/属性/SQL查询/API                      │      │
│   │  - 生成平台特定配置和模板                                 │      │
│   └─────────────────────────────────────────────────────────┘      │
│                            ↓                                       │
│   ┌─────────────────────────────────────────────────────────┐      │
│   │       Phase 4: 内容脚手架                                 │      │
│   │  - 模板文件生成                                          │      │
│   │  - MOC内容地图创建                                       │      │
│   │  - 索引入口页                                            │      │
│   │  - 孵化区域搭建                                          │      │
│   └─────────────────────────────────────────────────────────┘      │
│                            ↓                                       │
│   ┌─────────────────────────────────────────────────────────┐      │
│   │       Phase 5: 质量验证                                   │      │
│   │  - 结构完整性检查                                        │      │
│   │  - 链接有效性验证                                        │      │
│   │  - 内容最低标准检查                                      │      │
│   │  - 健康度评分                                            │      │
│   └─────────────────────────────────────────────────────────┘      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## 使用时机

### 何时使用本 Skill

- 从零开始创建任意领域的知识库（学习笔记、项目管理、技术研究、读书笔记等）
- 需要选择 Obsidian 或思源笔记作为知识库平台
- 需要将分散的笔记整理为结构化知识体系
- 需要为团队/个人建立可维护的知识管理方案

### 何时使用其他 KB Skills

| 场景 | 使用 Skill | 说明 |
|------|-----------|------|
| 建库前的规范预防 | `kb-methodology` | 踩坑清单、质量标准、维护流程 |
| 建库后的内容深化 | `kb-deepen` | 诊断薄弱环节、批量充实、健康度评分 |
| 指标体系专用库 | `obsidian-metrics-kb` | 从 xlsx/csv 构建八层指标库 |
| 政策合规专用库 | `obsidian-policy-kb` | 铁律溯源的政策知识库 |
| 指标库质量审查 | `obsidian-metrics-kb-audit` | 三通道并行深度审查 |
| **从零创建通用知识库** | **`kb-create`（本skill）** | **通用创建，双平台适配** |

---

## 与指标知识库 Skill 的区别

| 维度 | kb-create（本skill） | obsidian-metrics-kb |
|------|---------------------|---------------------|
| 定位 | 通用知识库创建 | 指标体系专用 |
| 输入 | 领域名称 + 用户需求 | xlsx/csv/md 数据文档 |
| 输出 | 通用知识库骨架 | 八层指标知识库 |
| 平台 | Obsidian + SiYuan | 仅 Obsidian |
| 方法论 | PARA/IMF/混合 三选一 | 固定八层架构 |
| 适用领域 | 任意领域 | 数据治理、指标管理 |
| 链接策略 | 平台特定适配 | 固定 wikilink |
| 编号体系 | 灵活设计 | 八位精细编码 |
| 深度 | 骨架+模板+MOC | 完整实体文件 |

---

## Phase 1: 需求分析

### 1.1 领域边界确定

与用户确认以下关键问题：

| 问题 | 目的 | 输出 |
|------|------|------|
| 知识库服务的核心领域是什么？ | 确定知识范围 | 领域名称和边界描述 |
| 目标用户是谁？ | 决定内容深度 | 用户画像（个人/团队/组织） |
| 主要使用场景？ | 决定结构重点 | 3-5个核心场景 |
| 已有知识资产？ | 决定迁移策略 | 现有文件清单 |
| 预期规模？ | 决定编号粒度 | 模块数量预估 |

### 1.2 方法论推荐

根据领域特征推荐方法论：

| 领域特征 | 推荐方法论 | 理由 |
|----------|-----------|------|
| 项目驱动、任务导向 | PARA | 行动力递减分类，优先可操作性 |
| 知识密集、探索性强 | IMF | 导航层+流体框架，适合渐进式知识积累 |
| 既要做项目又要积累知识 | 混合（PARA+IMF） | 兼顾行动与沉淀 |
| 团队协作、规范化要求高 | PARA | 结构清晰，易于分工 |
| 研究、学习、创意工作 | IMF | 灵活关联，支持知识演化 |

**推荐逻辑**：
```
是否有明确的「项目」概念？
├── 是 → 用户是否同时需要知识积累？
│   ├── 是 → 混合（PARA + IMF）
│   └── 否 → PARA
└── 否 → 用户是否需要高度灵活的结构？
    ├── 是 → IMF
    └── 否 → 混合（默认推荐）
```

### 1.3 三种方法论对比

#### PARA（行动力递减分类）

```
知识库/
├── 0-Projects/        # 当前活跃项目（有明确目标和截止日期）
├── 1-Areas/           # 责任领域（需持续维护的方面）
├── 2-Resources/       # 资源参考（感兴趣的主题和参考材料）
└── 3-Archive/         # 归档（已完成或不再活跃的内容）
```

**适用场景**：项目管理、工作流驱动、有明确交付物的场景

#### IMF（Index + MOC + Fluid Frameworks）

```
知识库/
├── 00-Index/          # 索引入口（首页、快速导航）
├── 10-MOC/            # 内容地图（按主题/领域的导航页）
├── 20-Atlas/          # 知识图谱（概念关系图、Canvas）
├── 30-Source/         # 原始素材（文献、笔记、摘录）
├── 40-Fleeting/       # 临时笔记（快速捕获的想法）
└── 50-Permanent/      # 永久笔记（经过加工的知识原子）
```

**适用场景**：学术研究、知识探索、创意工作、渐进式知识积累

#### 混合（PARA 结构 + IMF 导航层）

```
知识库/
├── 00-Index/          # [IMF] 索引入口 + MOC导航
├── 0-Projects/        # [PARA] 活跃项目
├── 1-Areas/           # [PARA] 责任领域
│   └── {领域}/MOC.md  # [IMF] 每个领域内嵌MOC
├── 2-Resources/       # [PARA] 资源参考
│   └── {主题}/MOC.md  # [IMF] 每个主题内嵌MOC
├── 3-Archive/         # [PARA] 归档
└── _Templates/        # 模板区域
```

**适用场景**：大多数个人知识管理场景，兼顾行动与知识沉淀

### 1.4 平台选择决策

详见下方「平台对比与选择指南」章节。快速决策参考：

| 优先考虑 | 选择 |
|----------|------|
| 双向链接 + 图谱可视化 | Obsidian |
| 块级引用 + 数据库查询 | SiYuan |
| 社区生态 + 插件丰富 | Obsidian |
| 所见即所得 + 中文友好 | SiYuan |
| 离线优先 + 本地文件 | 两者均可 |
| API 集成 + 自动化 | SiYuan（内置API） |
| 团队协作 + 权限管理 | SiYuan（内置服务端） |

---

## Phase 2: 架构设计

> **规范约束**: 架构设计过程中应遵守 `kb-methodology` 定义的规范分级（强制/推荐/可选），特别是编号唯一性和链接策略的强制规范。

### 2.1 目录结构模板

#### PARA 目录结构

```
{知识库名}/
├── 00-Home.md                    # 首页（总入口）
├── 0-Projects/                   # 活跃项目
│   ├── MOC.md                    # 项目总览
│   ├── {项目A}/
│   │   ├── README.md             # 项目说明
│   │   ├── {笔记1}.md
│   │   └── {笔记2}.md
│   └── {项目B}/
├── 1-Areas/                      # 责任领域
│   ├── MOC.md                    # 领域总览
│   ├── {领域A}/
│   │   ├── MOC.md                # 领域内MOC
│   │   ├── {主题文件}.md
│   │   └── {主题文件}.md
│   └── {领域B}/
├── 2-Resources/                  # 资源参考
│   ├── MOC.md                    # 资源总览
│   ├── {资源分类A}/
│   └── {资源分类B}/
├── 3-Archive/                    # 归档
│   └── {按年份或项目归档}/
├── _Templates/                   # 模板
│   ├── 项目模板.md
│   ├── 领域MOC模板.md
│   ├── 资源笔记模板.md
│   └── 每日笔记模板.md
├── _Incubator/                   # 孵化区（未分类想法）
└── _Assets/                      # 附件资源
```

#### IMF 目录结构

```
{知识库名}/
├── 00-Index/
│   ├── Home.md                   # 首页
│   ├── Dashboard.md              # 仪表盘
│   └── Recent.md                 # 最近更新
├── 10-MOC/
│   ├── {领域A}-MOC.md            # 领域内容地图
│   ├── {领域B}-MOC.md
│   └── 全景MOC.md                # 全局内容地图
├── 20-Atlas/
│   ├── 概念图谱.md               # 概念关系图
│   └── 知识体系.canvas           # 可视化知识图谱
├── 30-Source/
│   ├── {来源A}/                  # 原始素材按来源分
│   └── {来源B}/
├── 40-Fleeting/                  # 临时笔记（定期清理）
├── 50-Permanent/                 # 永久笔记（知识原子）
│   ├── {概念A}.md
│   ├── {概念B}.md
│   └── {概念C}.md
├── 60-Project/                   # 项目（从Fleeting升级）
├── _Templates/
├── _Incubator/
└── _Assets/
```

#### 混合目录结构

```
{知识库名}/
├── 00-Index/
│   ├── Home.md                   # 首页总入口
│   ├── 快速导航.md               # 常用链接速查
│   └── 全景MOC.md                # 全局内容地图
├── 0-Projects/                   # [PARA] 活跃项目
│   ├── MOC.md
│   └── {项目}/
├── 1-Areas/                      # [PARA] 责任领域
│   ├── MOC.md
│   └── {领域}/
│       ├── MOC.md                # [IMF] 领域内MOC
│       ├── {主题笔记}.md
│       └── {永久笔记}.md
├── 2-Resources/                  # [PARA] 参考资源
│   ├── MOC.md
│   └── {资源分类}/
├── 3-Archive/                    # [PARA] 归档
├── _Templates/                   # 模板
├── _Incubator/                   # [IMF] 孵化区
├── _Daily/                       # 每日/每周笔记
└── _Assets/                      # 附件
```

### 2.2 编号体系设计

根据规模选择编号粒度：

| 规模 | 模块数 | 编号方案 | 示例 |
|------|--------|----------|------|
| 小型 | ≤10 | 一级编号 `0-9` | `0-Projects`, `1-Areas` |
| 中型 | 10-30 | 两位编号 `00-99` | `00-Index`, `10-核心概念`, `20-实践方法` |
| 大型 | 30+ | 四位编号 `0000-9999` | `0000-首页`, `1000-基础`, `1010-概念` |

**编号预留原则**：
- [强制] 每个编号唯一
- [推荐] 同级编号预留间隔（如 00, 10, 20 而非 00, 01, 02）
- [推荐] 使用 00 作为入口/索引

### 2.3 链接策略

| 平台 | 链接语法 | 适用场景 |
|------|----------|----------|
| Obsidian | `[[文件名\|显示名]]` | 双向链接，图谱可视化 |
| SiYuan | `((block-id))` | 块级引用，精确到段落 |
| 通用 | `[显示名](URL)` | 外部链接 |

**链接原则**：
- 优先使用平台原生链接语法
- 链接目标必须存在（无死链）
- 重要概念在首次出现时建立链接
- MOC 页面作为链接枢纽，集中管理主题链接

### 2.4 标签/属性体系

#### Obsidian 标签方案（frontmatter YAML）

```yaml
---
type: area|project|resource|moc|permanent|fleeting|daily
tags:
  - 领域/{具体领域}
  - 类型/{具体类型}
status: 草稿|进行中|已完成|归档
created: 2026-04-08
updated: 2026-04-08
---
```

#### SiYuan 属性方案（文档属性）

```
属性名: type → area/project/resource/moc/permanent/fleeting/daily
属性名: status → 草稿/进行中/已完成/归档
属性名: domain → {具体领域}
自定义属性: priority → 高/中/低
```

---

## Phase 3: 平台适配

### 3.1 Obsidian 适配

#### 目录结构配置

```
{知识库名}/
├── .obsidian/
│   ├── app.json                 # 基础配置
│   ├── appearance.json          # 外观配置
│   ├── community-plugins.json   # 社区插件列表
│   ├── templates/               # Templater模板目录
│   └── snippets/                # CSS代码片段
├── {Phase 2 规划的目录结构}
└── ...
```

#### 推荐插件与配置

| 插件 | 用途 | 必要性 |
|------|------|--------|
| Templater | 模板变量、自动化创建 | 必须 |
| Dataview | 动态查询、仪表盘 | 必须 |
| Calendar | 日记日历视图 | 推荐 |
| Obsidian Git | 版本控制自动同步 | 推荐 |
| Homepage | 首页快速导航 | 推荐 |
| Canvas（内置） | 知识图谱可视化 | 推荐 |
| Tag Wrangler | 标签管理 | 可选 |
| Periodic Notes | 周期性笔记 | 可选 |

#### app.json 配置示例

```json
{
  "attachmentFolderPath": "_Assets",
  "newFileLocation": "current",
  "useMarkdownLinks": false,
  "showUnsupportedFiles": true,
  "strictLineBreaks": true,
  "readableLineLength": true
}
```

#### Dataview 查询模板

**首页仪表盘**：
```dataview
TABLE status, updated
FROM "0-Projects"
WHERE status = "进行中"
SORT updated DESC
```

**最近更新**：
```dataview
LIST
FROM ""
SORT updated DESC
LIMIT 10
```

**领域内待办**：
```dataview
TASK
FROM "1-Areas/{领域名}"
WHERE !completed
SORT created DESC
```

#### Canvas 知识图谱模板

```json
{
  "nodes": [
    {
      "id": "center",
      "type": "text",
      "x": 0, "y": 0,
      "width": 400, "height": 200,
      "text": "# {知识库名}\n> {一句话描述}"
    }
  ],
  "edges": []
}
```

**Canvas使用原则**：
- 中心节点放首页或核心概念
- 四周分布主要领域/模块
- 用 group 类型组织相关节点
- 边（edge）标注关系类型（包含/引用/依赖）

#### Frontmatter 模板

```yaml
---
title: {标题}
type: {area|project|resource|moc|permanent|fleeting|daily}
tags:
  - 领域/{领域}
  - 类型/{类型}
status: {草稿|进行中|已完成|归档}
created: {{date:YYYY-MM-DD}}
updated: {{date:YYYY-MM-DD}}
links:
  - "[[{关联文件}]]"
aliases:
  - {别名1}
  - {别名2}
---
```

#### Templater 模板示例

**领域笔记模板**：
```markdown
---
title: "{{title}}"
type: area
tags:
  - 领域/{{title}}
status: 草稿
created: {{date:YYYY-MM-DD}}
updated: {{date:YYYY-MM-DD}}
---

# {{title}}

> 一句话概述这个领域关注什么。

---

## 核心概念

-

## 关键问题

-

## 相关资源

-

## 关联笔记

-

---

> [!cite]- 知识来源
> - 来源1
> - 来源2
```

### 3.2 SiYuan（思源笔记）适配

#### 数据目录结构

```
siyuan-data/
├── data/
│   ├── {notebook_id}/            # 笔记本（对应一个知识库）
│   │   ├── .siyuan/              # 笔记本元数据
│   │   ├── {文档ID}.sy           # 文档文件（JSON格式）
│   │   ├── assets/               # 附件资源
│   │   └── ...
│   └── storage/                  # 全局配置
└── conf/                         # SiYuan 配置
```

#### 块引用与嵌入

```markdown
<!-- 块引用：精确引用某个段落 -->
((block-id))

<!-- 块嵌入：将另一个块的内容嵌入当前文档 -->
!((block-id))

<!-- 文档引用 -->
((doc-block-id))

<!-- 文档嵌入 -->
!((doc-block-id))
```

**使用场景**：
- `((id))` — 在笔记中引用某个概念的定义段落
- `!((id))` — 在 MOC 中嵌入某个笔记的摘要部分
- 文档级引用 — 在首页嵌入各领域的最新动态

#### 文档属性设置

通过 SiYuan API 设置文档属性：

```json
{
  "spec": "1",
  "type": "NodeDocument",
  "properties": {
    "title": "{文档标题}",
    "custom-type": "area",
    "custom-status": "进行中",
    "custom-domain": "{领域}",
    "custom-tags": "标签1,标签2",
    "updated": "20260408"
  },
  "children": []
}
```

#### SQL 查询模板

**查询活跃项目**：
```sql
SELECT *
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND content LIKE '%进行中%'
ORDER BY updated DESC
```

**查询特定标签的笔记**：
```sql
SELECT *
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
  AND markdown LIKE '%custom-tags%领域/{具体领域}%'
ORDER BY created DESC
```

**查询最近更新**：
```sql
SELECT id, content, updated
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
ORDER BY updated DESC
LIMIT 10
```

**查询某个领域的所有笔记**：
```sql
SELECT b.id, b.content, b.updated
FROM blocks b
JOIN attributes a ON b.id = a.block_id
WHERE b.type = 'd'
  AND a.name = 'custom-domain'
  AND a.value = '{领域名}'
ORDER BY b.updated DESC
```

#### SiYuan API 接口

| 接口 | 方法 | 用途 |
|------|------|------|
| `/api/filetree/createDocWithMd` | POST | 创建文档 |
| `/api/block/updateBlock` | POST | 更新块内容 |
| `/api/attr/setBlockAttrs` | POST | 设置块属性 |
| `/api/query/sql` | POST | SQL查询 |
| `/api/block/getBlockKramdown` | POST | 获取块内容 |
| `/api/filetree/listDocsByPath` | POST | 列出文档 |
| `/api/ref/getBacklink` | POST | 获取反向链接 |

**API 调用示例**：

```bash
# 创建文档
curl -X POST http://127.0.0.1:6806/api/filetree/createDocWithMd \
  -H "Content-Type: application/json" \
  -d '{"notebook":"{notebook_id}","path":"/","markdown":"# 文档标题\n内容","title":"文档标题"}'

# 设置文档属性
curl -X POST http://127.0.0.1:6806/api/attr/setBlockAttrs \
  -H "Content-Type: application/json" \
  -d '{"id":"{block_id}","attrs":{"custom-type":"area","custom-status":"进行中"}}'
```

#### SiYuan ↔ Obsidian 互操作

**Obsidian → SiYuan 导入**：
1. 使用 SiYuan 内置「导入 Markdown」功能
2. `[[wikilink]]` 自动转换为 SiYuan 内部引用
3. frontmatter YAML 转换为文档属性
4. 附件迁移至 `assets/` 目录

**SiYuan → Obsidian 导出**：
1. 使用 SiYuan「导出 Markdown」功能
2. `((block-id))` 转换为 `{{block-id}}` 占位符，需手动替换
3. 文档属性转换回 frontmatter YAML
4. SQL 查询需替换为 Dataview 查询

**互操作注意事项**：

| 特性 | Obsidian 格式 | SiYuan 格式 | 转换策略 |
|------|--------------|-------------|----------|
| 链接 | `[[file\|alias]]` | `((block-id))` | 导入时自动转换 |
| 标签 | `#tag` / frontmatter | 块属性 | frontmatter ↔ 属性 |
| 查询 | Dataview DQL | SQL | 需手动重写 |
| 模板 | Templater | SiYuan模板 | 需手动重写 |
| Canvas | `.canvas` JSON | SiYuan 无等价物 | 转换为文档链接 |
| 嵌入 | `![[file]]` | `!((id))` | 导入时自动转换 |

---

## Phase 4: 内容脚手架

### 4.1 模板文件生成

根据方法论和平台生成模板文件：

#### Obsidian 模板（存放于 `_Templates/`）

| 模板文件 | 用途 | 核心字段 |
|----------|------|----------|
| `项目模板.md` | 新项目启动 | title/type/tags/status/deadline/目标/关键节点 |
| `领域MOC模板.md` | 领域内容地图 | title/type/tags/核心概念/子主题/资源链接 |
| `资源笔记模板.md` | 参考资源记录 | title/type/source/摘要/关键要点/应用场景 |
| `永久笔记模板.md` | 知识原子 | title/type/tags/核心观点/论据/关联笔记 |
| `每日笔记模板.md` | 日记/日志 | date/今日重点/捕获/反思 |
| `孵化笔记模板.md` | 未分类想法 | title/created/想法内容/可能关联 |

#### SiYuan 模板（通过 API 创建）

| 模板 | 用途 | 属性 |
|------|------|------|
| 项目模板 | 新项目 | type:project, status:进行中 |
| 领域MOC模板 | 导航页 | type:moc, domain:{领域} |
| 永久笔记模板 | 知识原子 | type:permanent |
| 每日笔记模板 | 日记 | type:daily |

### 4.2 MOC 内容地图创建

MOC（Map of Content）是知识库的导航枢纽，每个重要领域/主题创建一个 MOC 页面。

**MOC 模板结构**：

```markdown
# {领域/主题} 内容地图

> 本地图汇聚{领域}相关的所有笔记，按层次和关联组织。

---

## 核心概念

| 概念 | 笔记 | 说明 |
|------|------|------|
| {概念1} | [[{笔记文件}\|显示名]] | {一句话说明} |
| {概念2} | [[{笔记文件}\|显示名]] | {一句话说明} |

## 学习路径

```mermaid
graph LR
    基础 --> 进阶 --> 高级
```

1. 入门：[[{入门笔记}]]
2. 进阶：[[{进阶笔记}]]
3. 实践：[[{实践笔记}]]

## 子主题

### {子主题A}
- [[{笔记1}]]
- [[{笔记2}]]

### {子主题B}
- [[{笔记1}]]
- [[{笔记2}]]

## 待探索

- [ ] {待探索主题1}
- [ ] {待探索主题2}

## 相关领域

- [[{其他领域}-MOC|{其他领域名称}]]
```

**SiYuan MOC 模板**：

```markdown
# {领域/主题} 内容地图

> 本地图汇聚{领域}相关的所有笔记。

## 核心概念

| 概念 | 笔记 | 说明 |
|------|------|------|
| {概念1} | (({block-id})) | {说明} |

## 子主题

### {子主题A}
- (({block-id}))
- (({block-id}))

## 待探索

- [ ] {待探索主题}

## 相关领域

- (({block-id}))
```

### 4.3 索引入口页

首页是知识库的入口，必须包含导航到所有主要区域的链接。

**Obsidian 首页模板**：

```markdown
---
title: 首页
type: index
updated: {{date:YYYY-MM-DD}}
---

# {知识库名}

> {一句话描述知识库的目的和范围}

---

## 快速导航

| 区域 | 说明 | 链接 |
|------|------|------|
| 活跃项目 | 当前进行中的项目 | [[0-Projects/MOC\|项目管理]] |
| 责任领域 | 持续关注的领域 | [[1-Areas/MOC\|领域总览]] |
| 资源参考 | 按主题分类的参考资料 | [[2-Resources/MOC\|资源库]] |
| 孵化区 | 未分类的想法和笔记 | [[_Incubator/MOC\|孵化区]] |
| 模板库 | 文档创建模板 | [[_Templates/|模板]] |

## 活跃项目

```dataview
TABLE status AS "状态", updated AS "更新"
FROM "0-Projects"
WHERE status = "进行中"
SORT updated DESC
```

## 最近更新

```dataview
LIST
FROM ""
SORT updated DESC
LIMIT 10
```

## 全局内容地图

- [[全景MOC|知识体系全景图]]

---

## 知识库信息

| 属性 | 值 |
|------|-----|
| 创建日期 | {创建日期} |
| 方法论 | {PARA/IMF/混合} |
| 平台 | Obsidian |
| 版本 | v1.0 |
```

**SiYuan 首页模板**：

```markdown
# {知识库名}

> {一句话描述}

## 快速导航

| 区域 | 说明 |
|------|------|
| 活跃项目 | (({project-moc-id})) |
| 责任领域 | (({areas-moc-id})) |
| 资源参考 | (({resources-moc-id})) |
| 孵化区 | (({incubator-id})) |

## 最近更新

{{SELECT id, content FROM blocks WHERE type='d' AND box='{notebook_id}' ORDER BY updated DESC LIMIT 10}}

## 知识库信息

| 属性 | 值 |
|------|-----|
| 创建日期 | {创建日期} |
| 方法论 | {PARA/IMF/混合} |
| 平台 | SiYuan |
| 版本 | v1.0 |
```

### 4.4 孵化区域搭建

孵化区用于临时存放未分类的想法和笔记，定期整理到正式区域。

```markdown
---
title: 孵化区
type: index
---

# 孵化区

> 未分类的想法和笔记暂存于此。定期回顾，将有价值的笔记移入正式区域。

---

## 待整理笔记

```dataview
LIST
FROM "_Incubator"
WHERE type != "index"
SORT created DESC
```

## 整理规则

1. 每周回顾一次孵化区
2. 成熟的笔记移入对应领域
3. 过期的想法直接删除
4. 移动后在孵化区留下重定向链接
```

---

## Phase 5: 质量验证

> **完整检查清单**: 本阶段的检查项是核心必查项。`kb-methodology` 提供了更完整的发布前必查清单和定期检查清单，建议对照使用。

### 5.1 结构完整性检查

| 检查项 | 标准 | 验证方法 |
|--------|------|----------|
| 目录结构完整 | 所有规划的目录已创建 | `ls` 检查 |
| 首页存在 | `Home.md` 或首页文档已创建 | 文件存在性检查 |
| MOC覆盖 | 每个主要领域有 MOC 页面 | 目录遍历 |
| 模板就绪 | 所有模板文件已创建 | 模板目录检查 |
| 编号唯一 | 无重复编号 | 编号去重检查 |

**Obsidian 验证脚本**：

```bash
#!/bin/bash
# 结构完整性检查
echo "=== 目录结构检查 ==="
for dir in "0-Projects" "1-Areas" "2-Resources" "3-Archive" "_Templates" "_Incubator" "_Assets"; do
  if [ -d "$dir" ]; then
    echo "[OK] $dir"
  else
    echo "[MISSING] $dir"
  fi
done

echo ""
echo "=== 首页检查 ==="
[ -f "00-Index/Home.md" ] && echo "[OK] Home.md" || echo "[MISSING] Home.md"

echo ""
echo "=== MOC覆盖检查 ==="
for dir in 0-Projects 1-Areas 2-Resources; do
  if [ -f "$dir/MOC.md" ]; then
    echo "[OK] $dir/MOC.md"
  else
    echo "[MISSING] $dir/MOC.md"
  fi
done

echo ""
echo "=== 编号唯一性检查 ==="
find . -maxdepth 1 -type d -name "[0-9]*" | sed 's|./||' | cut -d'-' -f1 | sort | uniq -d
```

### 5.2 链接有效性验证

**Obsidian 链接检查**：

```bash
# 检查所有wikilink是否指向存在的文件
grep -roh '\[\[.*\]\]' --include="*.md" . | \
  sed 's/\[\[//;s/\]\]//' | sort -u | while read link; do
    path=$(echo "$link" | sed 's/|.*//')
    if [ ! -f "$path.md" ] && [ ! -f "$path.canvas" ] && [ ! -f "$path" ]; then
      echo "BROKEN: $path"
    fi
  done
```

**SiYuan 链接检查**（通过 API）：

```bash
# 通过API检查块引用有效性
curl -s -X POST http://127.0.0.1:6806/api/ref/getBacklink \
  -H "Content-Type: application/json" \
  -d '{"id":"{doc_id}","beforeLen":0}' | python3 -c "
import json, sys
data = json.load(sys.stdin)
for item in data.get('data', {}).get('backlinks', []):
    print(f'Link from: {item[\"block\"][\"content\"][:50]}')
"
```

### 5.3 内容最低标准

| 文件类型 | 最低行数 | 必须包含 |
|----------|----------|----------|
| 首页 | ≥30行 | 导航链接、知识库信息 |
| MOC页面 | ≥20行 | 领域概述、笔记链接列表 |
| 模板文件 | ≥15行 | frontmatter、基本结构 |
| 领域笔记 | ≥30行 | frontmatter、核心内容、关联链接 |
| 孵化笔记 | ≥5行 | 创建日期、基本内容 |

### 5.4 健康度评分

| 维度 | 权重 | 满分标准 |
|------|------|----------|
| 结构完整度 | 30% | 所有规划目录和入口页已创建 |
| 链接有效度 | 25% | 无死链，MOC链接覆盖所有领域 |
| 模板可用度 | 20% | 模板包含完整frontmatter和结构 |
| 内容种子度 | 15% | 每个领域有≥1篇种子笔记 |
| 配置完善度 | 10% | 平台特定配置（插件/属性/查询）已完成 |

**评分公式**：`总分 = 结构30 + 链接25 + 模板20 + 种子15 + 配置10`

---

## 设计模式库

从"90-百宝箱"等多领域知识库实践中提炼的10个可复用设计模式：

### 模式1: MOC内容地图

**问题**：领域内笔记越来越多，找不到东西。
**方案**：每个领域创建一个 MOC 页面，作为该领域的导航中心。

```markdown
# {领域} MOC

> 导航说明

## 按主题
| 主题 | 笔记 |
|------|------|

## 按难度
- 入门 → 进阶 → 高级

## 按状态
- 草稿 / 进行中 / 已完成
```

**适用场景**：任何超过10篇笔记的领域

### 模式2: 面包屑回链

**问题**：深层笔记不知道属于哪个上级主题。
**方案**：在笔记顶部添加面包屑导航路径。

```markdown
---
title: {标题}
breadcrumb: "[[首页]] > [[{领域}-MOC|{领域}]] > [[{子主题}]] > {本页}"
---

# {标题}

> 路径：[[首页]] > [[{领域}-MOC|{领域}]] > [[{子主题}]] > **{本页}**
```

**SiYuan 版本**：在文档属性中添加 `custom-breadcrumb` 属性。

**适用场景**：层次较深的知识体系（3层以上）

### 模式3: 孵化-锻造流程

**问题**：新想法不知道该放哪里，导致知识库混乱。
**方案**：建立孵化区 → 锻造区 → 正式区域的渐进式流程。

```
捕获灵感 → _Incubator/孵化区（临时存放）
    ↓ 每周回顾
整理加工 → _Forge/锻造区（半成品笔记）
    ↓ 质量达标
发布入库 → 1-Areas/{领域}/（正式笔记）
```

**操作规则**：
- 孵化区笔记最多保留30天
- 锻造区笔记需补充至少3个关联链接
- 达到正式标准的笔记移入对应领域

**适用场景**：知识密集型工作，持续有新想法涌入

### 模式4: 嵌入聚合行动总览

**问题**：需要在首页看到所有活跃内容，但不想手动维护。
**方案**：使用平台动态查询能力，自动聚合。

**Obsidian (Dataview)**：
```dataview
TABLE status, type, updated
FROM ""
WHERE status = "进行中"
SORT updated DESC
```

**SiYuan (SQL嵌入)**：
```sql
SELECT id, content, updated
FROM blocks
WHERE type = 'd'
  AND box = '{notebook_id}'
ORDER BY updated DESC
LIMIT 20
```

**适用场景**：需要仪表盘式的全局视图

### 模式5: 状态标签机

**问题**：笔记状态混乱，不知道哪些需要继续完善。
**方案**：用有限的状态标签标记每篇笔记。

| 状态 | 含义 | 颜色标记 |
|------|------|----------|
| 种子 | 刚创建，只有框架 | 待完善 |
| 成长 | 内容充实中 | 进行中 |
| 成熟 | 内容完整，可供引用 | 已完成 |
| 休眠 | 不再活跃但保留 | 归档 |

**frontmatter 实现**：
```yaml
status: 种子|成长|成熟|休眠
```

**SiYuan 属性实现**：
```
custom-status: 种子|成长|成熟|休眠
```

**适用场景**：需要跟踪笔记生命周期

### 模式6: 编号前缀快速访问

**问题**：文件名太长，快速跳转不方便。
**方案**：为常用区域分配短编号，通过编号快速定位。

| 编号 | 区域 | 快速跳转 |
|------|------|----------|
| `00` | 首页 | `[[00-Index/Home\|首页]]` |
| `0P` | 项目 | `[[0-Projects/MOC\|项目]]` |
| `1A` | 领域 | `[[1-Areas/MOC\|领域]]` |
| `2R` | 资源 | `[[2-Resources/MOC\|资源]]` |
| `_T` | 模板 | `[[_Templates/\|模板]]` |

**适用场景**：大型知识库，需要频繁在区域间跳转

### 模式7: 行动力递减分类

**问题**：所有笔记混在一起，分不清哪些要"做"、哪些要"查"。
**方案**：按行动力从高到低组织内容。

```
高行动力（必须做）
├── 项目 → 有明确目标和截止日期
└── 任务 → 属于某个项目的具体行动

中行动力（应该做）
├── 领域 → 需要持续关注的责任区域
└── 习惯 → 需要定期执行的例行事项

低行动力（可以看）
├── 资源 → 感兴趣的参考材料
└── 灵感 → 可能有用但尚未成形的想法
```

**适用场景**：PARA 方法论的核心组织原则

### 模式8: MOC四视图法

**问题**：单一视角的MOC无法满足不同使用场景。
**方案**：为每个重要领域提供4个维度的视图。

```markdown
# {领域} MOC

## 按结构（树形）
- 总论
  - 子主题A
    - 具体笔记
  - 子主题B

## 按时间线（进度）
- 入门 → 基础 → 进阶 → 高级

## 按关联度（网络）
- 核心概念群 → 周边概念 → 跨领域关联

## 按状态（看板）
- 种子 | 成长 | 成熟 | 休眠
```

**适用场景**：复杂领域的 MOC 页面，用户有多种浏览需求

### 模式9: 信息双向流动

**问题**：信息只进不出，知识库变成信息坟场。
**方案**：建立输入-加工-输出的闭环。

```
输入层                加工层              输出层
┌─────────┐      ┌──────────┐      ┌──────────┐
│ 临时笔记 │ ──→  │ 永久笔记  │ ──→  │ 项目文档  │
│ 摘录剪藏 │      │ 概念卡片  │      │ 分享文章  │
│ 对话记录 │      │ MOC导航   │      │ 工作文档  │
└─────────┘      └──────────┘      └──────────┘
   Fleeting        Permanent         Projects
```

**操作规则**：
- 输入层笔记必须定期加工，超过30天未加工则清理
- 永久笔记是知识库的核心资产，质量要求最高
- 输出层从永久笔记中组合而成，不做重复存储

**适用场景**：任何需要持续产出知识的场景

### 模式10: 跨系统统一骨架

**问题**：同时使用多个知识工具，格式和结构不统一。
**方案**：定义一套平台无关的知识骨架，各平台实现适配器。

```
统一骨架（平台无关）
├── 实体定义：笔记、MOC、项目、资源
├── 关系定义：包含、引用、依赖、相关
├── 属性定义：type/status/tags/created/updated
└── 操作定义：创建/查询/链接/归档

Obsidian适配器
├── 实体 → .md 文件
├── 关系 → [[wikilink]]
├── 属性 → YAML frontmatter
└── 操作 → Templater + Dataview

SiYuan适配器
├── 实体 → .sy 文档块
├── 关系 → ((block-id))
├── 属性 → 块属性
└── 操作 → API + SQL查询
```

**适用场景**：需要在 Obsidian 和 SiYuan 之间切换或共享知识

---

## 平台对比与选择指南

### 功能对比

| 维度 | Obsidian | SiYuan（思源笔记） |
|------|----------|-------------------|
| **链接粒度** | 文件级 `[[file]]` | 块级 `((block-id))` |
| **反向链接** | 自动检测，Graph View | 自动检测，关系图 |
| **查询能力** | Dataview（DQL） | 内置SQL查询 |
| **模板系统** | Templater（插件） | 内置模板 |
| **数据存储** | 本地Markdown文件 | SQLite + JSON |
| **所见即所得** | 实时预览模式 | 原生WYSIWYG |
| **API支持** | 社区插件 | 官方REST API |
| **协作/同步** | Obsidian Sync（付费）/ Git | 内置同步/自建服务端 |
| **插件生态** | 1000+ 社区插件 | 官方插件+社区挂件 |
| **中文支持** | 良好 | 原生支持，极佳 |
| **移动端** | iOS/Android | iOS/Android |
| **导出格式** | Markdown（原生） | Markdown/HTML/PDF |
| **块操作** | 有限（需插件） | 原生支持，可拖拽 |
| **数据库视图** | DB Folder插件 | 内置数据库表视图 |
| **离线使用** | 完全支持 | 完全支持 |
| **开源** | 部分开源（核心闭源） | 完全开源 |

### 场景推荐

| 场景 | 推荐 | 理由 |
|------|------|------|
| 个人知识管理、Zettelkasten | Obsidian | 双向链接+图谱，社区生态丰富 |
| 学术研究、渐进式笔记 | Obsidian | Canvas+Dataview，灵活查询 |
| 团队Wiki、项目文档 | SiYuan | 权限管理、服务端、块级引用 |
| 技术文档、API文档 | SiYuan | 块引用精确、SQL查询、API集成 |
| 日记+任务管理 | 均可 | 两者都有日历和任务支持 |
| 中文为主的内容 | SiYuan | 原生中文支持、编辑体验更好 |
| 需要版本控制 | Obsidian | 纯Markdown，Git友好 |
| 多人协作编辑 | SiYuan | 内置协作，无需第三方服务 |
| 离线+本地优先 | 均可 | 两者都支持本地存储 |

### 迁移建议

| 迁移方向 | 难度 | 注意事项 |
|----------|------|----------|
| Obsidian → SiYuan | 低 | SiYuan内置Markdown导入，自动转换链接 |
| SiYuan → Obsidian | 中 | 块引用需手动处理，导出为Markdown后调整 |
| 其他工具 → Obsidian | 低 | 大多数工具支持Markdown导出 |
| 其他工具 → SiYuan | 低 | SiYuan支持多种格式导入 |

---

## 常见陷阱（经验总结）

### 1. 过度设计目录结构

**问题**：一开始就设计10+层目录，导致大量空目录，笔记无所适从。
**解决**：从3-5个一级目录开始，随着内容增长自然扩展。目录结构应为知识库服务，而非让知识库适应目录。

### 2. 忽视链接网络的建设

**问题**：只关注目录分类，不建立笔记间的链接，知识库变成文件夹而非知识网络。
**解决**：每篇笔记至少添加3个相关链接。使用MOC作为链接枢纽。定期检查孤立笔记。

### 3. 模板过于复杂

**问题**：模板字段太多（20+），导致创建笔记时填表疲劳。
**解决**：模板保持5-8个核心字段。可选字段用注释标注。先使用简化模板，需要时再扩展。

### 4. 孵化区变垃圾场

**问题**：孵化区越积越多，从不清理，变成无用信息的堆放区。
**解决**：设置30天自动清理规则。每周花15分钟回顾孵化区。清理比归档更重要。

### 5. 编号体系过于精细

**问题**：一开始就使用8位编号，但知识库规模根本不需要。
**解决**：小型知识库用1位编号，中型用2位，只有大型知识库才需要4位以上。编号粒度随规模增长。

### 6. 平台锁定

**问题**：过度依赖某个平台的专有功能（如Dataview查询嵌入到每篇笔记），导致无法迁移。
**解决**：核心内容保持平台无关。平台特定功能（查询、嵌入）集中在首页和MOC中，普通笔记使用通用格式。

### 7. 没有种子内容

**问题**：只创建了骨架和模板，没有实际内容，导致知识库空洞无物。
**解决**：创建完成后，为每个主要领域写1-2篇种子笔记（至少100行），作为后续内容的锚点。

### 8. 首页信息过载

**问题**：首页塞满所有内容，变成一堵文字墙。
**解决**：首页只做导航，不承载内容。使用表格和动态查询保持简洁。内容放在对应的领域笔记中。

### 9. 混用方法论

**问题**：同时使用PARA的目录名和IMF的文件名规则，导致混乱。
**解决**：选定一种方法论后保持一致。如需混合，明确哪些层用PARA、哪些层用IMF，不重叠。

### 10. 忽视维护成本

**问题**：创建时投入大量精力，之后不维护，知识库逐渐腐化。
**解决**：设置定期维护提醒（每周/每月）。使用 kb-deepen skill 进行定期诊断和深化。

> **更多踩坑预防**: 本节列出了建库过程中的10个常见陷阱。`kb-methodology` 提供了更系统的踩坑预防清单（含检测命令和修复方案），建议在建库前阅读。

---

## 使用示例

```markdown
# 示例1: 创建一个编程学习知识库（Obsidian + PARA）
/kb-create 编程学习 --platform obsidian --methodology para

# 输出：
# - 0-Projects/（活跃学习项目）
# - 1-Areas/（编程语言、框架、算法等持续学习领域）
# - 2-Resources/（教程、文档、视频等参考资源）
# - 3-Archive/（已完成的学习项目）
# - _Templates/（项目模板、笔记模板）
# - 首页 + 各领域MOC + Dataview查询

# 示例2: 创建一个团队技术Wiki（SiYuan + 混合）
/kb-create 团队技术文档 --platform siyuan --methodology hybrid

# 输出：
# - 00-Index/（首页、导航）
# - 0-Projects/（活跃项目文档）
# - 1-Areas/（技术栈、架构、运维等责任领域）
# - 2-Resources/（API文档、工具手册）
# - 通过SiYuan API创建文档和设置属性
# - SQL查询模板

# 示例3: 创建一个研究笔记库（Obsidian + IMF）
/kb-create 博士研究 --platform obsidian --methodology imf

# 输出：
# - 00-Index/（首页、仪表盘）
# - 10-MOC/（按研究主题的内容地图）
# - 20-Atlas/（概念图谱、Canvas知识网络）
# - 30-Source/（论文、书籍、会议笔记）
# - 40-Fleeting/（临时想法、灵感）
# - 50-Permanent/（经过加工的知识原子）
# - Templater模板 + Dataview查询

# 示例4: 让AI推荐方法论
/kb-create 个人成长

# AI会询问：
# - 主要目的是什么？（项目管理 vs 知识积累 vs 两者兼顾）
# - 已有多少笔记/资料？
# - 是个人使用还是团队使用？
# 然后推荐合适的方法论和平台
```

---

## 与其他 Skills 的关系

```
三个通用KB Skills形成「规范→创建→深化」流水线：

kb-methodology          ← 规范层：踩坑预防、质量标准、维护流程
    ↓ 规范确认后
kb-create (本skill)     ← 创建层：架构设计 + 双平台建库
    ↓ 建库完成后
kb-deepen               ← 深化层：诊断 + 充实 + 验证

领域专用Skills（基于 kb-create 架构）：
    obsidian-metrics-kb      ← 指标体系专用（八层架构）
    obsidian-metrics-kb-audit ← 指标库审查
    obsidian-policy-kb       ← 政策合规专用（铁律溯源）
```

- `/kb-methodology` — 通用知识库方法论（本skill的架构参考基础）
- `/kb-deepen` — 知识库深化工具（建库后用此工具持续完善）
- `/obsidian-policy-kb` — 政策法规专用KB（如知识库恰好是政策类，直接用此skill）
- `/obsidian-metrics-kb` — 指标体系专用KB（如需从数据文档构建指标库）
- `/obsidian-metrics-kb-audit` — 指标库审查（指标库的质量验证）

---

## 版本历史

| 版本 | 变更内容 | 日期 |
|------|----------|------|
| v1.1 | 明确与 kb-methodology 的分工（本skill负责架构设计，kb-methodology负责规范预防） | 2026-04-08 |
| v1.0 | 初始版本：五阶段流程、三种方法论、双平台适配、10个设计模式 | 2026-04-08 |
