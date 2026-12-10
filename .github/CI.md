# frappecn/frappe 的持续集成

`frappecn/develop` 用于同步官方 `frappe/frappe` 的 `develop`。`develop` 用于本地开发，贡献者的 PR 以它为目标分支。提交标题使用 Conventional Commits 的英文前缀和中文描述，例如 `fix: 修正工作区菜单的简体中文译文`。

## 检查 PR

在 PR 的 **Checks** 中确认实际执行的作业和结果。Server、UI 和 Linters 的工作流文件保存在 [workflows](workflows/) 中。

需要扩大测试范围时，可在 PR 上添加以下标签并重新运行对应的工作流。测试计划会重新读取标签。

| 标签 | 工作流 |
| --- | --- |
| `run-full-ci` | Server 和 UI |
| `Run Server Tests` | Server |
| `Run UI Tests` | UI |

## 上游自动化

[upstream-workflows](upstream-workflows/) 保留官方仓库的工作流配置作为参考。这个目录里的工作流不会被 GitHub Actions 执行。

其中包括依赖官方账号、机器人、Crowdin 项目、发布分支的任务，以及使用 `pull_request_target` 的自动审阅、标签和状态更新任务。本仓库的 PR 由维护者审阅。需要发布或同步翻译时，先针对本仓库配置相应的目标和权限，再启用相关工作流。
