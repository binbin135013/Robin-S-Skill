# kb-create 使用指南

## 快速开始

最简单的使用方式：

```
/oh-my-claudecode:kb-create "AI学习"
```

AI 将自动引导你完成需求分析，推荐方法论和平台，然后生成知识库骨架。

## 参数说明

| 参数 | 必填 | 说明 | 示例 |
|------|------|------|------|
| 领域名称 | 是 | 要建设知识库的领域 | "期货交易"、"AI编程"、"项目管理" |
| --platform | 否 | 目标平台：obsidian 或 siyuan | --platform obsidian |
| --methodology | 否 | 方法论：para、imf 或 hybrid | --methodology para |

如果不指定平台和方法论，AI 会在 Phase 1 需求分析中引导你选择。

## 使用场景示例

### 场景一：为新技术栈创建知识库（Obsidian + PARA）

```
/oh-my-claudecode:kb-create "Godot游戏开发" --platform obsidian --methodology para
```

输出目录结构：
```
Godot游戏开发/
├── 00-导航与索引/
│   └── 首页.md
├── 10-Projects/         ← 活跃项目
├── 20-Areas/            ← 维护领域
│   ├── 21-场景系统/
│   ├── 22-GDScript/
│   └── 23-UI系统/
├── 30-Resources/        ← 学习资源
├── 40-Archives/         ← 归档
├── _孵化/               ← 原始笔记暂存
└── .obsidian/           ← Obsidian配置
```

### 场景二：用IMF方法论创建研究知识库（Obsidian）

```
/oh-my-claudecode:kb-create "宏观经济研究" --platform obsidian --methodology imf
```

输出包含MOC内容地图和面包屑导航结构。

### 场景三：为思源笔记创建项目管理知识库

```
/oh-my-claudecode:kb-create "项目管理" --platform siyuan --methodology hybrid
```

输出SiYuan格式，包含块引用、属性和SQL查询模板。

### 场景四：不确定选什么方法论

```
/oh-my-claudecode:kb-create "投资理财"
```

AI会进入Phase 1需求分析，询问你的使用场景后推荐合适的方法论和平台。

## 输出文件说明

| 文件/目录 | 说明 |
|-----------|------|
| `00-导航与索引/首页.md` | 知识库主入口，含导航表和快速链接 |
| `XX-模块名/XX-00-模块总览.md` | 模块MOC页，聚合该模块所有笔记 |
| `_孵化/_孵化说明.md` | 孵化区说明，原始笔记暂存处 |
| `.obsidian/` | Obsidian配置（仅Obsidian平台） |
| `.gitignore` | Git忽略规则 |

## 辅助脚本

kb-create 附带4个Python脚本，位于 `kb-create/scripts/` 目录：

| 脚本 | 用途 | 使用方式 |
|------|------|---------|
| `kb_init.py` | 初始化新知识库 | `python kb_init.py --platform obsidian --methodology para --name "领域名"` |
| `link_checker.py` | 检查链接有效性 | `python link_checker.py /path/to/kb` |
| `line_counter.py` | 统计文件行数 | `python line_counter.py /path/to/kb --min-lines 80` |
| `platform_adapter.py` | Obsidian↔思源互转 | `python platform_adapter.py obsidian-to-siyuan --input-dir ./vault --output-dir ./siyuan` |

## 与其他Skills配合使用

```
建库前 → /kb-methodology       ← 查阅规范预防踩坑
建库中 → /kb-create            ← 本skill，创建知识库
建库后 → /kb-deepen            ← 深化薄弱内容
```

### 领域专用场景

- 指标体系知识库 → `/obsidian-metrics-kb`（非本skill）
- 政策合规知识库 → `/obsidian-policy-kb`（非本skill）
- 指标库审查 → `/obsidian-metrics-kb-audit`

## 平台选择指南

| 场景 | 推荐平台 | 理由 |
|------|---------|------|
| 深度写作/研究 | Obsidian | 插件生态强，本地Markdown |
| 快速记录/碎片想法 | 思源笔记 | 移动端体验好 |
| 代码相关笔记 | Obsidian | 代码高亮+Git集成 |
| 长文发布/博客 | 思源笔记 | 内置发布+块引用 |
| 知识库长期管理 | Obsidian | 纯Markdown，数据可移植 |
| 多人协作 | 思源笔记 | 有协作功能 |

## 常见问题

**Q: PARA和IMF怎么选？**
A: PARA适合有明确项目驱动的领域（如开发、投资），IMF适合探索性学习的领域（如研究、方法论）。不确定就选hybrid。

**Q: 可以在已有知识库上使用吗？**
A: 本skill主要面向从零建库。已有知识库的优化建议用 `/kb-deepen`，规范检查用 `/kb-methodology`。

**Q: 支持哪些平台？**
A: 目前支持 Obsidian 和 思源笔记（SiYuan）。通过 `platform_adapter.py` 脚本可以互相转换。

**Q: 生成的知识库可以直接用吗？**
A: 生成的是骨架（目录结构+模板+MOC页面），需要你自己填充内容。可以配合 `/kb-deepen` 来AI辅助充实内容。
