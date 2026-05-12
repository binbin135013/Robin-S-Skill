---
type: project
tags: [{domain}, project, PARA]
created: {date}
updated: {date}
status: active
---

# {project_name}

> [!info] 项目概览
> **一句话描述**：{project_summary}
> **开始日期**：{start_date} | **目标完成**：{target_date}
> **所属领域**：[[{area_moc}]]

---

## 项目状态

> [!success] 整体进度
> **当前阶段**：{current_phase}
> **完成度**：{progress_percent}%

```mermaid
gantt
    title 项目时间线
    dateFormat  YYYY-MM-DD
    section 阶段
    规划阶段     :done,    a1, {start_date}, {plan_end}
    开发阶段     :active,  a2, after a1, {dev_end}
    测试阶段     :         a3, after a2, {test_end}
    上线阶段     :         a4, after a3, {launch_date}
```

---

## 项目目标

> [!abstract] OKR
> **Objective**：{objective}
>
> **Key Results**：
> - [ ] KR1：{kr_1}
> - [ ] KR2：{kr_2}
> - [ ] KR3：{kr_3}

---

## 任务清单

### 规划阶段 ✅

- [x] {planning_task_1}
- [x] {planning_task_2}

### 开发阶段 🔄

- [ ] {dev_task_1}
- [ ] {dev_task_2}
- [ ] {dev_task_3}

### 测试阶段

- [ ] {test_task_1}
- [ ] {test_task_2}

### 上线阶段

- [ ] {launch_task_1}

---

## 相关资源

| 资源 | 链接 | 说明 |
|------|------|------|
| 需求文档 | [[{requirements_doc}]] | 详细需求说明 |
| 技术方案 | [[{tech_design}]] | 架构与技术选型 |
| API 文档 | {api_doc_url} | 接口文档 |
| 代码仓库 | {repo_url} | 源代码 |

---

## 项目日志

> [!note]- {date} — {log_title}
> - **进展**：{progress_description}
> - **问题**：{issue_description}
> - **下一步**：{next_action}

> [!note]- {date_prev} — {log_title_prev}
> - **进展**：{progress_description_prev}
> - **问题**：无
> - **下一步**：{next_action_prev}

---

## 复盘总结

> [!done] 项目完成后填写
> - **做得好的**：
> - **可以改进的**：
> - **经验教训**：
> - **产出资产**：整理到 `[[{target_module}]]` 模块中

---

## 变更记录

| 日期 | 变更内容 |
|------|----------|
| {date} | 项目创建 |
