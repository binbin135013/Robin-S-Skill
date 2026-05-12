# Obsidian Metrics KB 使用指南

## 简介

`obsidian-metrics-kb` 是一个从领域文档（xlsx/csv/md）生成结构化 Obsidian 指标知识库的工具。它可以将散乱的数据文档转换为带有双向链接的完整知识图谱。

## 核心能力

- **六层架构设计**：报表 → 指标 → 维度 → 统计规则 → 度量 → 数据来源
- **双向链接生成**：使用 `[[file#heading]]` 格式创建知识网络
- **父子层次结构**：构建清晰的指标树
- **多 Agent 并行构建**：加速大规模知识库生成

## 使用场景

当你有以下需求时使用此 skill：

- 需要从文档构建指标库、指标体系、KPI 知识库
- 需要将报表拆解为结构化指标
- 需要生成 Obsidian 格式的双向链接知识库
- 使用了"指标库"、"指标体系"、"KPI"、"报表拆解"等关键词

## 基本用法

### 基础命令

```markdown
/obsidian-metrics-kb <源文档> [输出目录]
```

### 示例

```markdown
# 从 xlsx 文档构建指标知识库
/obsidian-metrics-kb financial_data.xlsx

# 使用模板并指定输出目录
/obsidian-metrics-kb report.xlsx ./output-kb --template ./templates

# 从多个文档合并
/obsidian-metrics-kb sales.xlsx ./sales-kb

# 链式构建 + 审查
/obsidian-metrics-kb financial_data.xlsx
/obsidian-metrics-kb-audit
```

## 输出结构

生成的指标知识库遵循六层架构：

```
指标库/
├── 10-报表/           # Reports - 用户看到的报表
├── 20-指标/           # Indicators - 我们测量的指标
├── 30-维度/           # Dimensions - 如何切片
├── 40-统计规则/       # Statistical Rules - 如何计算
├── 50-度量与单位/     # Measures & Units - 用什么度量
├── 90-数据来源/       # Data Sources - 数据来源
└── 首页.md            # 索引页
```

## 文件命名规范

| 实体类型 | 模式 | 示例 |
|----------|------|------|
| 报表 | `R{NN}-{名称}.md` | `R01-财务指标报表.md` |
| 指标 | `I{NNN}-{名称}.md` | `I001-营业收入.md` |
| 维度 | `D{NN}-{名称}.md` | `D01-企业维度.md` |
| 统计规则 | `SR{NN}-{名称}.md` | `SR01-本期值.md` |
| 度量 | `M{NN}-{名称}.md` | `M01-金额.md` |
| 数据来源 | `DS{NN}-{名称}.md` | `DS01-填报数据.md` |

## 推荐工作流

```
1. /obsidian-metrics-kb <source.xlsx>   # 构建知识库
2. /obsidian-metrics-kb-audit           # 审查结果
3. 根据审查报告修复问题                  # 手动或自动修复
4. /obsidian-metrics-kb-audit           # 重新审查验证
```

## 与 obsidian-metrics-kb-audit 的关系

- `obsidian-metrics-kb` 专注于**生成**：解析、结构化、链接
- `obsidian-metrics-kb-audit` 专注于**验证**：正确性、完整性、优化

两者配合使用，形成构建-审查闭环，确保指标知识库的质量。

## 注意事项

1. **编号预分配**：并行构建时需预先分配编号范围避免冲突
2. **链接格式**：统一使用 `[[filename#heading]]` 格式
3. **Unicode 箭头**：统一使用 `→` 而非 `->`
4. **标题匹配**：链接中的 `#heading` 必须与目标文件 H1 标题完全匹配
