<div align="center">

<img src="./logo.svg" width="96" alt="Hot Search Radar Logo" />

# Hot Search Radar

**国内热点 · 国际大事 · 科技动态 —— 16 个数据源实时聚合，一页看清全网正在发生的事**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Live](https://img.shields.io/badge/Streamlit_Cloud-Live-FF4B4B?logo=streamlit&logoColor=white)](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)

**[🌐 在线看板（Streamlit Cloud）](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)**

[English](./README.md) | **简体中文** | [日本語](./README.ja-JP.md)

*前身「中国热搜（百度）」—— 单一百度榜单的看板已升级为多源聚合雷达*

</div>

---

## 📸 界面预览

| 🌐 交叉榜 —— 多源同热事件聚类置顶 | 🇨🇳 国内 · 混合热流 —— 多源按名次交错 |
|:---:|:---:|
| ![交叉榜](./docs/screenshots/cross-board.png) | ![国内混合流](./docs/screenshots/domestic-mixed.png) |

---

## 📖 目录

- [它解决什么问题](#-它解决什么问题)
- [功能特性](#-功能特性)
- [数据源](#-数据源)
- [工作原理](#-工作原理)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [配置说明](#️-配置说明)
- [常见问题](#-常见问题)
- [License](#-license)

## 🎯 它解决什么问题

刷一个榜单只能看到一个平台的热点，而且百度榜单偏娱乐。本项目把**国内生活热点**（微博 / 知乎 / 抖音 / 头条 / 百度 / B站 / 贴吧 / 腾讯新闻 / 澎湃新闻）、**国际新闻**（Google News 中文 / 纽约时报中文网）和**科技圈动态**（Hacker News / GitHub Trending / V2EX / 掘金 / Product Hunt）聚合到一个页面，并用算法把「同一件事被多个平台同时关注」的话题识别出来——**多个源同时命中，基本就是当下真正的大事**。

## ✨ 功能特性

- 🌐 **交叉榜（核心亮点）**：标题相似度聚类，把 ≥2 个数据源同时关注的同一事件聚成一簇，按命中源数量排序（同源数按综合热度）——一眼分辨「平台小事」和「全网大事」
- 🗂️ **三大分类视图**：🇨🇳 国内 / 🌍 国际 / 💻 科技，支持看单一源或全部源的「混合热流」（按名次轮播交错）
- 🆕 **新上榜 / 在榜时长**：SQLite 记录历史快照，自动标记首次出现的话题与已上榜时长
- 🛡️ **三层降级，永不白屏**：实时数据 → 15 分钟缓存快照（明确提示数据时点）→ 示例数据
- 🩺 **数据源诊断面板**：并行探测全部 16 个源，展示每个源的可用性、条数与耗时
- ⚖️ **限流友好**：每源独立缓存 + 失败短缓存 + 对聚合接口错峰请求与 429 退避
- 🎨 **「PULSE GLASS」苹果风暗色主题**：磨砂玻璃面板、iOS 分段控件、系统红 LIVE 强调色、TOP-3 系统色名次、源品牌色胶囊、实时热词跑马灯

## 📡 数据源

| 分类 | 数据源 | 接入方式 |
|---|---|---|
| 🇨🇳 国内 | 今日头条 / 抖音热点 / B站热榜 | 直连官方接口（抖音自动注册 ttwid），[60s API](https://github.com/vikiboss/60s) 兜底 |
| 🇨🇳 国内 | 微博热搜 | 直连官方接口（无需登录，被风控时自动注册访客态，60s API 兜底） |
| 🇨🇳 国内 | 知乎热榜 | 直连移动端开放 API（免登录），[60s API](https://github.com/vikiboss/60s) 兜底 |
| 🇨🇳 国内 | 百度热搜 | 直连 top.baidu.com（支持代理） |
| 🇨🇳 国内 | 贴吧热议 / 腾讯新闻 / 澎湃新闻 | 直连官方接口（无需登录） |
| 🌍 国际 | Google News 中文 / 纽约时报中文网 | RSS（标准库解析，零依赖） |
| 💻 科技 | Hacker News | 官方 Algolia API |
| 💻 科技 | GitHub Trending | 页面解析 |
| 💻 科技 | V2EX 热帖 | 官方开放 API |
| 💻 科技 | 掘金热榜 / Product Hunt | 掘金开放 API；Product Hunt Atom 订阅 |

> 💡 全部 16 个源在 Streamlit Cloud 实测在线：国内源均为第一方接口直连（微博、知乎免 Cookie；微博被风控时自动注册访客态，知乎走移动端通道），60s API 公共实例仅作兜底，其对数据中心 IP 的限流不影响云端部署。微博如遇风控，部署者可配置 `SUB=...` Cookie 提高稳定性；也可自部署 60s API 实例（见下方「配置说明」），进一步降低对公共实例的依赖。

## 🧠 工作原理

```mermaid
flowchart LR
    A[16 个数据源<br/>60s API · RSS · 开放接口] --> B[并行抓取 sources.py<br/>统一 schema]
    B --> C[每源缓存 15min<br/>失败降级 快照/示例]
    B --> D[SQLite 历史快照 store.py<br/>新上榜 · 在榜时长]
    B --> E[标题聚类 aggregate.py<br/>交叉榜]
    C --> F[Streamlit 渲染<br/>分类视图 · 混合热流 · 源徽章]
    D --> F
    E --> F
```

## 📁 项目结构

```
├── app.py          # 页面骨架：视图导航、缓存编排、降级策略、行式榜单渲染
├── sources.py      # 数据源注册表与抓取器（统一 schema，不依赖 streamlit）
├── aggregate.py    # 跨源交叉榜：标题归一化 + 相似度聚类
├── store.py        # SQLite 历史快照（新上榜 / 在榜时长）
├── styles.py       # 主题 CSS 与组件样式
└── logo.svg
```

## 🚀 快速开始

```bash
pip install -r requirements.txt
streamlit run app.py
```

## ⚙️ 配置说明

代理、接口和 Cookie 会改变服务器自身的出网方式，因此**默认不对访客开放**，由部署者用环境变量设置（Streamlit Cloud 在 App settings → Secrets 里写同名的根级键）：

| 变量 | 作用 |
|---|---|
| `HOTRADAR_SIXTY_BASE` | 自部署 60s API 实例地址 |
| `HOTRADAR_WEIBO_COOKIE` | 微博 Cookie（`SUB=...`） |
| `HTTPS_PROXY` | HTTPS 代理 |
| `HOTRADAR_LOCAL_SETTINGS` | 设为 `1` 时在侧边栏显示全部网络设置。**仅限本机自用**，公开部署不要开启 |

本机使用：`HOTRADAR_LOCAL_SETTINGS=1 streamlit run app.py`（Windows PowerShell 先执行 `$env:HOTRADAR_LOCAL_SETTINGS=1`）

- **60s API 实例**：默认使用内置的官方 + 社区实例并自动容灾；公共实例限流较严，可改用[自部署实例](https://github.com/vikiboss/60s)地址（支持 Docker / Node，一键部署到 Vercel / Zeabur）
- **微博 Cookie**：取一次（登录 weibo.com → F12 → 任一请求头里的 `SUB=...`）即直连微博官方接口，云端部署也能用；不填则走 60s API
- **代理**：百度源直连 top.baidu.com，海外网络通常需配置 HTTPS 代理；本机设置里提供「测试连接 / 一键选代理」
- **示例数据**：断网也可预览完整界面（在侧边栏，所有人可用）

## ❓ 常见问题

**某个源显示「暂时不可用」？**
多为公共实例限流或上游故障，2 分钟后再次打开会自动重试；持续失败可在诊断面板确认，或换自部署 60s API 实例。

**历史数据（新上榜标记）会一直保留吗？**
Streamlit Cloud 的文件系统随应用重建而清空，历史只在本实例生命周期内累积；自部署挂载持久卷可长期保留（默认保留 7 天）。

**为什么榜单不显示热度数字和热度条？**
各平台热度口径不同，跨源直接比较会产生误导（也曾出现「第一名热度反而更低」的观感冲突），因此榜单只保留排名、命中源与在榜信息。热度数据仍在后台参与排序：交叉榜按命中源数量（同源数按综合热度），单源视图按平台原始顺序。

## 👤 作者

**Unlimited Box** · [a18577y@gmail.com](mailto:a18577y@gmail.com)

数据均来自各平台公开榜单，仅供个人学习与信息浏览。

## 📄 License

MIT
