# 页面模板

结构清单，不是源码。复制结构，不复制实现。

## 列表页

```text
ProLayout
└── PageContainer (title, breadcrumb)
    ├── ProTable
    │   ├── 工具栏: 新建 → ProForm 抽屉
    │   ├── 列: 显示词取自 docs/domain.md
    │   ├── 行操作: 编辑 / 删除（按视图状态禁用）
    │   └── 请求: request(params) → 列表接口，params 来自 URL
    └── 抽屉: ProForm
        ├── 字段与契约一致
        ├── 提交成功 → 关闭并刷新当前页
        └── 提交失败 → 行内错误，不关闭
```

| 状态 | 表现 |
| --- | --- |
| 加载 | `ProTable` loading |
| 空 | `ProTable` 空态 + 新建入口 |
| 错误 | 错误提示 + 重试 |
| 无权限 | 操作列隐藏，页面只读 |

## 表单页

```text
ProLayout
└── PageContainer
    ├── StepsForm（多步）或 ProForm（单页）
    ├── 草稿: URL 或后端草稿，不存组件内临时副本
    └── 提交: 成功 → 详情页；失败 → 保留输入并标出字段
```

| 状态 | 表现 |
| --- | --- |
| 校验失败 | 字段级 help，焦点落到第一个错误字段 |
| 提交中 | 按钮 loading，禁止重复提交 |
| 冲突 | 服务端返回的冲突字段就地提示 |
