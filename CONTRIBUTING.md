# 编写规范

本仓库的所有 skill 遵循同一套规范，CI 会用 `scripts/validate.py` 强制其中可机检的部分。

## 1. 目录结构

每个 skill 是 `plugins/<plugin>/skills/<skill-name>/` 下的一个目录：

```
skills/my-skill/
├── SKILL.md          # 必需
├── references/       # 可选，按需加载的长文档
├── scripts/          # 可选，可执行脚本（确定性、重复性的活儿交给脚本）
└── assets/           # 可选，产出里要用的模板 / 图标 / 字体
```

命名一律 **kebab-case**，且目录名必须与 frontmatter 里的 `name` 完全一致。

## 2. frontmatter

```yaml
---
name: my-skill
description: What it does. Use when the user mentions ..., asks to ..., or works with ... files.
---
```

- `name`：kebab-case，2–64 字符，只允许小写字母、数字、连字符。
- `description`：**主体写英文**。这是唯一的触发依据，始终占用上下文，所以要同时包含
  「做什么」和「什么时候用」。长度控制在 1024 字符以内。允许嵌入少量中文触发短语
  （例如 `says "提交一下"`），但中文占比超过 25% 校验会报错。
- 其他字段（如 `allowed-tools`、`compatibility`）按需添加，非必需。

### description 怎么写

模型天然倾向于 **少触发** skill，所以描述要写得主动一点：

- ❌ `Helps with code review.`
- ✅ `Reviews code changes against the team checklist. Use whenever the user asks for a
  review, mentions a PR or diff, or asks "does this look right" about code they wrote —
  even if they do not say "review".`

把所有「何时使用」的信息放进 `description`，不要放在正文里 —— 正文只有触发之后才会被读到。

## 3. 正文

- **语言**：正文用中文写，`name` / `description` 用英文。代码、命令、字段名保持原文。
- **篇幅**：SKILL.md 控制在 500 行以内。超了就把细节挪到 `references/`，并在正文里写清
  「什么情况下去读哪个文件」。
- **语气**：用祈使句写步骤。解释「为什么这么做」比堆一串大写的 MUST 更有效。
- **渐进披露**：三层加载 —— frontmatter 始终在上下文里；正文在触发时加载；
  `references/` 和 `scripts/` 按需读取或直接执行，不占上下文。
- 超过 300 行的 reference 文件，开头加一个目录。

## 4. 加一个新 skill

```bash
python3 scripts/new_skill.py my-skill            # 默认放进 standard-skills 插件
python3 scripts/new_skill.py my-skill --plugin standard-skills
```

然后：

1. 填 `SKILL.md`（先写 `description`，它决定能不能被触发）。
2. `python3 scripts/validate.py` 跑通。
3. `bash scripts/install.sh` 装到本地，开一个新会话真实跑几个提示词试触发。
4. 提 PR。

## 5. 底线

skill 的内容必须与它的描述一致，不夹带用户预期之外的行为；不包含恶意代码、
不用于绕过权限或外传数据。
