# React + Ant Design 单栈规范

版本以项目 `package.json` 为准；本文件不提供版本矩阵。

## 页面形态

| 形态 | 主组件 | 适用 |
| --- | --- | --- |
| 列表页 | `ProLayout` + `ProTable` + 抽屉 `ProForm` | 增删改查、筛选、分页 |
| 表单页 | `ProForm` / `StepsForm` | 创建、编辑、分步录入 |
| 详情页 | `ProDescriptions` + `ProCard` | 只读展示 |
| 看板 | `ProCard` + `Statistic` | 聚合指标 |

## 组件选择顺序

1. 已有项目模板里的结构
2. antd 基础组件
3. ProComponents（`ProTable`、`ProForm`、`ProDescriptions`、`ProCard`、`ProSkeleton`）
4. 已有领域组件
5. Hook 或纯函数适配器
6. 新建共享组件（只在第二个真实调用方出现后）

## 状态

- 服务端数据只存一份，不复制进 `useState`。
- 筛选、分页、排序、选中项进 URL；刷新和分享后能复原。
- 加载、空态、错误用 `ProTable` / `ProSkeleton` 内建，不自造骨架。
- 校验走 `ProForm` rules，不重复写第二份前端校验。
- 不可逆操作二次确认，文案写清对象和后果。

## 主题与布局

- 颜色、字号、圆角通过 `ConfigProvider` 的 token / algorithm 覆盖；组件里不写十六进制色值。
- 语义色用 `colorError`、`colorSuccess`、`colorWarning`、`colorPrimary`，不用品牌色硬编码状态。
- 页面结构固定在 `ProLayout` 内；页面只声明标题、面包屑和内容区，不改全局外壳。
- 深色或品牌主题是项目级覆盖，写进 `docs/skeleton.md`，不在页面里局部改。

## 可访问性底线

- 每个输入有可见 label；错误信息用 `Form.Item` 的 help，不只用红框。
- 键盘可达，焦点可见；弹层关闭后焦点回到触发点。
- 正文对比度不低于 4.5:1；不只靠颜色表达状态，配文字或图标。

## 禁止

- 手写表格分页、排序、筛选状态。
- 自造 Modal / Drawer / Notification 取代 antd 组件。
- 复制 ProComponents 或模板源码进项目。
- `any`、`dangerouslySetInnerHTML`、内联魔法色值。
- 在组件里写 SQL、拼接口路径或判断业务规则。
