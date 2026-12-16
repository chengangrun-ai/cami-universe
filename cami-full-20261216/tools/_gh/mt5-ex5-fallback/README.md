# mt5-ex5-fallback

【MT5 EA 编译兜底】当 WorkBuddy 沙箱无法直接调用 MetaEditor64.exe 生成 .ex5 时（GUI 子模块缺失退出码 0xC0000139 / HTTPS 阻断安装包下载 / mt5ea.exe 需认证），改用「一键本地编译脚本」交付给用户桌面。触发词：编译 EA、生成 EX5、MetaEditor64 报错、0xC0000139、沙箱不能编译 MT5、mt5-staging 脚本。

## 📺 看看效果

![mt5-ex5-fallback](screenshots/hero.png)



## What This Does

【MT5 EA 编译兜底】当 WorkBuddy 沙箱无法直接调用 MetaEditor64.exe 生成 .ex5 时（GUI 子模块缺失退出码 0xC0000139 / HTTPS 阻断安装包下载 / mt5ea.exe 需认证），改用「一键本地编译脚本」交付给用户桌面。触发词：编译 EA、生成 EX5、MetaEditor64 报错、0xC0000139、沙箱不能编译 MT5、mt5-staging 脚本。

### Key Features

- 标准动作（按序尝试，失败即落兜底）
- 步骤 2：尝试直接调用 MetaEditor
- 步骤 3：写一键本地编译脚本
- 步骤 4：脚本投放位置（用户最易找到）
- 步骤 5：诚实告知 + 三种 backstop
- 关键反模式
- ❌ **不要掩饰**：用户说"在哪"的时候立刻要交付到桌面 / SendTo / 开始菜单
- ❌ **不要修改 .mq5 内容"凑合编译"**：源码逻辑编译失败和工具链失败是两码事，绝不混为一谈

## Installation

### WorkBuddy

```bash
git clone https://github.com/<you>/mt5-ex5-fallback.git ~/.workbuddy-ai/skills/mt5-ex5-fallback
pip install -r ~/.workbuddy-ai/skills/mt5-ex5-fallback/requirements.txt
```

### Claude Code / 其他 Agent

```bash
mkdir -p ~/.claude/skills/mt5-ex5-fallback
cp -R SKILL.md README.md requirements.txt scripts references \
      ~/.claude/skills/mt5-ex5-fallback/
```

把仓库链接丢给 agent，它会按 `SKILL.md` 加载所需文件。

## Usage

触发词：**编译 EA、生成 EX5、MetaEditor64 报错、0xC0000139、沙箱不能编译 MT5、mt5-staging 脚本**

```bash
ls "C:/Program Files/MetaTrader 5/MetaEditor64.exe" 2>/dev/null
cp <src>/XAUUSD_HF_MultiTF_EA.mq5 "<MT5>/MQL5/Experts/"
```

## Architecture

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 触发条件与流程 |

## Requirements

- Python 3.9+
- `pip install -r requirements.txt`

## Credits

Created by 公子 · [@你的GitHub](https://github.com/).

## 工具箱

<p>
  <a href="https://github.com/chengangrun-ai/agent-reach"><img src="https://raw.githubusercontent.com/chengangrun-ai/agent-reach/main/screenshots/hero.png" width="32%" alt="跨平台调研：13 个平台一次查完"></a>
  <a href="https://github.com/chengangrun-ai/cleanup-junk"><img src="https://raw.githubusercontent.com/chengangrun-ai/cleanup-junk/main/screenshots/hero.png" width="32%" alt="Windows 垃圾清理：先扫描再确认"></a>
  <a href="https://github.com/chengangrun-ai/mt5-ex5-fallback"><img src="https://raw.githubusercontent.com/chengangrun-ai/mt5-ex5-fallback/main/screenshots/hero.png" width="32%" alt="MT5 编译兜底：编不了就交脚本"></a>
  <a href="https://github.com/chengangrun-ai/camiai-programming-workflow"><img src="https://raw.githubusercontent.com/chengangrun-ai/camiai-programming-workflow/main/screenshots/hero.png" width="32%" alt="camiAI 编程全流程：五步到验收"></a>
</p>

> 四个工具，一个共同点：只读先行，动手前先给你看报告。

## License

MIT — Use it, modify it, share it.
