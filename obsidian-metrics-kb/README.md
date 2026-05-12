# Obsidian Metrics Knowledge Base Builder (v2)

> A Claude Code skill that transforms domain-specific data documents (xlsx/csv/md) into a structured Obsidian-format indicator/metrics knowledge base with bidirectional links. **v2: 八层架构升级版**

## What It Does

Give it a spreadsheet of reports and metrics, and it automatically generates a complete Obsidian knowledge base with:

- **Reports** (10-报表/) - Structured report definitions with field tables, business scale, validation methods
- **Indicators** (20-指标/) - Individual metric definitions with calibers, formulas, SQL examples, and H3-embedded sub-indicators
- **Dimensions** (30-维度/) - Analysis axes with dimension code tables and SQL extraction logic
- **Statistical Rules** (40-统计规则/) - 14 categories of calculation methods (time period, cumulative, average, distribution, YoY, MoM, etc.)
- **Measures & Units** (50-度量&单位/) - Measurement types with hierarchical unit conversions
- **Ownership Management** (80-归口管理/) - Department/person contact matrix with responsibility tracking
- **Data Sources** (90-数据来源/) - Data provenance tracking with field mapping
- **Templates** (97-模板/) - Reusable template library for all entity types

All connected via **Obsidian bidirectional links** (`[[filename|alias]]`) at file granularity.

## v2 Key Upgrades (from 参考/指标体系管理)

### Architecture: 6 Layers → 8 Layers

```
v1 (6 layers):                    v2 (8 layers):
├── 10-Reports                    ├── 10-Reports (enhanced)
├── 20-Indicators                 ├── 20-Indicators (H3 sub-embed)
├── 30-Dimensions                 ├── 30-Dimensions (+code tables)
├── 40-Statistical Rules          ├── 40-Statistical Rules (14 types)
├── 50-Measures & Units           ├── 50-Measures & Units (hierarchical)
└── 90-Data Sources               ├── 80-Ownership Management (NEW!)
                                   ├── 90-Data Sources (enhanced)
                                   └── 97-Templates (NEW!)
```

### Naming Convention: Short Codes → 8-Digit Precision Codes

```
v1: R01-FinancialReport.md        v2: 10010001-客户综合查询.md
    I001-Revenue.md                   20010001-权益.md
    D01-Organization.md               30010001-投资者.md
```

### Indicator Template Enhancements

| Feature | v1 | v2 |
|---------|----|----|
| SQL Examples | ❌ | ✅ `select ... from pdm.xxxx` |
| Numeric Attributes | ❌ | ✅ 时点值/时期值, 可累加性 |
| Security Level | ❌ | ✅ L1-L5 + auto-propagation |
| Lifecycle Mgmt | ❌ | ✅ 创建/更新/废止 |
| Sub-indicators | Separate files | **H3 embedded in parent** |

### New Features

- **Security Level Propagation**: Automatic security classification based on data sources and dependencies
- **Dimension Code Tables**: Structured code-value mappings with SQL extraction logic
- **Contact Matrix**: Phone/Email/QQ/WeChat for each ownership stakeholder
- **Research Question Auto-generation**: Gaps identified as actionable questions
- **Business Scale Assessment**: Data volume estimation per report

## Quick Start

### Installation

```bash
# Option 1: Install as OMC plugin skill (recommended)
mkdir -p ~/.claude/plugins/marketplaces/omc/skills/obsidian-metrics-kb
cp SKILL.md ~/.claude/plugins/marketplaces/omc/skills/obsidian-metrics-kb/

# Option 2: Install as user-learned skill
mkdir -p ~/.claude/skills/omc-learned/obsidian-metrics-kb
cp SKILL.md ~/.claude/skills/omc-learned/obsidian-metrics-kb/
```

### Usage

Restart Claude Code after installation, then:

```
# Basic - provide a document
/oh-my-claudecode:obsidian-metrics-kb Build an indicator knowledge base from financial_data.xlsx

# With templates
/oh-my-claudecode:obsidian-metrics-kb Use templates in ./templates/ to build metrics KB from report.xlsx

# Just mention keywords (auto-triggered)
帮我从这个xlsx构建指标库
Build a metrics library from this document

# With security policy
从 trading_data.xlsx 构建期货指标知识库，安全级别按监管要求设置为L4起步
```

## Output Structure

```
metrics-kb/
├── 10-报表/                  # Report definitions with field mapping
│   ├── 10010001-客户综合查询.md
│   └── 10010002-xxx报表.md
├── 20-指标/                  # Individual indicators with H3 sub-indicators
│   ├── 20010001-权益.md      # Contains ### 期初权益, ### 日均权益, etc.
│   └── 20010002-资金.md
├── 30-维度/                  # Dimensions with code tables
│   └── 30010001-投资者.md    # Contains dimension code table
├── 40-统计规则/              # 14 statistical rule categories
│   ├── 40010-统计时间周期.md
│   ├── 40020-环比变化.md
│   └── ...
├── 50-度量&单位/             # Measure types with unit hierarchies
│   ├── 50991-数量.md
│   └── 50992-金额.md         # 分→元→千元→万元→亿元
├── 80-归口管理/              # Ownership & contacts (NEW in v2)
│   └── 80010001-xxx部门.md   # With person contact matrix
├── 90-数据来源/              # Data source definitions
│   └── 90010001-主体-客户基本信息.md
├── 97-模板/                  # Template library (NEW in v2)
│   ├── 001-报表模板.md
│   ├── 002-指标模板.md
│   └── _assets/
└── 首页.md                   # Index with hierarchy + security distribution
```

## Example Output

Each indicator file contains complete metadata with v2 enhancements:

```markdown
# 权益

ps.指标名称的命名规则：【维度值1 维度值2 .....】+衡量主体+度量/衍生度量+【-特性词1 特性词2 ....】

## 基本信息
- **指标英文名**: Equity
- **指标别名**: 客户权益
- **指标描述**: 投资者在某时间节点的账户内权益总额...
- **业务应用**: BI平台客户分析、风险监控、监管报送

## 统计信息
- **常用统计规则**: [[40010-统计时间周期|时间周期]], [[40030-期初时点统计|期初]]
- **常用统计维度**: [[30010001-投资者|客户]]
- **常用度量单位**: [[50992-金额|金额]]
- **一般取值范围**: >= 0

## 指标来源
- **父指标**:
- **需求来源**: [[10010001-客户综合查询|客户综合查询]]
- **数据来源**: [[90010004-账户-期货账户信息|账户权益]]

## 指标口径
- **业务口径**: 投资者账户内保证金+浮动盈亏+平仓盈亏+费用
- **计算公式**: 权益 = 保证金 + 浮动盈亏 + 平仓盈亏 - 费用
- **SQL样例**:
    ```sql
    select investor_id, sum(margin) + sum(float_pnl) as equity
    from pdm.account_info
    where trade_date = '{date}'
    group by investor_id
    ```

## 其他元数据
- **数值属性**: 时点值，不可累加
- **格式要求**: 保留2位以上小数

## 管理信息
- **归口管理部门**: [[80010001-运营部|运营部]]
- **安全级别**: L3-敏感
- **保密级别**: L3-敏感

## 维护信息
- **创建人**: [[80010001-运营部|张三]]
- **创建时间**: 2024-01-15
- **更新人**:
- **是否废止**: 否

---

## 子指标（H3内嵌）

### 期初权益
**统计规则**: [[40030-期初时点统计|期初]]
**度量单位**: [[50992-金额|金额]]
**数据来源**: [[90010004-账户-期货账户信息|账户权益]]

### 期末权益
...

### 日均权益
...
```

## Key Features

### Bidirectional Link Network (v2 Enhanced)
Every entity is connected bidirectionally with `[[filename|alias]]` format:
- Reports → Indicators → Dimensions/Rules/Measures/Sources → back to all references
- NEW: Reports → Ownership Management, Indicators → Ownership Management
- NEW: Dimensions → Data Sources (via caliber SQL)

### Indicator Naming Convention (v2 Enhanced)

```
[维度值1 维度值2 ...] + 衡量主体 + 度量/衍生度量 + [-特性词1 特性词2 ...]

Examples (from real financial domain):
✅ 高龄客户近7天权益金额均值-自然日
✅ 机构客户近一个月持仓手数-不含做市商
✅ 个人投资者本月出入金净额-人民币
```

### Security Level Auto-Propagation (NEW in v2)

```
L1-Public → L2-Internal → L3-Sensitive → L4-Confidential → L5-TopSecret

Propagation Rules:
1. Base indicator = MAX(data_source_level)
2. Derived indicator = MAX(all_dependencies, rule_base_level)
3. Composite indicator = MAX(all_components)
4. Report level = MAX(all_fields)
```

### Dimension Code Tables (NEW in v2)

Each dimension includes a structured code table:

```markdown
#### 维度代码
| 代码 | 说明 | 口径 | 数据来源 |
|------|------|------|----------|
| 自然人 | 个人投资者 | type='个人' | [[90010001-基本信息]] |
| 法人 | 机构投资者 | type in ('法人') | 同上 |
| 做市商 | 做市商机构 | market_maker='Y' | 同上 |
```

### Quality Checks Built In

- Dead link detection
- Bidirectional completeness validation
- Orphan indicator identification
- Security level consistency check
- Dimension code table coverage
- Contact information validity
- SQL syntax validation

## Requirements

- [Claude Code](https://claude.ai/code) CLI
- [oh-my-claudecode](https://github.com/anthropics/claude-code) plugin (for slash command support)
- Python with openpyxl (for xlsx parsing)

## Workflow Integration

```
1. /obsidian-metrics-kb <source.xlsx>        # Build knowledge base (v2)
2. /obsidian-metrics-kb-audit                 # Audit quality
3. Review audit report, approve fixes
4. Apply fixes (auto or manual)
5. /obsidian-metrics-kb-audit                 # Re-audit to verify
```

## License

MIT License - feel free to use, modify, and share.

## Contributing

Issues and improvements welcome! This skill improves with each domain it's applied to.
