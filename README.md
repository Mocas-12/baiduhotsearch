<div align="center">

<img src="./logo.svg" width="96" alt="Hot Search Radar Logo" />

# Hot Search Radar

**Domestic buzz · World news · Tech trends — 16 live sources aggregated on one page**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Live](https://img.shields.io/badge/Streamlit_Cloud-Live-FF4B4B?logo=streamlit&logoColor=white)](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)

**[🌐 Live Dashboard (Streamlit Cloud)](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)**

**English** | [简体中文](./README.zh-CN.md) | [日本語](./README.ja-JP.md)

*Formerly "Baidu Hot Search" — a single-board dashboard, now a multi-source trending radar*

</div>

---

## 📸 Screenshots

| 🌐 Cross-source board — same-event clustering | 🇨🇳 Domestic mixed stream — interleaved by rank |
|:---:|:---:|
| ![Cross-source board](./docs/screenshots/cross-board.png) | ![Domestic mixed stream](./docs/screenshots/domestic-mixed.png) |

---

## 📖 Table of Contents

- [Why](#-why)
- [Features](#-features)
- [Data Sources](#-data-sources)
- [How It Works](#-how-it-works)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Configuration](#️-configuration)
- [FAQ](#-faq)
- [License](#-license)

## 🎯 Why

One board shows you one platform's view — and Baidu's skews entertainment. This project aggregates **domestic life trends** (Weibo / Zhihu / Douyin / Toutiao / Baidu / Bilibili / Tieba / Tencent News / The Paper), **world news in Chinese** (Google News / NYT Chinese) and **tech circles** (Hacker News / GitHub Trending / V2EX / Juejin / Product Hunt) onto a single page, then algorithmically clusters topics that **multiple sources are reporting at the same time** — when several independent boards hit the same story, that's the news that actually matters.

## ✨ Features

- 🌐 **Cross-source board (flagship)**: title-similarity clustering merges entries about the same event from ≥2 sources, ranked by hit count (ties by a unified composite heat) — tell "platform noise" from "global news" at a glance
- 🗂️ **Three category views**: 🇨🇳 Domestic / 🌍 World / 💻 Tech — single source, or a "mixed stream" that interleaves all sources by rank
- 🆕 **New / time-on-board badges**: SQLite snapshots mark first-seen topics and how long an entry has been trending
- 🛡️ **Three-tier fallback, never blank**: live data → 15-min cached snapshot (with age notice) → sample data
- 🩺 **Source diagnostics panel**: probes all 16 sources in parallel, reporting availability, item count and latency
- ⚖️ **Rate-limit friendly**: per-source caching, short-lived failure caching, staggered requests and 429 backoff
- 🎨 **"Pulse Glass" dark theme, Apple-style**: frosted-glass panels, iOS segmented controls, system-red LIVE accent, TOP-3 system-color ranks, brand-tinted source chips, live hot-word ticker

## 📡 Data Sources

| Category | Sources | Access |
|---|---|---|
| 🇨🇳 Domestic | Toutiao / Douyin / Bilibili | First-party APIs direct (Douyin auto-registers ttwid), [60s API](https://github.com/vikiboss/60s) fallback |
| 🇨🇳 Domestic | Weibo | Direct open endpoint (no login), auto visitor-cookie on risk control; 60s API last resort |
| 🇨🇳 Domestic | Zhihu | Direct mobile open API (no login), [60s API](https://github.com/vikiboss/60s) fallback |
| 🇨🇳 Domestic | Baidu | Direct top.baidu.com (proxy supported) |
| 🇨🇳 Domestic | Tieba / Tencent News / The Paper | First-party APIs direct (no login) |
| 🌍 World | Google News 中文 / NYT Chinese | RSS (stdlib parser, zero deps) |
| 💻 Tech | Hacker News | Official Algolia API |
| 💻 Tech | GitHub Trending | Page parsing |
| 💻 Tech | V2EX | Official open API |
| 💻 Tech | Juejin / Product Hunt | Juejin open API; Product Hunt Atom feed |

> 💡 All 16 sources verified live on Streamlit Cloud: domestic sources connect to first-party APIs directly (Weibo and Zhihu need no Cookie; Weibo auto-registers a visitor session on risk control, Zhihu uses the mobile channel), and the public 60s API instances are fallback only — their datacenter-IP rate limits don't affect cloud deploys. For extra Weibo stability, the deployer can set a `SUB=...` cookie (see Configuration below); self-hosting a 60s API instance further reduces reliance on public instances.

## 🧠 How It Works

```mermaid
flowchart LR
    A[16 sources<br/>60s API · RSS · open APIs] --> B[Parallel fetch sources.py<br/>unified schema]
    B --> C[Per-source cache 15min<br/>fallback snapshot/sample]
    B --> D[SQLite snapshots store.py<br/>new badges · time-on-board]
    B --> E[Title clustering aggregate.py<br/>cross-source board]
    C --> F[Streamlit rendering<br/>category views · mixed stream · badges]
    D --> F
    E --> F
```

## 📁 Project Structure

```
├── app.py          # Page shell: view nav, cache orchestration, fallbacks, leaderboard rows
├── sources.py      # Source registry & fetchers (unified schema, streamlit-free)
├── aggregate.py    # Cross-source board: title normalization + similarity clustering
├── store.py        # SQLite history snapshots (new / time-on-board)
├── styles.py       # Theme CSS & component styles
└── logo.svg
```

## 🚀 Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## ⚙️ Configuration

Proxy, API and cookie settings change how the server itself reaches the network, so they are **hidden from visitors by default**. The deployer sets them with environment variables (on Streamlit Cloud, root-level keys of the same name under App settings → Secrets):

| Variable | Purpose |
|---|---|
| `HOTRADAR_SIXTY_BASE` | Self-hosted 60s API instance URL |
| `HOTRADAR_WEIBO_COOKIE` | Weibo cookie (`SUB=...`) |
| `HTTPS_PROXY` | HTTPS proxy |
| `HOTRADAR_LOCAL_SETTINGS` | Set to `1` to show all network settings in the sidebar. **Local use only**; never enable it on a public deployment |

For local use: `HOTRADAR_LOCAL_SETTINGS=1 streamlit run app.py` (in Windows PowerShell, run `$env:HOTRADAR_LOCAL_SETTINGS=1` first)

- **60s API instance**: built-in official + community instances with automatic failover; public instances are rate-limited, so you can point to your [self-hosted instance](https://github.com/vikiboss/60s) (Docker / Node, one-click to Vercel / Zeabur)
- **Weibo Cookie**: get it once (login weibo.com → F12 → copy the `SUB=...` from any request header) to go direct to Weibo's official API — works on cloud deploys too; otherwise via 60s API
- **Proxy**: the Baidu source connects directly to top.baidu.com and usually needs an HTTPS proxy outside mainland China; "Test connection / auto-pick proxy" is included in the local settings
- **Sample data**: preview the full UI with no network (in the sidebar, open to everyone)

## ❓ FAQ

**A source shows "temporarily unavailable"?**
Usually public-instance rate limiting or an upstream hiccup — reopening the page after 2 minutes retries automatically. Check the diagnostics panel, or switch to a self-hosted 60s API instance.

**Is history (new badges) kept forever?**
Streamlit Cloud wipes the filesystem on redeploy, so history only accumulates within one instance's lifetime. Self-host with a persistent volume to keep it long-term (7 days retained by default).

**Why don't rows show heat numbers or bars?**
Heat units differ per platform, and comparing them across sources is misleading (it also caused "rank #1 shows less heat than #2" confusion). Boards therefore show only rank, source hits and time-on-board. Heat still drives ordering behind the scenes: the cross-source board ranks by hit count (ties by composite heat), single-source views follow each platform's own order.

## 👤 Author

**Unlimited Box** · [a18577y@gmail.com](mailto:a18577y@gmail.com)

All data comes from public boards of each platform, for personal learning and information browsing only.

## 📄 License

MIT
