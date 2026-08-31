# Skills

一套标准化的 Claude Skills 集合，按 Claude Code 插件市场（plugin marketplace）的形式组织，
既能一键分发给团队，也能软链到本地直接用。

## 目录结构

```
.
├── .claude-plugin/
│   └── marketplace.json          # 市场清单，登记本仓库提供的插件
├── plugins/
│   └── standard-skills/          # 一个插件 = 一组 skill
│       ├── .claude-plugin/
│       │   └── plugin.json       # 插件清单
│       └── skills/
│           └── git-commit-message/
│               └── SKILL.md      # 一个 skill
├── templates/
│   └── skill-template/SKILL.md   # 新建 skill 的模板
├── scripts/
│   ├── new_skill.py              # 从模板生成新 skill
│   ├── validate.py               # 校验清单与所有 SKILL.md
│   └── install.sh                # 软链到 ~/.claude/skills
├── .github/workflows/validate.yml
└── CONTRIBUTING.md               # 编写规范
```

## 安装

### 方式一：作为插件市场（推荐，便于分发）

在 Claude Code 里：

```
/plugin marketplace add huxiaohei/Skills
/plugin install standard-skills@huxiaohei-skills
```

本地开发时也可以直接指向工作区：

```
/plugin marketplace add /Users/liuhu/Documents/github/Skills
```

### 方式二：软链到本地（推荐，便于边改边试）

```bash
bash scripts/install.sh              # 全部
bash scripts/install.sh my-skill     # 单个
bash scripts/install.sh --list       # 看看有哪些
bash scripts/install.sh --uninstall  # 撤掉
```

软链意味着改完 `SKILL.md` 立刻生效，新开一个会话就能试。

## 新增一个 skill

```bash
python3 scripts/new_skill.py my-skill
# 编辑 plugins/standard-skills/skills/my-skill/SKILL.md
python3 scripts/validate.py
bash scripts/install.sh my-skill
```

写法规范见 [CONTRIBUTING.md](CONTRIBUTING.md)。最关键的一条：**frontmatter 里的
`description` 是唯一的触发依据**，必须同时写清「做什么」和「什么时候用」，而且要写得主动
一点 —— 模型天然倾向于少触发 skill。

## 校验

```bash
python3 scripts/validate.py           # 报错 + 警告
python3 scripts/validate.py --strict  # 警告也算失败（CI 用的就是这个）
```

CI 在每次 push 和 PR 时跑同样的检查。

## 现有 skill

| skill | 插件 | 作用 |
| --- | --- | --- |
| `git-commit-message` | standard-skills | 从 diff 生成 Conventional Commits 提交信息 |
| `shuo-ren-hua` | standard-skills | 按听众（爸妈 / 老板 / 设计师 / 工程师）调整讲法，用大白话中文解释任何东西 |

## License

MIT
