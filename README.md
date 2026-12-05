# 小熊 Obsidian 知识库构建器（xiaoxiong-obsidian-kb-builder）

一个 WorkBuddy / Claude 兼容的 Skill（Agent Skill 标准）：把一套已实测验证的 Obsidian 知识库格式，应用到任意科目——从课件 PPT **复刻**整套知识库，或在现有知识库上**新增**章节/知识点/单词。

面向使用者：完全看不懂英文课件、英语基础弱、考英文试的小白。每个知识点按「①原文·翻译·讲解 → ②易混点 → ③费曼讲解 → ④本节单词」四块展开，任何词都能点开看中文意思 + 音标。

在已有知识库上**新增**内容时，技能会强制扫描旧知识，建立新旧知识的可逆双链（新小节「🔗 关联旧知识」↔ 旧小节「🔗 延伸到新知识」），并同步 MOC、95 跨章概念、97 单词总表，新增内容不再是孤岛。

## 在任何 AI 里使用（3 步）

### 第 1 步：安装 Skill

**已装过本技能**：直接在输入框输入 `安装 xiaoxiong-obsidian-kb-builder` 或 `更新技能`，技能会自动从 GitHub 拉取更新（覆盖前备份）。

**全新 AI / 首次安装**，任选一种：

- **WorkBuddy**：把本仓库整个文件夹放到 `~/.workbuddy/skills/xiaoxiong-obsidian-kb-builder/`，重启或在技能列表刷新即可。
- **Claude Code / 其他支持 Agent Skill 的 AI**：把本仓库放到对应的 skills 目录（通常是项目 `.claude/skills/` 或用户级 `~/.claude/skills/`），目录名保持 `xiaoxiong-obsidian-kb-builder`。
- **通用**：直接把 `SKILL.md` 和 `references/`、`assets/`、`scripts/` 一起放到 AI 约定的技能目录。
- **一句话安装**：见 [`INSTALL.md`](INSTALL.md)，里面有带仓库地址的一句话提示词和自动安装脚本。

安装完建议让 AI 输入 `安装 xiaoxiong-obsidian-kb-builder` 验证一次，确认能自更新。

### 第 2 步：一句话触发

```
这是《计算机网络》的 5 份 PPT，按老规矩复刻，放到 D:\知识库\计算机网络
```
```
帮我在大数据知识库新增一章「排序算法」，资料在附件，知识库在 D:\个人知识库\...\1033 大数据管理
```

AI 会自动判断模式（复刻/新增），并**强制先问你存放位置**（没给完整路径不会动手）。

### 第 3 步：自动校验

每次生成或改动结束，AI 会运行：

```bash
python scripts/validate.py <知识库文件夹路径>
```

输出"全部通过 ✅"且 0 断链才算完成。

## 仓库结构

```
xiaoxiong-obsidian-kb-builder/
├── SKILL.md                          主入口：模式路由 + 强制确认存放位置 + 安装触发
├── INSTALL.md                        一句话跨 AI 安装说明
├── install.sh / install.ps1          自动安装脚本
├── references/
│   ├── format-constitution.md        格式宪法（含新旧知识双向关联规则）
│   ├── workflow-replicate.md         复刻流程（7 步）
│   ├── workflow-append.md            新增流程（3 场景 + 第 0.5 步关联旧知识）
│   └── workflow-install.md           安装/更新本技能流程
├── assets/
│   └── 99-提示词模板.md              通用母版（v9.0，含 {{占位符}}）
└── scripts/
    └── validate.py                   全量校验脚本
```

## 使用者只需提供的东西

1. **模式**：复刻 还是 新增（不说 AI 会问）。
2. **存放位置**：目标知识库的完整文件夹路径（必填，AI 会问）。
3. **资料**：PPT / 课件文件。
4. 可选：课程名、考试语言、单词量等偏好（默认纯小白 + 英文考试）。

## 校验脚本查什么

- 双链 0 断链（文件/标题/块锚点真实存在）
- 98 个知识点四块结构齐全有序
- 易混点每节非空
- 记忆卡格式 + 块锚点连续编号 + IPA 音标
- Callout 无紧邻合并、表格分隔行正确

## 实测基线

在原始的"1033 大数据管理"知识库上实测：11 文件、6974 双链、0 断链、98 节四块、763 记忆卡、0 格式错误。

## 许可与来源

从已完成的 1033 大数据管理知识库反推固化，version 8.0。可自由复制、修改、分享。
