# Obsidian Metrics Knowledge Base Audit Skill

Deep audit and review skill for Obsidian-format indicator/metrics knowledge bases.

## What It Does

Runs **3-lane parallel expert review** on an existing indicator knowledge base:

| Lane | Focus | Model |
|------|-------|-------|
| Domain Expert | Formula correctness, caliber accuracy, missing indicators | Opus |
| Architecture Expert | Entity model, hierarchy, extensibility | Opus |
| Data Quality Expert | Template consistency, bidirectional links, attributes | Sonnet |

Outputs a structured audit report with severity-rated fix recommendations.

## Relationship to obsidian-metrics-kb

```
obsidian-metrics-kb         ← Phase 1: Build (generate knowledge base)
        ↓
obsidian-metrics-kb-audit   ← Phase 2: Audit (validate & optimize)
```

## Installation

### As oh-my-claudecode User Skill

Copy `SKILL.md` to your user skills directory:

```bash
cp SKILL.md ~/.claude/skills/omc-learned/obsidian-metrics-kb-audit/SKILL.md
```

### As oh-my-claudecode Plugin Skill

Add to your `.claude/settings.json` skills configuration.

## Usage

```
# After building a knowledge base
/obsidian-metrics-kb financial_data.xlsx
/obsidian-metrics-kb-audit

# Audit existing knowledge base
/obsidian-metrics-kb-audit /path/to/knowledge-base

# Trigger keywords
审查指标库 | 指标审查 | audit metrics | review indicator library
```

## Audit Coverage

### P0 (Critical) — Must fix immediately
- Wrong calculation formulas
- Contradictory indicator calibers
- Broken parent-child hierarchies (e.g., parts don't sum to whole)

### P1 (High) — Short-term fix
- Missing common domain indicators
- Incomplete bidirectional links
- Attribute mislabeling (wrong value type, wrong unit)

### P2 (Medium) — Quality improvement
- Missing reverse references in dimension/rule/measure files
- Inconsistent naming conventions
- Missing explanatory notes

### P3 (Low) — Future enhancement
- Missing analysis dimensions
- Extensibility improvements
- Template flexibility enhancements

## Supported Domains

- Financial (财务) — PRC GAAP compliance, profit chain validation
- Healthcare (医疗) — Clinical quality, bed utilization metrics
- Manufacturing (制造) — Production efficiency, quality rates
- Project Management (项目管理) — Schedule, budget, risk metrics
- Auto-detected from indicator content

## Quality Gates

| Gate | Threshold |
|------|-----------|
| Link integrity | 100% |
| Bidirectional completeness | >95% |
| Formula correctness | 100% |
| Template compliance | 100% |

## License

MIT
