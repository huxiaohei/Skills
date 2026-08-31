---
name: skill-name-in-kebab-case
description: One sentence on what this skill does, followed by explicit trigger contexts. Use when the user mentions X, asks to do Y, or works with Z files — even if they do not name the skill. Keep it under 1024 characters and write it in English.
---

# Skill 名称

> 一句话说明这个 skill 解决什么问题、产出什么。

## 何时使用

- 用户说「……」
- 处理 `.xxx` 文件、或需要 …… 的时候

不适用的场景（避免误触发）：

- ……

## 前置条件

- 需要的工具 / 依赖 / 权限，例如 `python3`、某个 MCP、某个目录

## 执行步骤

1. **确认输入** —— 先弄清 ……，缺信息就先问，不要猜。
2. **执行** —— ……
3. **产出** —— 按下面的模板输出。
4. **自检** —— 检查 ……；不通过就回到第 2 步。

## 输出格式

固定使用下面的结构：

```markdown
# 标题
## 结论
## 依据
## 后续建议
```

## 示例

**示例 1**

输入：用户说「帮我 ……」
输出：……

## 注意事项

- 说明「为什么」而不是堆砌 MUST，模型照做的稳定性更高。
- 正文控制在 500 行以内；超了就把细节拆到 `references/` 并在此处指明何时去读。

## 参考资料

- `references/details.md` —— 需要 …… 时再读
