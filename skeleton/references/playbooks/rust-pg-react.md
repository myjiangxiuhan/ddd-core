# Playbook: Rust (Axum) + PostgreSQL + Redis + React (TS)

> **用法**：本文件为个人技术栈经验包，不修改通用流程技能。启动新后端/全栈项目进入 `skeleton` 阶段时，挂载本文件生成 `docs/skeleton.md` 与初始 `docs/adr/`，再按当前项目微调。

## 1. PostgreSQL 与数据边界
- **无物理外键**：不建 `FOREIGN KEY` 约束，仅保留逻辑关联列（如 `user_id`）并建普通索引/唯一约束。
- **跨模块禁 JOIN**：同限界上下文（`mod-*`）内允许 ≤ 2 张表走索引的 JOIN；严禁跨模块 JOIN，跨模块数据通过 Port 接口获取。
- **并发与锁序**：
  - 账本/配额/资金类绝对一致性，必须使用数据库锁（行锁 `FOR NO KEY UPDATE` 或乐观锁 `version`），禁止仅靠 Redis 锁兜底。
  - 多表写事务必须遵守全局统一锁序（默认：先锁父聚合根，再锁子记录），且事务内严禁包含外部网络/文件 IO。
  - 后台清理/批处理任务必须拆为小事务，配合 `FOR UPDATE SKIP LOCKED` 防止与在线业务互锁。
- **字段与索引规范**：
  - 时间一律使用 `TIMESTAMPTZ`（底层存 UTC），禁用无时区 `TIMESTAMP`。
  - 主键优先 `UUIDv7` 或雪花 `BIGINT`，大表禁用随机 `UUIDv4`。
  - 配额、金额统一用 `BIGINT` 存最小单位（字节/分），禁用 `FLOAT`/`DOUBLE`。
  - 软删除表的唯一约束使用部分唯一索引：`CREATE UNIQUE INDEX ... WHERE deleted_at IS NULL`。
  - 深分页禁用 `OFFSET`，统一使用游标分页。

## 2. Redis 规范
- **职责定位**：仅用于缓存、限流、防重点击、跨服务互斥；不承担最终一致性账本职责。
- **TTL 与防雪崩**：所有 Key 必须设置 TTL；批量写入缓存时给 TTL 加随机抖动。
- **命名与安全**：统一冒号分段 `{模块}:{实体}:{id}`；生产环境严禁 `KEYS *`、`SMEMBERS`、`HGETALL`，一律用 `SCAN` 家族替代。

## 3. Rust 后端与 API 契约
- **错误处理**：生产代码零 `.unwrap()` / `.expect()`，统一用 `?` 传播；`mod-*` 业务切片用 `thiserror` 定义纯业务错误枚举，`anyhow` 仅限启动入口或脚本。
- **Tokio 异步红线**：严禁将 `std::sync::MutexGuard` 跨越 `.await` 持有；CPU 密集型任务与同步文件 IO 必须放入 `tokio::task::spawn_blocking`。
- **类型安全**：核心实体 ID 使用 Newtype 包装（如 `UserId(i64)`、`FolderId(i64)`）。
- **横切架构**：鉴权用 Axum `Extractor`；审计与日志用外层 `Tower` / Axum `Middleware` 非阻塞采集；事务收敛在 `infra-pg` 的 Port 实现内部显式 `sqlx::Transaction`。
- **API 契约（SSOT）**：JSON 统一 `camelCase`，时间 ISO-8601 UTC，超 JS 安全整数（`2^53 - 1`）的 ID 转 `String`；统一外层 `{ "code": <u32>, "msg": "<string>", "data": <T | null> }`，错误码按 `mod-*` 划号段；`app-server` DTO 用 `ts-rs` 导出 `.ts` 类型，前端严禁手写后端接口类型。

## 4. TypeScript 与 React 前端
- **TS 编译红线**：开启 `strict: true` 与 `noUncheckedIndexedAccess: true`；禁用 `any`（外部数据用 `unknown` + 校验）；优先用联合类型替代 `enum`。
- **状态分层**：服务端数据一律交给 TanStack Query 管理，严禁手写 `useEffect + useState` 拉接口；纯前端 UI 状态用 `useState` 或 Zustand。
- **渲染与副作用**：派生状态在渲染阶段同步计算，禁止用 `useEffect` 触发多余 `setState`；异步搜索/切页处理竞态（`AbortController`）；列表 `key` 严禁用数组下标 `index`。
- **组件边界**：切片内聚，组件默认放 `src/features/<slice>/`，仅被 3 个以上切片稳定复用时抽离至共享组件目录。
