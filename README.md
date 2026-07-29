# Iteration Hub — MindSearch RAG 迭代管理后台

RAG+Agent 日常迭代全流程管理系统：对接 PGSQL 存量点踩数据、阿里百炼 API、飞书通知，支持研判分派、工单流转、批量回归测试。

## 文档

- [项目书（需求 / 架构 / 分期计划）](docs/PROJECT.md)

## 技术栈

- **Frontend**: Vue 3 + Vite + TypeScript + Element Plus
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + Alembic
- **Database**: PostgreSQL（只读 mindsearch + 独立 iteration_hub）
- **Cache**: Redis

## 快速开始

```bash
# 1. 复制环境变量
cp .env.example .env
# 编辑 .env 填入 PGSQL、百炼、飞书等配置

# 2. 启动全部服务
docker compose up -d

# 3. 访问
# 前端: http://localhost:5173
# API:  http://localhost:8000/docs
# 默认账号: admin / changeme（首次启动后请修改）
```

## 本地开发（不用 Docker）

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## 分期概览

| 期次 | 内容 |
|------|------|
| P0 | 脚手架、Docker、基础框架 |
| P1 | PGSQL 同步 + 研判工作台 |
| P2 | 工单流转 + 飞书通知 |
| P3 | 百炼调试 + 批量回归 |
| P4 | 报表 Dashboard + 上线 |

详见 [docs/PROJECT.md](docs/PROJECT.md)。
