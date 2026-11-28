# AGENTS.md

## 铁律（最高优先级）
1. **单阶段隔离**：当前处于哪个阶段，只读对应目录的 `SKILL.md`，禁止加载其他阶段规则。
2. **禁止偷跑**：未收到用户明确“确认/通过”前，严禁进入下一阶段，严禁提前写代码。
3. **切片隔离**：写代码时，只允许修改当前切片目录内的文件，禁止跨切片改代码。

## 阶段路由
- 需求模糊 → 读 `grilling/SKILL.md` → 产出 `docs/spec.md`
- 边界已定 → 读 `domain/SKILL.md` → 产出 `docs/domain.md`
- 搭建骨架 → 读 `skeleton/SKILL.md` → 产出 `docs/skeleton.md` 并跑通空壳闭环
- 拆解功能 → 读 `slices/SKILL.md` → 产出 `docs/slices.md`
- 画界面   → 读 `ui/SKILL.md`（仅加载 `references/react-antd-pro.md`）
- 写代码   → 读 `deliver/SKILL.md`（按单步 TDD 执行）
- 架构体检 → 读 `improve/SKILL.md`（代码变乱/难改时触发，只读不改）
- 踩坑复盘 → 读 `retro/SKILL.md`（AI 改错/漂移后触发，沉淀硬规则）
