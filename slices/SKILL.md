---
name: slices
description: 基于 docs/domain.md 拆分垂直切片、标记 HITL/AFK 并定义 View Model，写入 docs/slices.md
---

# slices：垂直切片拆分

## 输入
仅读取 `docs/domain.md`。

## 动作
按“独立业务用例”拆分垂直切片（如 `features/upload_init/`），**禁止按 Controller/Service/DAO 分层**。

## 必须按以下模板输出到 `docs/slices.md`

每个切片必须包含以下 5 项：
1. **切片名称与目录**：`features/<name>/`
2. **介入标签**：
   - `[HITL]`（涉及核心业务取舍/复杂交互，必须人工逐步确认）
   - `[AFK]`（规则已锁死，AI 可独立写完并跑通测试）
3. **输入与输出**：一句话说清入参和结果。
4. **关联不变量**：本切片必须守住 `domain.md` 里的哪几条铁律。
5. **View Model（界面状态映射）**：
   | 业务状态 | 界面展示什么 | 禁用/隐藏哪些操作 |
   | :--- | :--- | :--- |

输出完毕后立刻停止，等待用户指定先做哪个切片。禁止直接写代码。
