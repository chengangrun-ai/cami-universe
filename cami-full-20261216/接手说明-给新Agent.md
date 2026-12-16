# 接手说明 · 给新 Agent

> 写于 2026-11-21 上午，中午更新（第七轮已做完）。原 Ds4.1 因额度用完交接，**别从头猜，按本文走**。

## 0. 一句话现状

`数字宇宙/` 单文件站点：**功能全通（67 条自测全 PASS）、本地能跑、未发布、旧站没动**。
已做完 **第七轮**（机械星脚下纵深 / 小人正面特写 / 书架底部提示），**现在停在「等审查 + 等用户拍板下一轮」**。

**当前分工**（别搞混）：
- 执行侧 = **WorkBuddy 里的混元（Hunyuan）**，在这台电脑上改 `数字宇宙/index.html`
- 审查侧 = **Qwen4**（另一个账号），只出结论和坏行表，不改代码
- 判定权 = 用户；发布也必须用户点头

## 1. 先认两个项目，别改错

| 项目 | 路径 | 状态 |
|---|---|---|
| 旧站 | `C:\Users\Administrator\Desktop\vibe C工作项目\个人展示网站` | **已上线**（豆包 app_17jdwc4vhu7），15 表情。**红线：一个字都不许动** |
| 新宇宙 | `C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站` | 本地跑通、未发布。**要干的活全在这里** |

- 入口：`数字宇宙/index.html`（单文件，CSS/JS 内联，260 KB）
- 路由：`#/` 封面 → `#/library` 书架 → `#/planet/machine|creative|knowledge` → `#/orbit` 轨道
- 必读文档（按顺序）：本文 → `宇宙总进度与审查.md`（审查总纲+坏行表+第10节星球新定调）→ `宇宙交接.md`（逐轮记录，写到第五轮）→ `宇宙第一阶段方案.md`（1~16 节设计规格，已复制进本目录，不用去旧站找）

## 2. 跑起来（Windows，PowerShell；本机 Bash 不可用）

```powershell
$py = 'C:\Users\Administrator\AppData\Local\DoubaoWork\User Data\sandbox_runtime\bases\fa694f517e5995233c80a9a8db5212c2\python\python.exe'
Set-Location -LiteralPath 'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站'
& $py tools\serve_local.py      # 起服务，http://127.0.0.1:8766/index.html
```

- 8765 是旧站，**别混**。
- 必须走 http（纹理是相对路径，双击 file:// 会被 CORS 拦）。

## 3. 先验一遍，再动手

```powershell
& $py tools\test_universe.py        # 全链路自测，要全 PASS + console errors: 0
& $py tools\qwen4_shots.py          # 出三球+书架+手机截图到 screenshots/qwen4/
```

上一个执行 Agent 实测（2026-11-21 12:57 第七轮收尾，就在当前这版代码上）：
- `数字宇宙/index.html` **268,729 B / 12:57:47**；78 个静态资源引用 **0 缺失**
- `test_universe.py` **67 条全 PASS**，errors 0 / bad responses 0 / failed requests 0，耗时 3m49s
- 发布实际引用体积：index 268,729 B + assets 2.3 MB ≈ **2.55 MB**
- 旧站未动：`个人展示网站/index.html` 53,676 B / 2026-11-20 18:33:52

**验收以你复跑的为准，别引用本文数字当结论。**

## 4. 下一步的候选（第七轮已完，等审查结论 + 用户拍板）

第七轮已交付：机械星脚下甲板/步道/蜂窝铺装、小人正面特写（缩头盔+黄铜面罩圈+天线加粗+机位抬高）、书架底部提示胶囊化。图在 `screenshots/round7/`，逐项备份在 `_archive/index.html.bak-r7-s0/-s1/-s2`。

**现在卡在两件事上，别自己往下跑：**

1. **等 Qwen4 的审查结论**（`审查结论-第七轮.md`，见 `审查任务-给Qwen4.md`）。结论没到之前，不动大美术方向——否则两边审美打架，白改
2. **等用户拍板下一轮做哪条**，候选：
   - **雕地形本身**：现在只是「贴在球面上的甲板铺装」，地表仍是低模大面片，近看大色块（这是执行侧自己承认的最大欠账）
   - **发布上线**：豆包网页发布，拿新链接。**必须用户点头**，只带 `index.html` + `assets/**/*.webp` + `assets/vendor/*.min.js|*.woff2` + `assets/favicon.png`，别把 `tools/_gh`、`assets/_preview`、`_archive` 打进去
   - **补数据**：`jimo` / `lumastack-web` / `deck-foundry-site` 三条仍无截图（占位封面）；全站无真实视频，`item.video` 通路已备

## 5. 硬约束（破了就白干）

- **不改 JS 逻辑**：地形/小人 rig、动作状态机、路由、分页、玫瑰、故事、轨道、CDN 兜底、DEBUG 门控 —— 都已实测通过，只改美术/数据/CSS
- **图片路径必须静态**写在 `<img src>` / `<link rel>` / Three 纹理常量里，运行时拼字符串会裂图（平台的静态扫描坑）
- **Three.js 用 UMD 0.134.0**，GSAP 3.12.5，**全部本地** `assets/vendor/`，运行期不请求外网
- **旧文件不删不覆盖**，要换版本用 `.bak-*` 或 `_archive/`
- **不发布、不动旧站**，除非用户明确点头
- 改完必须：`test_universe.py` 全 PASS → 出对比截图 → 在 `宇宙交接.md` 按第十/十一节的格式续写一条记录（第六、七轮都已补齐，别重复补）

## 6. 已知坑（别重复踩）

1. `renderer.forceContextLoss()` 之后同一 canvas 不能重建 renderer → 第二颗球黑屏、`man=null`；只留 `renderer.dispose()`
2. 相机前向会退化：相机正对角色时切平面前向长度趋 0，人物走不动 → 用「指向极点」的切向当初始前向
3. 顶点色要 `new THREE.Color(hex).convertSRGBToLinear()`，否则发灰
4. 变量重名静默炸（`const base` 同时当柱子和点位方向 → `Identifier has already been declared`）
5. `landPoint()` 别把地标怼到人物脸上（原 `lerp(charDir,.62)`，正面只看得到塔）→ 只取前半球 dot≥.15、lerp .28、最终 dot>.90 丢弃
6. 手机书架 body 类名 **`mobile-shelf-on`**：跟 `.mobile-shelf{display:none}` 撞名会把整页隐藏，截图全白
7. 发布大包偶发 `server time out`，重试 2~3 次；`release-get` 也会偶发超时，多轮询
8. 本机虚拟桌面/PiP 不可用（`PIP_REQUIRES_MAIN_SESSION`），验收走 Playwright 无头

## 7. 调试钩子（只在 `?debug=1` 或 `localStorage['cami-debug']='1'` 才挂）

| 钩子 | 用途 |
|---|---|
| `__faceDbg()` | 表情加载/情绪/拖拽 |
| `__uDbg()` | 书架 built / hover / shelfY / camZ / starmapOpacity |
| `__openSeek(t)` / `__openPlay()` | 翻书穿页定格 / 续播 |
| `__planetDbg()` | 星球 page/total/rose/cam/scene |
| `__charCam('front'\|'back'\|false)` | 小人机位（特写验收用） |
| `__takeRose(true)` / `__progress()` | 玫瑰与档案进度 |
| `__orbitDbg()` / `__orbitScreen(key)` | 轨道状态、球在屏幕上的坐标 |

## 8. 交接纪律

- 每轮结束**必须**在 `宇宙交接.md` 补一条：做了什么 / 怎么做的 / 实测数据 / 还差什么 / 怎么接手
- 数字只写实测值，**没跑过的不要标通过**
- 用户要大白话，不要堆术语；有取舍如实说（例如「美术原型级」就写原型级）
