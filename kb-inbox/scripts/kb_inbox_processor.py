#!/usr/bin/env python3
"""
知识库收集箱批量处理脚本

用法: python kb_inbox_processor.py <command> [options]

命令:
  analyze   - 扫描收集箱,提取预览文本,输出JSON(供LLM预分析)
  execute   - 根据评估JSON执行处理(移动/归档)
  report    - 生成Markdown评估报告
  top       - 列出Top N高价值文章
  batch     - 获取指定决策和领域的文章列表
  validate  - 验证LLM预分析结果完整性(检测缺失/错误)
  chunk     - 将预览分割为多个块(大量文件时分批LLM调用)
  merge     - 合并多个分块分析结果

参数:
  --base DIR     知识库根目录 (必需)
  --inbox DIR    收集箱目录 (默认: BASE/收集箱)
  --out DIR      输出目录 (默认: BASE/_管理方案/reports)
  --dry-run      仅模拟不实际执行
"""
# -*- coding: utf-8 -*-

import os, re, sys, json, shutil
from datetime import datetime
from collections import Counter, defaultdict

# ---------------------------------------------------------------------------
# Knowledge Base Path Mappings (relative to BASE)
# ---------------------------------------------------------------------------
KB_PATHS = {
    '10': 'Obsidian-Vault/10-技术文档',
    '11': 'Siyuan-Notes/1-工作/11-项目管理',
    '12': 'Obsidian-Vault/12-学习笔记',
    '20': 'Obsidian-Vault/20-开源项目',
    '30': 'Obsidian-Vault/30-阅读摘录',
    '90': 'Obsidian-Vault/90-工具箱',
    '99': 'Obsidian-Vault/99-归档',
}

KB_PLATFORM = {
    '10': 'Obsidian', '11': '思源', '12': 'Obsidian',
    '20': 'Obsidian', '30': 'Obsidian',
    '90': 'Obsidian', '99': 'Obsidian',
}

KB_NAMES = {
    '10': '技术文档', '11': '项目管理', '12': '学习笔记',
    '20': '开源项目', '30': '阅读摘录',
    '90': '工具箱', '99': '归档',
}

def calc_chars_per_file(total_files):
    """根据文件总数计算每篇预览字符数（文件越多单篇越短）"""
    if total_files <= 50:
        return 300
    elif total_files <= 100:
        return 250
    elif total_files <= 200:
        return 200
    elif total_files <= 500:
        return 150
    else:
        return 100

def extract_preview(filepath, chars_target=200):
    """提取文件预览文本，按段落边界截取，不切断段落"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return ''
    # 跳过 frontmatter
    if content.startswith('---'):
        end = content.find('---', 3)
        if end != -1:
            content = content[end+3:].strip()
    # 按段落分割
    paragraphs = re.split(r'\n\s*\n', content)
    result_parts = []
    current_len = 0
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        if re.match(r'^!\[.*\]\(.*\)$', para):
            continue
        if current_len >= chars_target * 0.5 and current_len + len(para) > chars_target * 1.5:
            break
        result_parts.append(para)
        current_len += len(para) + 2
        if current_len >= chars_target:
            break
    return '\n\n'.join(result_parts)

def classify_domain(title, content):
    """基于关键词分类文章领域"""
    DOMAIN_RULES = [
        (['数据治理', '数据中台', '数据仓库', '数据资产', '数据质量', '数据管理',
          '数据域', '数据血缘', '数据分类分级', '数仓', '主数据', '指标体系',
          '指标中台', 'DataOps'], '11'),
        (['数字化转型', '企业架构', '业务架构', '数据架构', '应用架构',
          'ERP', 'MES', 'PLM', 'OA系统', 'CRM', 'BI', '大屏', '驾驶舱',
          '制造', '智能工厂', '工业互联网', '央国企', '数字化'], '12'),
        (['数据要素', '数据入表', '数据确权'], '13'),
        (['信创', '等保', '安全合规', 'ITIL'], '10'),
        (['LLM', 'RAG', 'Agent', 'Dify', 'LangChain', '大模型', 'RAGFlow',
          'ChatBI', 'text2SQL', 'NL2SQL', '智能体', 'Coze', 'MCP',
          'LightRAG', 'FastGPT', 'DB-GPT', 'DeepSeek'], '21'),
        (['Claude Code', 'ClaudeCode', 'Vibe Coding', 'AI编程'], '22'),
        (['Godot', 'GDScript', '游戏'], '20'),
        (['ComfyUI', 'Stable Diffusion'], '24'),
        (['期货', '量化交易', 'QMT', '盈亏比', 'Backtesting', 'AKShare'], '30'),
        (['基金', 'ETF', '被动收入', '定投'], '31'),
        (['宏观', '杠杆率', '资产配置'], '32'),
        (['育儿', '养育', '孩子', '少儿编程', '家庭教育', '霸凌'], '40'),
        (['DuckDB', 'dbt', 'Docker', 'FastAPI', 'Kafka', 'StarRocks',
          'Doris', '湖仓', 'Celery'], '23'),
        (['Obsidian', '思源笔记', '知识管理', 'PARA'], '90'),
        (['自律', '执行力', '认知', '焦虑', '内耗', '时间管理'], '16'),
        (['职场', '沟通', '汇报', '布置工作'], '15'),
        (['晋升', '绩效', '带团队'], '17'),
        (['项目管理', 'WBS', '禅道', 'Jira'], '18'),
    ]
    text = (title + ' ' + content).lower()
    for keywords, did in DOMAIN_RULES:
        for kw in keywords:
            if kw.lower() in text:
                return did
    return None

def scan_inbox(inbox_dir):
    """扫描收集箱所有md文件"""
    files = []
    for root, dirs, fnames in os.walk(inbox_dir):
        # 排除子目录中的报告文件
        dirs[:] = [d for d in dirs if d not in ('reports', '_reports', 'temp')]
        for fn in fnames:
            if fn.endswith('.md'):
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, inbox_dir)
                files.append((rel, fp))
    files.sort()
    return files

def cmd_analyze(args):
    """提取收集箱文章预览文本（供 LLM 预分析使用）"""
    base = args.base
    inbox = args.inbox or os.path.join(base, '收集箱')
    out_dir = args.out or os.path.join(base, '_管理方案', 'reports')
    os.makedirs(out_dir, exist_ok=True)

    files = scan_inbox(inbox)
    total = len(files)
    chars_per_file = calc_chars_per_file(total)
    results = []

    for idx, (rel, fp) in enumerate(files, 1):
        title = os.path.splitext(os.path.basename(rel))[0]
        size = os.path.getsize(fp) if os.path.exists(fp) else 0
        preview = extract_preview(fp, chars_per_file)
        is_zhihu = '(封私信)' in title or title.startswith('(')

        results.append({
            'idx': idx,
            'filename': rel,
            'title': title[:80],
            'size': size,
            'preview': preview,
            'is_zhihu': is_zhihu,
        })

    output = {
        'metadata': {
            'total_files': total,
            'chars_per_file': chars_per_file,
            'generated_at': datetime.now().isoformat(),
            'inbox_dir': inbox,
        },
        'files': results,
    }

    out = os.path.join(out_dir, 'inbox_previews.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Extracted previews for {total} articles ({chars_per_file} chars each) -> {out}")
    return results

def cmd_execute(args):
    """根据评估JSON执行移动操作"""
    base = args.base
    inbox = args.inbox or os.path.join(base, '收集箱')

    with open(args.json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    dry_run = args.dry_run

    actions = defaultdict(list)
    for r in data:
        decision = r.get('decision', '')
        if decision in ('E-废弃', 'D-归档'):
            dest_id = '98' if decision == 'E-废弃' else '99'
            rel_path = KB_PATHS.get(dest_id, '')
            if rel_path:
                dest_dir = os.path.join(base, rel_path)
                sub = '预删除' if decision == 'E-废弃' else ''
                target = os.path.join(dest_dir, sub) if sub else dest_dir
                actions[decision].append((r['filename'], target))

    moved = 0
    for decision, items in actions.items():
        for src_rel, dest_dir in items:
            src = os.path.join(inbox, src_rel)
            if not os.path.exists(src):
                continue
            os.makedirs(dest_dir, exist_ok=True)
            dest = os.path.join(dest_dir, os.path.basename(src_rel))
            if os.path.exists(dest):
                base_name, ext = os.path.splitext(dest)
                dest = f"{base_name}_{datetime.now().strftime('%H%M%S')}{ext}"
            if dry_run:
                print(f"[DRY] {decision}: {src_rel[:50]} -> {dest}")
            else:
                shutil.move(src, dest)
                moved += 1

    if not dry_run:
        print(f"Moved {moved} files")
    return moved

def cmd_report(args):
    """生成Markdown报告"""
    with open(args.json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    decisions = Counter(r.get('decision', '?') for r in data)
    domains = Counter(r.get('domain_name', '?') for r in data)

    lines = [f"# 收集箱评估报告 ({len(data)}篇)\n"]
    lines.append("| 决策 | 数量 | 占比 |")
    lines.append("|------|------|------|")
    for d in ['A-新增', 'B-补充', 'C-更新', 'D-归档', 'E-废弃']:
        c = decisions.get(d, 0)
        lines.append(f"| {d} | {c} | {c*100//len(data) if data else 0}% |")
    lines.append("\n### 领域分布\n")
    for d, c in domains.most_common(10):
        lines.append(f"- {d}: {c}篇")

    print('\n'.join(lines))

def cmd_top(args):
    """列出Top N文章"""
    with open(args.json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    sorted_data = sorted(data, key=lambda x: -x.get('total', 0))
    n = args.n
    for r in sorted_data[:n]:
        print(f"[{r.get('total', '?'):3}] {r['domain_name']:12} | {r['filename'][:60]}")

def cmd_batch(args):
    """获取指定决策和领域的文章列表"""
    base = args.base
    inbox = args.inbox or os.path.join(base, '收集箱')

    with open(args.json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    filtered = [r for r in data if r.get('decision') == args.decision]
    if args.domain_id:
        filtered = [r for r in filtered if r.get('domain_id') == args.domain_id]

    for r in filtered[:args.limit]:
        src = os.path.join(inbox, r['filename'])
        print(f"{r['idx']}|{r['total']}|{r['domain_id']}|{r['domain_name']}|{r['platform']}|{src}")

def cmd_validate(args):
    """验证 LLM 预分析结果完整性，检测缺失/错误"""
    base = args.base
    out_dir = args.out or os.path.join(base, '_管理方案', 'reports')

    previews_path = os.path.join(out_dir, 'inbox_previews.json')
    analysis_path = args.json_path or os.path.join(out_dir, 'inbox_analysis.json')

    if not os.path.exists(previews_path):
        print(f"Error: previews not found: {previews_path}")
        return 1
    if not os.path.exists(analysis_path):
        print(f"Error: analysis not found: {analysis_path}")
        return 1

    with open(previews_path, 'r', encoding='utf-8') as f:
        previews = json.load(f)
    with open(analysis_path, 'r', encoding='utf-8') as f:
        analysis_data = json.load(f)

    # Support both array and {metadata, files} formats
    if isinstance(analysis_data, list):
        analysis = analysis_data
    else:
        analysis = analysis_data.get('files', analysis_data)

    preview_files = {r['filename']: r for r in previews['files']}
    analysis_files = {r['filename']: r for r in analysis}

    missing = set(preview_files.keys()) - set(analysis_files.keys())
    extra = set(analysis_files.keys()) - set(preview_files.keys())

    issues = []

    # 1. Missing files
    if missing:
        issues.append(('missing', f"缺失 {len(missing)} 篇文章", list(missing)))

    # 2. Extra files
    if extra:
        issues.append(('extra', f"多余 {len(extra)} 篇文章", list(extra)))

    # 3. Validate scores and consistency
    score_issues = 0
    for r in analysis:
        errors = []
        for dim, (lo, hi) in [('relevance', (0, 25)), ('depth', (0, 20)),
                                ('timeliness', (0, 20)), ('actionability', (0, 15)),
                                ('uniqueness', (0, 20))]:
            v = r.get(dim, -1)
            if not isinstance(v, (int, float)) or not (lo <= v <= hi):
                errors.append(f"{dim}={v} (should be {lo}-{hi})")

        total = r.get('relevance', 0) + r.get('depth', 0) + r.get('timeliness', 0) + \
                r.get('actionability', 0) + r.get('uniqueness', 0)
        if total != r.get('total', 0):
            errors.append(f"total mismatch: sum={total} vs reported={r.get('total')}")

        t = r.get('total', 0)
        expected = 'A-新增' if t >= 75 else 'B-补充' if t >= 60 else 'C-更新' if t >= 45 else 'D-归档' if t >= 30 else 'E-废弃'
        if r.get('decision') != expected:
            errors.append(f"decision mismatch: total={t} -> expected={expected} got={r.get('decision')}")

        did = r.get('domain_id')
        if did and did != '-':
            if r.get('domain_name') != KB_NAMES.get(did):
                errors.append(f"domain_name mismatch for id={did}")
            if r.get('platform') != KB_PLATFORM.get(did):
                errors.append(f"platform mismatch for id={did}")

        if errors:
            score_issues += 1
            if score_issues <= 10:
                issues.append(('score', f"{r.get('filename', '?')}: {'; '.join(errors)}", None))

    if score_issues > 10:
        issues.append(('score', f"... {score_issues} total score issues", None))

    # Report
    if issues:
        print(f"Validation found {len(issues)} issues ({len(missing)} missing + {score_issues} score errors):")
        for i, (kind, msg, _) in enumerate(issues, 1):
            print(f"  {i}. {msg}")

        # Save missing for gap-fill
        if missing:
            gap_items = [preview_files[f] for f in missing]
            gap_path = os.path.join(out_dir, 'inbox_gap.json')
            with open(gap_path, 'w', encoding='utf-8') as f:
                json.dump({'metadata': previews['metadata'], 'files': gap_items},
                          f, ensure_ascii=False, indent=2)
            print(f"\nMissing previews saved: {gap_path}")
            print("Run LLM pre-analysis on inbox_gap.json to fill gaps")
        return len(issues)
    else:
        print(f"Validation passed! All {len(preview_files)} articles correctly processed")
        return 0

def cmd_chunk(args):
    """将预览文件分割成多个块（大量文件时分批 LLM 调用）"""
    base = args.base
    out_dir = args.out or os.path.join(base, '_管理方案', 'reports')

    previews_path = os.path.join(out_dir, 'inbox_previews.json')
    with open(previews_path, 'r', encoding='utf-8') as f:
        previews = json.load(f)

    files = previews['files']
    total = len(files)
    chunk_size = args.chunk_size or 150

    chunks = []
    for i in range(0, total, chunk_size):
        chunk_files = files[i:i + chunk_size]
        chunk = {
            'metadata': {
                **previews['metadata'],
                'chunk_index': len(chunks),
                'chunk_total': (total + chunk_size - 1) // chunk_size,
                'chunk_start': i,
                'chunk_end': min(i + chunk_size, total),
            },
            'files': chunk_files,
        }
        chunk_path = os.path.join(out_dir, f'inbox_previews_chunk{len(chunks)}.json')
        with open(chunk_path, 'w', encoding='utf-8') as f:
            json.dump(chunk, f, ensure_ascii=False, indent=2)
        chunks.append(chunk_path)
        print(f"Chunk {len(chunks)}: {len(chunk_files)} articles -> {chunk_path}")

    print(f"\nSplit into {len(chunks)} chunks of ~{chunk_size}")
    print("Run LLM pre-analysis on each chunk, then merge with 'merge' command")
    return chunks

def cmd_merge(args):
    """合并多个分块分析结果"""
    import glob as glob_mod
    base = args.base
    out_dir = args.out or os.path.join(base, '_管理方案', 'reports')

    all_results = []
    pattern = os.path.join(out_dir, 'inbox_analysis_chunk*.json')
    files = sorted(glob_mod.glob(pattern))

    if not files:
        print(f"No chunk files found (pattern: {pattern})")
        return 0

    for fp in files:
        with open(fp, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, list):
            all_results.extend(data)
        else:
            all_results.extend(data.get('files', data))

    # Re-index
    for i, r in enumerate(all_results, 1):
        r['idx'] = i

    out_path = os.path.join(out_dir, 'inbox_analysis.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"Merged {len(files)} chunks ({len(all_results)} articles) -> {out_path}")
    return len(all_results)

def main():
    import argparse
    parser = argparse.ArgumentParser(description='知识库收集箱批量处理工具')
    sub = parser.add_subparsers(dest='cmd', required=True)

    # analyze
    p = sub.add_parser('analyze', help='扫描收集箱并提取预览')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--inbox', help='收集箱目录 (默认: BASE/收集箱)')
    p.add_argument('--out', help='输出目录 (默认: BASE/_管理方案/reports)')

    # execute
    p = sub.add_parser('execute', help='根据评估JSON执行移动')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--inbox', help='收集箱目录 (默认: BASE/收集箱)')
    p.add_argument('json_path', help='评估JSON文件路径')
    p.add_argument('--dry-run', action='store_true', help='仅模拟不执行')
    p.add_argument('--no-dry-run', dest='dry_run', action='store_false', help='实际执行')

    # report
    p = sub.add_parser('report', help='生成评估报告')
    p.add_argument('json_path', nargs='?', help='评估JSON文件路径')

    # top
    p = sub.add_parser('top', help='列出Top N高价值文章')
    p.add_argument('json_path', nargs='?', help='评估JSON文件路径')
    p.add_argument('n', nargs='?', type=int, default=10, help='显示数量')

    # batch
    p = sub.add_parser('batch', help='获取指定决策/领域的文章列表')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--inbox', help='收集箱目录 (默认: BASE/收集箱)')
    p.add_argument('json_path', nargs='?', help='评估JSON文件路径')
    p.add_argument('decision', nargs='?', default='B-补充', help='决策类型')
    p.add_argument('domain_id', nargs='?', help='领域ID')
    p.add_argument('limit', nargs='?', type=int, default=50, help='限制数量')

    # validate
    p = sub.add_parser('validate', help='验证LLM预分析结果完整性')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--out', help='报告目录')
    p.add_argument('json_path', nargs='?', help='分析JSON文件路径')

    # chunk
    p = sub.add_parser('chunk', help='将预览分割为多个块')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--out', help='报告目录')
    p.add_argument('--chunk-size', type=int, default=150, help='每块文章数 (默认150)')

    # merge
    p = sub.add_parser('merge', help='合并多个分块分析结果')
    p.add_argument('--base', required=True, help='知识库根目录')
    p.add_argument('--out', help='报告目录')

    args = parser.parse_args()

    # Set default JSON path
    if args.cmd in ('report', 'top', 'batch'):
        base = getattr(args, 'base', None)
        if base:
            default_json = os.path.join(base, '_管理方案', 'reports', 'inbox_analysis.json')
        else:
            default_json = 'inbox_analysis.json'
        if args.cmd == 'report':
            args.json_path = args.json_path or default_json
        elif args.cmd == 'top':
            args.json_path = args.json_path or default_json
        elif args.cmd == 'batch':
            args.json_path = args.json_path or default_json

    if args.cmd == 'analyze':
        cmd_analyze(args)
    elif args.cmd == 'execute':
        cmd_execute(args)
    elif args.cmd == 'report':
        cmd_report(args)
    elif args.cmd == 'top':
        cmd_top(args)
    elif args.cmd == 'batch':
        cmd_batch(args)
    elif args.cmd == 'validate':
        cmd_validate(args)
    elif args.cmd == 'chunk':
        cmd_chunk(args)
    elif args.cmd == 'merge':
        cmd_merge(args)

if __name__ == '__main__':
    main()
