中文 | [English](README.en.md)

# 删了么

一个用滑卡整理相册的 App：**左滑删、右滑留、上滑精选**。Expo + React Native 写的，Android / iOS / 网页都能跑。

> ⚠️ **现在还不能真的删照片。** 滑选、标记、待删清单都能用，最后一步「真删」还没打通——走完流程，相册里的照片还在。所以先开源，功能一边做一边更。具体见[目前做到哪](#目前做到哪)。

## 界面

<p align="center">
  <img src="./screenshots/01-home.png" width="24%" alt="首页" />
  <img src="./screenshots/02-months.png" width="24%" alt="按月份挑选" />
  <img src="./screenshots/03-swipe.png" width="24%" alt="滑卡：左删右留上滑精选" />
  <img src="./screenshots/04-review.png" width="24%" alt="整理完成，确认待删" />
</p>

首页 → 选一个月份 → 滑卡（左滑删 · 右滑留 · 上滑精选）→ 整理完成，确认后统一删

> 截图来自网页预览模式，卡片是占位图。真机上是你的真实照片，卡片上方会显示拍摄时间、地点、视频时长。


## 为什么有它

相册里躺着几千张照片，删的时候要一张张点开、长按、确认，三秒一张，删完一下午没了。

滑卡把「判断」和「操作」拆开：手只负责判断，左还是右，一秒一张；删除的动作攒到最后统一做一次。

判断依据不是凭感觉。每张卡片上方带信息栏——拍摄时间、地点、视频时长、备注，够你决定留还是删。

## 目前做到哪

**能用的**

- 滑卡：左滑删、右滑留、上滑精选，带回弹和飞出动画，手感参数可实时调
- 按月份挑：先选要整理哪几个月，不用一次面对全部照片
- 二次复查：粗筛完把标记过的再过一遍，这一步左滑直接删
- 待删清单：中途退出会把已标记的存下来，下次打开接着删
- 精选：上滑标记的照片跨批次累计保存，自动保留
- 只清截图：跳过照片，专门清系统截图，最快见效
- 网页预览：`npm run web` 用假图跑通全流程，不会碰真实相册

**还不能用的**

- ❌ **真删**。这是目前最大的坑：确认删除后照片并没有从相册里消失。Android 11+ 的媒体删除授权还没处理完。
- ❌ iOS 完全没测，只在 Android 上跑过。
- ❌ 只读最近 200 张（`MAX_PHOTOS`），没有做分批加载。
- ❌ 没有「撤销」。删了就是删了，靠系统回收站兜底。

## 怎么跑

```bash
npm install

# 网页预览（假图，安全）
npm run web

# 真机（需要 Android Studio / Xcode）
npx expo run:android
npx expo run:ios
```

首次跑真机会由 Expo 生成 `android/` 和 `ios/` 目录，这两个目录**不要提交**（已在 `.gitignore` 里）。

## 自己打包

仓库里没有签名文件。要打正式包，自己生成一个 keystore：

```bash
keytool -genkey -v -keystore my-release.keystore \
  -alias myalias -keyalg RSA -keysize 2048 -validity 10000
```

密码**不要**写进仓库里的任何文件——用环境变量或 `~/.gradle/gradle.properties`（在用户目录下，不进仓库）。

## 目录

| 文件 | 干什么 |
|---|---|
| `App.tsx` | 状态机与主流程（首页 → 选月 → 滑卡 → 复查 → 确认 → 完成） |
| `src/SwipeDeck.tsx` | 滑卡本体：手势、回弹、飞出、卡片堆叠 |
| `src/SwipeScreen.tsx` | 滑卡页：信息栏 + 操作按钮 + 进度 |
| `src/Screens.tsx` | 月份页 / 复查页 / 最终确认页 / 完成页 |
| `src/photos.ts` | 相册读取、删除、待删清单、精选的本地存取 |
| `src/InfoPanel.tsx` | 卡片信息栏：时间、地点、时长、备注 |
| `src/TunePanel.tsx` | 手感调参面板（调试用，零依赖自绘滑杆） |
| `src/tuning.ts` | 所有滑动手感参数的集中定义 |
| `src/privacy.ts` / `PrivacyGate.tsx` | 首次启动的隐私政策弹窗与本地同意记录 |
| `src/geo.ts` | 经纬度转地名 |
| `src/theme.ts` | 颜色与字号 |

## 隐私

**不联网。** 代码里没有任何网络请求，没有账号系统、没有统计 SDK、没有广告 SDK。所有照片处理都在本机完成，滑动结果只写进 App 自己的数据目录，卸载即清除。

删除走系统标准通道，由系统弹窗确认，App 无法绕过。

## 路线图

见 [ROADMAP.md](ROADMAP.md)。会一直更新。

## License

MIT. See [LICENSE](LICENSE).

Made by [删了么 contributors](https://github.com/chengangrun-ai/shanleme/graphs/contributors).
