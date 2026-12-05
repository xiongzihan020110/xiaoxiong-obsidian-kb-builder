# 一句话安装（给任何能执行终端命令的 AI）

## 已装过本技能：最短触发（推荐）

直接输入：

```text
安装 xiaoxiong-obsidian-kb-builder
```

或：

```text
更新技能
```

技能会自己从 GitHub 拉取并覆盖安装到当前 AI 的 skills 目录（覆盖前会备份），不需要你再贴仓库地址。

> 前提：那个 AI 里**已经装过**本技能（哪怕旧版本），这样它才能识别这句触发词。

## 全新 AI / 首次安装：安装 + 名称 + 地址

同样以「安装 xiaoxiong-obsidian-kb-builder」开头，只是多给一个仓库地址，让还没装过技能的 AI 也能找到来源。

### 推荐的一句话

```text
安装 xiaoxiong-obsidian-kb-builder，仓库地址 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git，装到当前 AI 的用户级 skills 目录，目录名保持 xiaoxiong-obsidian-kb-builder。不知道目录就先问我用哪种 AI。
```

### WorkBuddy 专用一句话

```text
安装 xiaoxiong-obsidian-kb-builder，仓库地址 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git，装到 WorkBuddy 用户级 skills 目录，装完确认 SKILL.md 存在。
```

### Claude Code / Cursor 等专用一句话

```text
安装 xiaoxiong-obsidian-kb-builder，仓库地址 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git，装到 ~/.claude/skills/xiaoxiong-obsidian-kb-builder（或项目 .claude/skills 下），装完确认 SKILL.md 存在。
```

## 如果 AI 只会搜索技能市场

WorkBuddy 内置的「技能安装器」只会搜索官方技能市场，**不会**从任意 GitHub 地址安装。此时请直接让 AI 执行终端命令：

```bash
git clone --depth 1 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git <你的AI技能目录>/xiaoxiong-obsidian-kb-builder
```

Windows PowerShell：

```powershell
git clone --depth 1 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git "$env:USERPROFILE\.workbuddy\skills\xiaoxiong-obsidian-kb-builder"
```

仓库里也附带了自动安装脚本：

- macOS / Linux / Git Bash：`bash install.sh`
- Windows PowerShell：`powershell -ExecutionPolicy Bypass -File install.ps1`

脚本会自动探测 WorkBuddy / Claude 的技能目录；探测不到时会打印提示并退出，不会乱写文件。

## 安装后验证

让 AI 运行：

```bash
python <技能目录>/xiaoxiong-obsidian-kb-builder/scripts/validate.py <你的知识库目录>
```

或简单确认：

```bash
test -f <技能目录>/xiaoxiong-obsidian-kb-builder/SKILL.md && echo OK
```

## 触发使用（安装完后）

```
这是《计算机网络》的 5 份 PPT，按老规矩复刻，放到 D:\知识库\计算机网络
```

AI 会自动进入「复刻」模式，并强制先问你存放位置。
