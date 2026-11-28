# Playbook: .NET + ABP Framework + EF Core + React (TS)

> **用法**：本文件为企业级后台技术栈经验包，不修改通用流程技能。启动新项目进入 `skeleton` 阶段时，挂载本文件生成 `docs/skeleton.md` 与初始 `docs/adr/`，再按当前项目微调。

## 1. 数据库与 EF Core 边界
- **聚合根解耦**：聚合根之间只存 `Guid` 外键 ID，严禁配置跨聚合的 EF Core 导航属性与跨模块物理外键。
- **跨模块禁 JOIN**：同模块内允许走索引的 LINQ Join；严禁跨 ABP Module 直接查表或 JOIN，跨模块通过 `AppService` / `IDistributedEventBus` 交互。
- **主键与软删除**：主键统一使用 ABP `IGuidGenerator.Create()`（有序 GUID）；软删除/多租户联合唯一索引必须带过滤条件（如 `WHERE "IsDeleted" = false`）。
- **并发与事务红线**：账本/库存/配额类实体实现 `IHasConcurrencyStamp`（乐观锁）；跨实例互斥用 `IDistributedLockProvider`（Redis）；多表写遵守先父后子锁序；严禁在 `IUnitOfWork` 事务内调用外部 HTTP/文件 IO。
- **EF Core 性能铁律**：只读查询加 `.AsNoTracking()` 并直接 `.Select(...)` 投影为 DTO；严禁将 `IQueryable` 暴露到 `Application` 层之外；深分页用游标分页替代大 `Skip(N)`。

## 2. ABP 架构约束
- **领域模型防贫血**：核心不变量收敛在聚合根内部方法（`private set`），跨聚合规则入 `DomainService`，严禁在 `AppService` 直接篡改实体属性。
- **显式映射**：优先手写静态扩展方法或 Mapperly，避免 AutoMapper 运行时反射漏配。
- **UoW 显式控边界**：只读或含外部 IO 的 `AppService` 标注 `[UnitOfWork(IsDisabled = true)]`，仅落库时通过 `IUnitOfWorkManager.Begin` 开启最小事务。
- **事件总线**：跨模块联动统一使用 `IDistributedEventBus` + Transactional Outbox/Inbox。
- **显式控制器**：对外严格契约优先在 `HttpApi` 层显式编写 Controller。

## 3. .NET / C# 编码与 API 契约
- **编译器严格模式**：所有 `.csproj` 开启 `<Nullable>enable</Nullable>` 与 `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`。
- **异步红线**：透传 `CancellationToken`；生产代码严禁 `.Result` / `.Wait()`。
- **统一业务异常与权限**：业务校验失败抛 `BusinessException(DomainErrorCodes.Xxx)`；写操作显式标注 `[Authorize(Permissions.Xxx)]`；大字段加 `[DisableAuditing]`。
- **API 契约（SSOT）**：以 `Application.Contracts` DTO + OpenAPI 为唯一真相源，前端通过 `openapi-typescript` / `orval` 或 `abp generate-proxy` 生成类型与客户端，严禁手写后端 DTO。

## 4. React / Ant Design Pro 前端配合
- **TS 与状态分层**：开启 `strict: true` 与 `noUncheckedIndexedAccess: true`；服务端数据统一交给 TanStack Query，严禁 `useEffect + useState` 手写拉数。
- **权限同源**：前端按钮级权限与后端 `Permissions` 常量严格同名。
- **切片内聚**：业务页面与专属组件收敛在 `src/features/<slice>/`，仅被 3 个以上切片稳定复用时抽离。
