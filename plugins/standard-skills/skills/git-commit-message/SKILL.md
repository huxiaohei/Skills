---
name: git-commit-message
description: Writes Conventional Commits messages from staged or unstaged git changes. Use whenever the user asks to commit, asks for a commit message, says "写个 commit"/"提交一下", or has changes they want described — even if they do not mention the commit format by name.
---

# git-commit-message

从实际的 diff 生成一条符合 Conventional Commits 规范的提交信息。

## 何时使用

- 用户说「提交一下」「写个 commit message」「帮我 commit」
- 用户改完代码问「这次改动怎么描述」
- 准备开 PR，需要一条能进 changelog 的标题

不适用：用户只是想看 `git status` 或 `git log`，不涉及写提交信息。

## 执行步骤

1. **看真实改动**，不要凭对话推测：

   ```bash
   git status --short
   git diff --cached --stat && git diff --cached
   ```

   如果暂存区是空的，改看 `git diff`，并在最后提醒用户还没 `git add`。

2. **判断改动的性质**。看的是「对使用者意味着什么」，不是「动了哪几行」。
   一次提交混了多种性质（既修 bug 又重构）时，先告诉用户建议拆成几个提交，
   给出拆分方案，再按用户的选择继续。

3. **按下面的格式写**，只输出信息本身，不要加解释性的前后缀。

4. **自检**：标题是否 ≤ 72 字符、是否用祈使句、type 是否选对、
   有没有把「怎么改的」写成了「为什么改」。不通过就重写。

## 输出格式

```
<type>(<scope>): <一句祈使句，说清做了什么>

<正文：为什么要改、影响了什么。每行 ≤ 72 字符，不超过 3 段。改动显而易见时可省略。>

<footer：BREAKING CHANGE: ... 或 Closes #123，没有就省略>
```

可用的 type：

| type | 用于 |
| --- | --- |
| `feat` | 新增功能 |
| `fix` | 修复 bug |
| `refactor` | 不改变外部行为的重构 |
| `perf` | 性能优化 |
| `docs` | 只改文档 |
| `test` | 只改测试 |
| `build` | 构建脚本、依赖 |
| `ci` | CI 配置 |
| `chore` | 其他杂项 |

`scope` 用模块或目录名，比如 `auth`、`api`、`scripts`；范围太散就省略。

## 示例

**示例 1**

输入：diff 显示 `auth/jwt.go` 新增了 token 刷新逻辑
输出：

```
feat(auth): 支持 access token 自动刷新

原来 token 过期后前端只能让用户重新登录。改为在过期前 5 分钟
用 refresh token 静默换取新的 access token。
```

**示例 2**

输入：diff 显示改了一行边界判断，`i <= len` 改成 `i < len`
输出：

```
fix(parser): 修正数组越界的边界判断

Closes #482
```

**示例 3**

输入：diff 显示删掉了一个公开导出的函数
输出：

```
refactor(api)!: 移除已废弃的 LegacyClient

BREAKING CHANGE: LegacyClient 已删除，改用 Client。
```

## 注意事项

- 标题写「做了什么」，正文写「为什么」。只复述 diff 的提交信息没有价值。
- 语言跟随仓库既有习惯：先看 `git log --oneline -20`，仓库里是英文就写英文。
- 除非用户明确要求，只输出信息、不代为执行 `git commit`。
