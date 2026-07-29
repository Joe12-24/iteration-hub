# Badcase 修复流转流程图

> MindSearch RAG 迭代管理 — 点踩 & 显示订阅 全链路  
> 版本：v1.0 · 2026-07-28

---

## 1. 角色说明

| 角色 | 职责摘要 |
|------|----------|
| **系统 / 大模型** | 每日拉取数据；对每条 badcase 做初判与分派建议 |
| **gaoju** | 点踩入口研判（意图 / 召回 / 总结）；统一跑批回归；转业务验收 |
| **jinjing** | 意图识别与 Domain 路由；有问题则修改意图领域，无问题则不改 |
| **Agent 负责人** | 改写、总结类问题自处理；进度管控 |
| **领域 Owner（6 个）** | IT · HR · Finance · Compliance · BISO · Procurement — 组织 FAQ 填入新字段 |
| **shiyu** | 将 FAQ 补充进百炼知识库，备注「已完成」 |
| **业务方** | 跑批通过后最终验收 |

---

## 2. 总览：每日采集 → 大模型分派 → 修复闭环 → 验收

```mermaid
flowchart TB
    subgraph daily["每日定时任务"]
        A1[(PGSQL 只读库)] --> A2["拉取 T-1 日数据"]
        A2 --> A3["点踩 sys_diss"]
        A2 --> A4["显示订阅 sys_subscribe"]
    end

    A3 --> B["进入 Badcase 池"]
    A4 --> B

    B --> C{"大模型初判<br/>分派建议"}
    C --> D["显示订阅分支"]
    C --> E["点踩分支"]

    D --> F["按订阅流程修复"]
    E --> G["按点踩流程修复"]

    F --> H["shiyu 入库 · 备注已完成"]
    G --> H

    H --> I["gaoju 统一跑批回归"]
    I --> J{"回归通过?"}
    J -->|否| G
    J -->|是| K["转业务方验收"]
    K --> L["关闭工单 · 计入统计"]

    subgraph dashboard["看板指标"]
        M1["Badcase 总量 / 按类型"]
        M2["每周 / 每月修复量"]
        M3["按人修复量 · SLA"]
    end

    L --> dashboard
    B --> dashboard
```

---

## 3. 显示订阅流程

> 数据源：`sys_subscribe`（低质量 / 需关注的订阅问答）

```mermaid
flowchart TD
    S0["显示订阅 Badcase 入池"] --> S1{"会话改写<br/>== 原始会话?"}

    S1 -->|是| S2["分派 → jinjing<br/>意图识别复核"]
    S1 -->|否| S3["按大模型建议<br/>或 gaoju 研判后分派"]

    S2 --> S4{"意图 / Domain<br/>是否有问题?"}
    S4 -->|有问题| S5["jinjing 修改意图领域"]
    S4 -->|没问题| S6["不改 Domain · 记录结论"]
    S5 --> S7
    S6 --> S7

    S7["分派 → 该领域知识 Owner"] --> S8["Owner 在新字段<br/>补充 FAQ 草稿"]
    S8 --> S9{"是否属于<br/>本领域?"}
    S9 -->|否| S10["转派 → 正确领域 Owner"]
    S10 --> S8
    S9 -->|是| S11["分派 → shiyu"]

    S11 --> S12["shiyu 补充进知识库"]
    S12 --> S13["备注：已完成"]
    S13 --> S14["进入跑批队列"]

    S3 --> S7
```

---

## 4. 点踩流程

> 数据源：`sys_diss` + 关联 `sys_conversation`

```mermaid
flowchart TD
    D0["点踩 Badcase 入池"] --> D1["分派 → gaoju<br/>（入口研判）"]

    D1 --> D2{"根因类型?"}

    D2 -->|意图识别| D3["分派 → jinjing"]
    D2 -->|召回 / 知识库| D4["分派 → 对应领域 Owner"]
    D2 -->|改写 / 总结| D5["Agent 负责人自处理"]

    D3 --> D6{"jinjing 结论"}
    D6 -->|Domain 需调整| D7["修改意图领域"]
    D6 -->|意图无误 · 缺知识| D4
    D6 -->|意图无误 · 非 KB| D5
    D7 --> D4

    D4 --> D8["Owner 在新字段<br/>组织 FAQ"]
    D8 --> D9{"领域归属<br/>是否正确?"}
    D9 -->|不属于本领域| D10["转派 → 其他领域 Owner<br/>IT / HR / Finance /<br/>Compliance / BISO / Procurement"]
    D10 --> D8
    D9 -->|归属正确| D11["分派 → shiyu"]

    D5 --> D12{"是否需要<br/>补充知识库?"}
    D12 -->|是| D4
    D12 -->|否| D13["自处理完成 · 待跑批"]

    D11 --> D14["shiyu 入库"]
    D14 --> D15["备注：已完成"]
    D15 --> D16["进入跑批队列"]

    D13 --> D16
```

---

## 5. 中间流转状态机（通用工单）

任意一条 badcase 在修复过程中，按以下状态流转；**每次转派留痕**（操作人、时间、备注）。

```mermaid
stateDiagram-v2
    [*] --> 待大模型分派: 每日同步入池

    待大模型分派 --> 待gaoju研判: 点踩
    待大模型分派 --> 待jinjing意图: 订阅且改写=原文
    待大模型分派 --> 待Owner补FAQ: 大模型直判缺知识

    待gaoju研判 --> 待jinjing意图: 意图识别问题
    待gaoju研判 --> Agent负责人处理: 改写/总结
    待gaoju研判 --> 待Owner补FAQ: 召回/缺知识

    待jinjing意图 --> 待Owner补FAQ: 确认缺知识
    待jinjing意图 --> Agent负责人处理: 非 KB 问题
    待jinjing意图 --> 待Owner补FAQ: 修改 Domain 后

    待Owner补FAQ --> 待Owner补FAQ: 跨领域转派
    待Owner补FAQ --> 待shiyu入库: FAQ 已填新字段

    Agent负责人处理 --> 待Owner补FAQ: 需补知识
    Agent负责人处理 --> 待跑批: 自处理完成

    待shiyu入库 --> 待跑批: 备注已完成

    待跑批 --> 待业务验收: gaoju 跑批通过
    待跑批 --> 待gaoju研判: 跑批失败 · 回流

    待业务验收 --> 已关闭: 验收通过
    待业务验收 --> 待gaoju研判: 验收不通过 · 回流

    已关闭 --> [*]
```

---

## 6. 大模型分派逻辑（建议规则）

```mermaid
flowchart LR
    subgraph input["输入特征"]
        I1["来源: 点踩 / 订阅"]
        I2["改写 vs 原文"]
        I3["点踩原因 / 订阅标签"]
        I4["当前 Domain / 路由 trace"]
        I5["召回片段 / 回答内容"]
    end

    input --> LLM["大模型研判"]
    LLM --> O1["建议责任方"]
    LLM --> O2["建议根因标签"]
    LLM --> O3["建议领域 Owner"]

    O1 --> R1["jinjing / gaoju / Owner / Agent负责人 / shiyu"]
    O2 --> R2["意图识别 / 召回 / 总结 / 缺知识 / 其他"]
    O3 --> R3["IT · HR · Finance · Compliance · BISO · Procurement"]
```

| 场景 | 大模型输出示例 | 首派对象 |
|------|----------------|----------|
| 订阅 + 改写=原文 | 意图待复核 | jinjing |
| 点踩 + 路由明显错误 | 意图识别 | gaoju → jinjing |
| 点踩 + 召回为空 / 答非所问 | 召回 / 缺知识 | gaoju → 领域 Owner |
| 点踩 + 回答冗长 / 偏题 | 总结 / 改写 | Agent 负责人 |
| Owner 填完 FAQ | 待入库 | shiyu |
| shiyu 入库完成 | 待回归 | gaoju 跑批 |
| 跑批通过 | 待验收 | 业务方 |

---

## 7. 六领域 Owner 路由

```mermaid
flowchart TB
    Q["待补 FAQ 的 Badcase"] --> P{"当前 Domain / 大模型建议"}

    P --> IT["IT Owner"]
    P --> HR["HR Owner"]
    P --> FIN["Finance Owner"]
    P --> COMP["Compliance Owner"]
    P --> BISO["BISO Owner"]
    P --> PROC["Procurement Owner"]

    IT & HR & FIN & COMP & BISO & PROC --> FAQ["在新字段填写 FAQ"]
    FAQ --> X{"归属是否正确?"}
    X -->|否| P
    X -->|是| SY["shiyu 入库"]
```

---

## 8. 看板指标设计

```mermaid
flowchart LR
    subgraph metrics["Dashboard 指标"]
        direction TB
        A["Badcase 总量"]
        B["按类型分布<br/>点踩 / 订阅 · 意图 / 召回 / 总结 / 缺知识"]
        C["每周修复量 · 按类型"]
        D["每月修复量 · 按类型"]
        E["每人修复量<br/>gaoju · jinjing · 各 Owner · shiyu · 业务"]
        F["在途 / 逾期工单"]
        G["跑批通过率"]
        H["业务验收通过率"]
    end

    POOL[(Badcase 池)] --> metrics
    DONE[(已关闭工单)] --> metrics
```

| 指标 | 说明 |
|------|------|
| Badcase 总量 | 当前 open + 历史 closed |
| 按类型 | 点踩 vs 订阅；根因：意图 / 召回 / 总结 / 缺知识 |
| 周 / 月修复量 | 按 `已关闭` 时间聚合，可下钻类型 |
| 每人修复量 | 按最后处理人或关单责任人统计 |
| SLA | 超期未处理标红 + 飞书催办 |

---

## 9. 端到端时序（单条 Badcase 示例）

以 **点踩 → 意图无误但缺知识 → Owner 补 FAQ → shiyu 入库 → 跑批 → 验收** 为例：

```mermaid
sequenceDiagram
    participant PG as PGSQL
    participant SYS as 迭代 Hub
    participant LLM as 大模型
    participant GJ as gaoju
    participant JJ as jinjing
    participant OW as 领域 Owner
    participant SY as shiyu
    participant BIZ as 业务方

    PG->>SYS: T-1 点踩数据同步
    SYS->>LLM: 请求初判分派
    LLM-->>SYS: 建议 → gaoju
    SYS->>GJ: 工单待办
    GJ->>GJ: 研判：召回问题 · 缺知识
    GJ->>SYS: 转派 → BISO Owner
    SYS->>OW: 工单待办
    OW->>SYS: 新字段填写 FAQ
    OW->>SYS: 转派 → shiyu
    SYS->>SY: 工单待办
    SY->>SY: 补充进百炼知识库
    SY->>SYS: 备注已完成
    SYS->>GJ: 进入跑批队列
    GJ->>GJ: 统一批量回归
    GJ->>SYS: 跑批通过
    SYS->>BIZ: 转业务验收
    BIZ->>SYS: 验收通过 · 关单
    SYS->>SYS: 更新看板统计
```

---

## 10. 与系统模块映射（Iteration Hub）

| 流程节点 | 系统模块 | 备注 |
|----------|----------|------|
| 每日拉取 | M1 数据采集 | `sys_diss` + `sys_subscribe` |
| 大模型分派 | M2 研判 + 百炼 API | 自动建议 + 人工可改 |
| 工单流转 | M3 工单 | 状态机 + 飞书通知 |
| FAQ 新字段 | M3 / 业务工单模板 | Owner 填写 |
| shiyu 入库 | M3 + 百炼 OpenAPI | 备注已完成 |
| gaoju 跑批 | M4 批量回归 | 一键复测 |
| 业务验收 | M3 终态 | `accepted` |
| 看板 | M6 Dashboard | 总量 / 类型 / 周月 / 按人 |

---

## 11. 后续可细化项

- [ ] 大模型分派 Prompt 与五类标签 / 六领域映射表
- [ ] 「改写 == 原文」判定规则（字符串归一化 or 语义相似度）
- [ ] 跨领域转派次数上限与升级机制（避免 ping-pong）
- [ ] 跑批失败自动回流到哪一节点
- [ ] 业务验收不通过的回流策略
