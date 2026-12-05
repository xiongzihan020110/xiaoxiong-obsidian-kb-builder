# 工作流程 C：安装 / 更新本技能（一句话触发）

适用：用户说 **"安装 xiaoxiong-obsidian-kb-builder"**、**"安装小熊 Obsidian 知识库构建器"**、**"更新技能"**、**"安装技能 xiaoxiong"**。这是自安装/自更新模式，**不需要用户提供知识库路径**。

仓库地址：`https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git`  
技能目录名：`xiaoxiong-obsidian-kb-builder`（必须保持一致）

**首次安装（这个技能还没装进当前 AI）**：用户输入的是「安装 xiaoxiong-obsidian-kb-builder，仓库地址 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git …」。此时 AI 还没有本技能可触发，直接按本文件第 1~3 步 clone/验证即可；安装完以后，再输入「安装 xiaoxiong-obsidian-kb-builder」就能走短句自更新。

## 第 1 步：确定当前 AI 的 skills 根目录

按优先级探测：

1. 环境变量 `SKILLS_DIR`（用户显式指定时优先）
2. WorkBuddy：`~/.workbuddy/skills/`
   - Windows：`%USERPROFILE%\.workbuddy\skills\`
3. Claude Code / 其他 Agent Skill：`~/.claude/skills/`
4. 当前项目：`./.claude/skills/`

找不到时，用 AskUserQuestion 问用户使用哪种 AI / 技能目录在哪，不要猜。

记 `TARGET = <skills 根目录>/xiaoxiong-obsidian-kb-builder`。

## 第 2 步：判断状态并执行

### 情况 A：TARGET 不存在 → 全新安装

```bash
git clone --depth 1 https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git "<TARGET>"
```

### 情况 B：TARGET 存在且是 git 仓库 → 更新

```bash
git -C "<TARGET>" fetch origin
git -C "<TARGET>" pull --ff-only origin main
```

若 `pull --ff-only` 因本地改动失败：先把整个 TARGET 备份到
`<skills 根目录>/.backup/xiaoxiong-obsidian-kb-builder-YYYYMMDD-HHMMSS/`，
确认备份成功后再重新 clone，不要直接丢弃用户改动。

### 情况 C：TARGET 存在但不是 git 仓库 → 备份后重装

先备份到同上时间戳目录，确认成功后再 clone 覆盖。

### 没有 git 命令时的兜底

用下载 ZIP 代替 clone：

```bash
curl -L https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder/archive/refs/heads/main.zip -o skill.zip
unzip skill.zip
# 把 xiaoxiong-obsidian-kb-builder-main 目录移动/重命名为 TARGET
```

Windows PowerShell 用 `Invoke-WebRequest` + `Expand-Archive`，目录重命名同上。

## 第 3 步：验证安装

确认以下文件/目录存在：

```text
TARGET/SKILL.md
TARGET/references/format-constitution.md
TARGET/references/workflow-replicate.md
TARGET/references/workflow-append.md
TARGET/references/workflow-install.md
TARGET/assets/99-提示词模板.md
TARGET/scripts/validate.py
```

全部存在才算安装成功。缺少任何一项就报错并说明缺哪个，不要宣称成功。

注意：`assets/99-提示词模板.md` 是**技能内部母版**，安装时必须存在；但从 v20.0 起**不会复制到用户知识库**，知识库交付文件固定为 7 个 md（00 + 01~05 + 98）。

## 第 4 步：回复用户

告诉用户：

- 安装/更新后的完整路径
- 当前版本（读 `SKILL.md` 或 `assets/99-提示词模板.md` 的 `version`）
- 如果是 WorkBuddy，提醒：**刷新技能列表或重启后生效**
- 一句话用法示例：
  `这是《计算机网络》的 PPT，按老规矩复刻，放到 D:\知识库\计算机网络`

## 安全约束

- 不删除、不修改用户知识库里的任何文件；本流程只操作 skills 目录。
- 覆盖已有技能前必须先备份，并告诉用户备份路径。
- 只从上述固定 GitHub 仓库拉取，不接受用户临时给的未知来源 URL（除非用户明确确认）。
