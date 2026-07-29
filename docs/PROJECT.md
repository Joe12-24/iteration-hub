# MindSearch RAG 迭代管理后台 — 项目书

> 版本：v1.0  
> 日期：2026-07-28  
> 状态：立项 / 待开发

---

## 1. 项目背景与目标

### 1.1 背景

MindSearch 问答系统已接入阿里百炼 RAG、CKP 意图路由，用户反馈（点踩/差评/低质量回答）存储在 PostgreSQL（`sys_conversation`、`sys_diss`、`sys_subscribe` 等表）。当前迭代流程依赖 Excel / 飞书文档碎片化管理，Agent 负责人重复研判、跨角色协作无统一台账、批量回归验证需手工在百炼后台操作。

### 1.2 核心目标

| 目标 | 衡量指标 |
|------|----------|
| 减少 Agent 负责人重复研判 | 单条会话研判时间 ≤ 2 分钟；同类问题复用标签模板 |
| 人力权责清晰可追溯 | 100% 负面反馈有标签、分派对象、操作日志 |
| 迭代闭环自动化 | 批量回归测试一键执行；周报自动生成 |
| 告别 Excel 碎片化管理 | 全量历史可检索、可统计、可导出 |

### 1.3 不在本期范围

- 替换现有 MindSearch Java 主服务
- 改造 CKP 模型训练流水线本身
- 百炼知识库 CMS 全功能替代（仅对接必要 OpenAPI）

---

## 2. 角色与权责（固定流转出口）

| 角色 | 系统账号角色 | 职责 | 接收 | 产出 |
|------|-------------|------|------|------|
| **Agent 负责人（你）** | `agent_lead` | 研判分类、Prompt/词条优化、批量复测、进度管控 | 全部负面反馈 | 标签、整改方案、验收结论 |
| **CKP 团队** | `ckp` | 意图识别 / 路由模型优化 | 标签=意图路由错误 的样本 | 优化后路由策略 |
| **业务人员** | `business` | 补充 FAQ、场景描述 | 标签=知识库缺失 / 待业务核验 | 标准 FAQ 问答对 |
| **Shiye** | `kb_admin` | 知识库结构化入库 | 业务提交的 FAQ 素材 | 百炼知识库条目 |

### 2.1 五类固定研判标签

```
INTENT_ROUTING_ERROR   # 意图路由错误 → 流转 CKP
KB_MISSING             # 知识库素材缺失 → 流转业务
KB_OUTDATED            # 现有词条不准/过时 → Agent 负责人自处理
PROMPT_ISSUE           # Prompt 策略问题 → Agent 负责人自处理
PENDING_BUSINESS       # 待业务核验待定 → 流转业务复核后回流
```

### 2.2 SLA（系统内置催办）

| 接收方 | 时限 | 逾期动作 |
|--------|------|----------|
| CKP | 3 工作日 | 飞书催办 + 工作台标红 |
| 业务人员 | 2 工作日 | 飞书催办 + 工作台标红 |
| Shiye（FAQ 入库） | 1 工作日 | 通知 Agent 负责人跟进 |

---

## 3. 需求梳理

### 3.1 功能需求（按模块）

#### M1 — 数据采集与同步

- [ ] **F1.1** 定时从 PGSQL 拉取新增点踩/差评会话（只读连接现有库）
- [ ] **F1.2** 关联 `sys_conversation` 问答内容、`sys_diss` 点踩原因、`sys_chat` 会话上下文
- [ ] **F1.3** 支持手动触发同步、按时间/部门/标签筛选
- [ ] **F1.4** 负面反馈 TOP 场景、路由错误率、FAQ 缺失热点自动统计

**数据源映射（只读）**

| 源表 | 用途 |
|------|------|
| `sys_conversation` | 提问/回答/改写/路由 traceId/requestId |
| `sys_diss` | 点踩原因、点踩时间 |
| `sys_subscribe` | 订阅问答（低质量候选） |
| `sys_chat` | 会话框、员工 prid |

#### M2 — 研判工作台（Agent 负责人核心页）

- [ ] **F2.1** 待研判队列：按点踩时间倒序，支持批量打标
- [ ] **F2.2** 单条详情：原始问答 + 历史对话 + 用户点踩原因 + CKP trace
- [ ] **F2.3** 五类标签下拉 + 备注 + 一键分派
- [ ] **F2.4** 分派后自动创建工单，推送飞书消息给对应角色
- [ ] **F2.5** 操作审计日志（谁、何时、做了什么）

#### M3 — 工单流转

- [ ] **F3.1** 各角色「我的待办」列表（按角色隔离）
- [ ] **F3.2** 工单状态机：`pending` → `in_progress` → `submitted` → `accepted` / `rejected`
- [ ] **F3.3** CKP 工单：上传样本说明、标记完成
- [ ] **F3.4** 业务工单：在线填写 FAQ 模板（问题/答案/适用部门/场景标签）
- [ ] **F3.5** Shiye 工单：FAQ 审核 → 标记已入库百炼

#### M4 — Prompt / 词条调试（Agent 负责人）

- [ ] **F4.1** 内置 Prompt 版本管理（草稿 / 已发布）
- [ ] **F4.2** 调用百炼 Agent API 单条调试，对比修改前后回答
- [ ] **F4.3** 词条改写记录关联到原会话 ID

#### M5 — 批量回归测试（核心价值）

- [ ] **F5.1** 测试集管理：从已研判失败案例一键加入回归集
- [ ] **F5.2** **路由回归**：批量调用 CKP/百炼，对比期望部门 vs 实际路由，输出准确率报表
- [ ] **F5.3** **RAG 回归**：批量提问，对比标准答案（人工标注或相似度阈值），输出通过率
- [ ] **F5.4** 回归报告：通过率变化、失败案例列表、一键回流研判队列
- [ ] **F5.5** 回归任务异步执行，支持进度查看

#### M6 — 报表与复盘

- [ ] **F6.1** 迭代周报自动生成（PDF/飞书文档）：差评趋势、标签分布、SLA 达成率
- [ ] **F6.2** Dashboard：本周新增点踩、待处理工单、回归通过率
- [ ] **F6.3** 历史导出 CSV

#### M7 — 通知集成

- [ ] **F7.1** 飞书机器人：分派提醒、SLA 逾期催办、回归完成通知
- [ ] **F7.2** （可选）飞书多维表格双向同步，过渡期并存

### 3.2 非功能需求

| 类别 | 要求 |
|------|------|
| 性能 | 研判列表分页 ≤ 500ms；批量回归 100 条 ≤ 10min（异步） |
| 安全 | JWT 鉴权；PGSQL 只读账号；百炼 API Key 环境变量注入 |
| 可用性 | 内部工具，99% 工作时间可用；Docker 一键部署 |
| 扩展 | 模块化 Skill 插件位（FAQ 模板生成、Prompt diff 等） |
| 兼容 | 不修改现有 Java 服务；独立部署 |

---

## 4. 技术选型

### 4.1 选型原则

**快速落地 > 过度工程**。单人 + Cursor 迭代，优先成熟生态、类型友好、文档齐全。

### 4.2 最终技术栈

```
┌─────────────────────────────────────────────────────────┐
│  Frontend    Vue 3 + Vite + TypeScript                  │
│              Element Plus（中后台组件）                    │
│              Pinia + Vue Router                         │
│              ECharts（统计图表）                          │
├─────────────────────────────────────────────────────────┤
│  Backend     Python 3.11+                               │
│              FastAPI（异步 API、OpenAPI 自动生成）         │
│              SQLAlchemy 2.0 + Alembic（ORM & 迁移）      │
│              Pydantic v2（校验）                         │
│              httpx（百炼/CKP/飞书 HTTP 调用）            │
│              APScheduler（定时同步 & 催办）              │
├─────────────────────────────────────────────────────────┤
│  Database    PostgreSQL                                   │
│              ├─ 只读：mindsearch 存量库（sys_*）          │
│              └─ 读写：iteration_hub 独立 schema/库       │
├─────────────────────────────────────────────────────────┤
│  Cache/Queue Redis（回归任务状态、可选 Celery 升级）      │
├─────────────────────────────────────────────────────────┤
│  DevOps      Docker Compose（local/dev）                │
│              Nginx 反代（生产静态资源 + API）             │
└─────────────────────────────────────────────────────────┘
```

### 4.3 选型对比（摘要）

| 方案 | 优点 | 缺点 | 结论 |
|------|------|------|------|
| FastAPI | 异步、自动 Swagger、Cursor 友好 | — | ✅ 选用 |
| Django | Admin 现成 | 过重、迭代慢 | ❌ |
| Flask | 轻 | 缺少现代 async/类型 | ❌ |
| Celery | 强任务队列 | 运维复杂 | 二期按需升级 |
| APScheduler | 零依赖、够用 | 不支持分布式 | ✅ 一期选用 |
| Element Plus | 中文文档好、表格强 | — | ✅ 选用 |
| Naive UI / Ant Design Vue | 备选 | 团队熟悉度 | 备选 |

### 4.4 与现有基建对接

| 系统 | 对接方式 |
|------|----------|
| PGSQL（mindsearch） | 只读连接池，`sqlalchemy` 反射或手写 Model |
| 阿里百炼 | `dashscope` SDK / Agent OpenAPI（createSession + run） |
| CKP | 现有 `apiUrl` + appId/appSecret（路由测试） |
| 飞书 | 自定义机器人 Webhook + Open API（消息卡片） |
| SSO（Azure AD） | 二期对接；一期简单账号密码 + JWT |

---

## 5. 系统架构

```
                    ┌──────────────┐
                    │  Vue 3 SPA   │
                    │  (Element+)  │
                    └──────┬───────┘
                           │ HTTPS /api
                    ┌──────▼───────┐
                    │   FastAPI    │
                    │  ┌─────────┐ │
                    │  │ Auth    │ │
                    │  │ Sync    │ │
                    │  │ Triage  │ │
                    │  │ Ticket  │ │
                    │  │ Regress │ │
                    │  │ Report  │ │
                    │  └─────────┘ │
                    └──┬───┬───┬───┘
           ┌───────────┘   │   └───────────┐
    ┌──────▼──────┐  ┌─────▼─────┐  ┌──────▼──────┐
    │ PGSQL       │  │ PGSQL     │  │ Redis       │
    │ (mindsearch │  │ (iteration│  │ (cache/job) │
    │  只读)      │  │  _hub)    │  │             │
    └─────────────┘  └───────────┘  └─────────────┘
           │
    ┌──────▼──────┐  ┌─────────────┐  ┌─────────────┐
    │ 百炼 Agent  │  │ CKP API     │  │ 飞书机器人   │
    │ OpenAPI     │  │             │  │             │
    └─────────────┘  └─────────────┘  └─────────────┘
```

---

## 6. 数据模型（iteration_hub 新库）

### 6.1 核心表

```sql
-- 同步进来的负面反馈快照（ denormalized 便于研判）
feedback_item
  id, source_conversation_id, ask_content, answer_content,
  diss_reason, diss_time, department, chat_history_json,
  sync_batch_id, triage_status, created_at

-- 研判记录
triage_record
  id, feedback_item_id, label, note, triaged_by,
  assigned_role, assigned_user_id, created_at

-- 工单
work_order
  id, feedback_item_id, triage_record_id, type, assignee_id,
  status, due_at, submitted_content, completed_at

-- Prompt 版本
prompt_version
  id, name, content, status(draft/published), created_by

-- 回归测试集
regression_suite
  id, name, type(routing/rag), description

regression_case
  id, suite_id, feedback_item_id, input_question,
  expected_route / expected_answer, metadata_json

-- 回归运行
regression_run
  id, suite_id, prompt_version_id, status, pass_rate,
  started_at, finished_at, report_json

regression_result
  id, run_id, case_id, actual_output, passed, diff_json

-- 操作审计
audit_log
  id, user_id, action, entity_type, entity_id, detail_json, created_at

-- 用户（一期简单账号）
user
  id, username, password_hash, role, display_name, lark_open_id
```

### 6.2 与存量表关系

- `feedback_item.source_conversation_id` → `sys_conversation.conversation_id`
- 同步 Job 每周一 06:00 + 可手动触发
- **不写入** mindsearch 存量库

---

## 7. API 概要（REST）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 登录 |
| GET | `/api/feedback` | 负面反馈列表（筛选/分页） |
| GET | `/api/feedback/{id}` | 详情含对话上下文 |
| POST | `/api/feedback/sync` | 手动触发 PGSQL 同步 |
| POST | `/api/triage` | 提交研判（标签+分派） |
| GET | `/api/work-orders/mine` | 我的待办 |
| PATCH | `/api/work-orders/{id}` | 更新工单状态/提交内容 |
| GET/POST | `/api/prompts` | Prompt CRUD |
| POST | `/api/prompts/{id}/test` | 单条百炼调试 |
| GET/POST | `/api/regression/suites` | 测试集管理 |
| POST | `/api/regression/runs` | 启动批量回归 |
| GET | `/api/regression/runs/{id}` | 回归进度/报告 |
| GET | `/api/dashboard/stats` | 看板统计 |
| GET | `/api/reports/weekly` | 周报 |

完整 OpenAPI 由 FastAPI 自动生成：`/docs`

---

## 8. 前端页面结构

```
/login
/dashboard                          # 看板
/feedback                           # 负面反馈列表
/feedback/:id                       # 研判详情页（核心）
/work-orders                        # 工单中心（按角色过滤）
/prompts                            # Prompt 管理
/prompts/:id/debug                  # Prompt 调试
/regression                         # 回归测试集
/regression/runs/:id                # 回归报告
/reports                            # 周报历史
/settings                           # 用户/通知配置（Admin）
```

---

## 9. 分期交付计划

### 总览

| 期次 | 周期 | 主题 | 交付物 |
|------|------|------|--------|
| **P0** | 3 天 | 项目脚手架 & 基础框架 | 可运行前后端、Docker、CI 骨架 |
| **P1** | 1 周 | 数据同步 + 研判工作台 | 能看、能标、能分派 |
| **P2** | 1 周 | 工单流转 + 飞书通知 | 四角色协作闭环 |
| **P3** | 1.5 周 | 百炼调试 + 回归测试 | 一键批量复测 |
| **P4** | 3 天 | 报表 +  polish | 周报、Dashboard、上线 |

**合计约 4~5 周**（含联调缓冲）

---

### P0 — 脚手架（3 天）

**目标**：开发环境就绪，团队可并行开发。

| 任务 | 产出 |
|------|------|
| 初始化 FastAPI 工程结构 | `backend/` 目录、配置、健康检查 |
| 初始化 Vue3 + Vite 工程 | `frontend/` 目录、路由、Layout |
| Docker Compose | PG + Redis + backend + frontend |
| Alembic 初始迁移 | `user` 表 + 种子账号 |
| CI 骨架 | lint + typecheck |
| 环境变量模板 | `.env.example` |

**验收**：`docker compose up` 后访问前端看到登录页，调 `/api/health` 返回 200。

---

### P1 — 数据同步 + 研判工作台（1 周）

**目标**：Agent 负责人可在系统内完成日常研判，替代 Excel。

| 任务 | 产出 |
|------|------|
| PGSQL 只读连接 + 同步 Service | 拉取 `sys_diss` JOIN `sys_conversation` |
| `feedback_item` / `triage_record` 表 & API | CRUD |
| 研判列表页 | 筛选、分页、状态 Tab |
| 研判详情页 | 问答展示、标签选择、备注、分派 |
| 批量打标 | 多选 + 统一标签 |
| 操作审计日志 | 全程留痕 |

**验收**：
- 手动同步后列表展示上周点踩数据
- 打标后状态变为「已研判」，审计日志可查

---

### P2 — 工单流转 + 飞书通知（1 周）

**目标**：CKP / 业务 / Shiye 各有待办，SLA 催办生效。

| 任务 | 产出 |
|------|------|
| 工单状态机 + API | 创建/提交/验收/驳回 |
| 角色权限中间件 | 四类角色菜单隔离 |
| 各角色待办页 | CKP 样本页、业务 FAQ 表单、Shiye 入库确认 |
| 飞书 Webhook 通知 | 分派、逾期催办 |
| SLA 定时任务 | APScheduler 每日检查 |
| FAQ 标准模板 | 问题/答案/部门/场景/参考链接 |

**验收**：
- 标签=路由错误 → CKP 收到飞书 + 待办
- 业务提交 FAQ → Shiye 待办 → 标记入库 → Agent 负责人收到通知

---

### P3 — 百炼调试 + 批量回归（1.5 周）

**目标**：一键复测，显著降低验收工作量。

| 任务 | 产出 |
|------|------|
| 百炼 Agent API 封装 | createSession + run |
| Prompt 版本管理 + 单条调试页 | 修改前后对比 |
| 回归测试集 CRUD | 从研判案例一键加入 |
| 路由回归 Runner | 批量调用、对比期望路由 |
| RAG 回归 Runner | 批量问答、相似度/关键词判定 |
| 异步任务 + 进度 API | Redis 存状态 |
| 回归报告页 | 通过率、失败列表、回流按钮 |

**验收**：
- 选 20 条历史路由错误案例跑回归，输出准确率报告
- FAQ 上线后对应用例通过率提升可量化

---

### P4 — 报表 + 上线（3 天）

**目标**：周报自动化，生产可用。

| 任务 | 产出 |
|------|------|
| Dashboard 图表 | 点踩趋势、标签饼图、工单 SLA |
| 周报生成 | 汇总导出 Markdown/PDF |
| 数据导出 CSV | 全量/筛选导出 |
| Nginx 生产配置 | 静态资源 + 反代 |
| 部署文档 | 运维手册 |
| UAT 修复 | Bug fix |

**验收**：完整走通「点踩同步 → 研判 → 分派 → 整改 → 回归 → 周报」闭环。

---

## 10. 与飞书多维表格过渡期方案

| 阶段 | 策略 |
|------|------|
| P0~P1 并行 | 飞书表格继续用；本系统先做研判 |
| P2 | 飞书表格仅作备份导出 |
| P3+ | 本系统为主；可选 webhook 同步关键字段到飞书供管理层查看 |

---

## 11. 风险与依赖

| 风险 | 影响 | 缓解 |
|------|------|------|
| PGSQL 只读账号未开通 | 无法同步 | 提前申请 DBA 只读账号 |
| 百炼 API 限流 | 回归慢 | 并发控制 + 队列 |
| CKP 路由结果无标准 API | 路由回归不准 | 先用手工标注 expected_route |
| 业务人员不用系统 | 流转断裂 | 飞书卡片一键跳转 + 简化 FAQ 表单 |
| 一期无 SSO | 多账号管理 | 种子账号 + 二期 Azure AD |

---

## 12. 项目目录结构

```
iteration-hub/
├── docs/
│   └── PROJECT.md              # 本文档
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/                # 路由
│   │   ├── models/             # SQLAlchemy
│   │   ├── schemas/            # Pydantic
│   │   ├── services/           # 业务逻辑
│   │   ├── integrations/       # bailian, ckp, lark, pgsql_sync
│   │   └── tasks/              # 定时任务
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/              # 页面
│   │   ├── components/
│   │   ├── api/
│   │   ├── stores/
│   │   └── router/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 13. 验收标准（项目级）

- [ ] 100% 新增点踩数据 24h 内进入研判队列
- [ ] 研判 → 分派 → 工单完成 → 验收全链路线上化
- [ ] 批量回归 100 案例可一键执行并出报告
- [ ] 四类角色权限隔离正确
- [ ] 迭代周报自动生成，无需手工统计
- [ ] 全程操作可审计追溯

---

## 14. 下一步行动

1. **确认** PGSQL 只读账号 & 百炼 API Key 可用
2. **启动 P0**：运行 `docker compose up` 验证脚手架
3. **配置** `.env` 填入连接信息
4. **P1 优先**：同步 + 研判页（最快产生价值）
