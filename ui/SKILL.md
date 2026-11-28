---
name: ui
description: 按当前切片的 View Model 和单栈规范生成页面组件，严禁无脑通用表格
---

# ui：界面落地

## 输入
仅读取：当前切片的 `View Model` + `references/react-antd-pro.md` + `templates/pages.md`。

## 铁律
- **反通用表格**：严禁无脑生成“增删改查大表格”，交互必须严格匹配切片的 `View Model`。
- **单栈锁定**：严禁引入 `react-antd-pro.md` 之外的第三方 UI 库或自造基础组件。
- **状态完备**：必须显式处理 `loading`、`empty`、`error` 以及 `View Model` 中定义的所有禁用态。

## 输出
1. 先用 5 行以内文字说明页面布局与核心操作流。
2. 再输出符合模板规范的组件代码。

严禁修改当前切片目录之外的任何文件。
