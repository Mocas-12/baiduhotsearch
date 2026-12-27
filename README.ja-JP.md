<div align="center">

<img src="./logo.svg" width="96" alt="Hot Search Radar Logo" />

# Hot Search Radar

**国内の話題 · 世界のニュース · Tech トレンド——16 のライブソースを 1 ページに集約**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Live](https://img.shields.io/badge/Streamlit_Cloud-Live-FF4B4B?logo=streamlit&logoColor=white)](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)

**[🌐 ライブダッシュボード (Streamlit Cloud)](https://baiduhotsearch-d9ysnhxbkzeskrnd5apnn5.streamlit.app/)**

[English](./README.md) | [简体中文](./README.zh-CN.md) | **日本語**

*旧「Baidu Hot Search（百度热搜）」——単一ボードのダッシュボードから、マルチソースのトレンドレーダーへ*

</div>

---

## 📸 スクリーンショット

| 🌐 クロスソースボード——同時報道のクラスタリング | 🇨🇳 国内ミックスストリーム——順位でインターリーブ |
|:---:|:---:|
| ![Cross-source board](./docs/screenshots/cross-board.png) | ![Domestic mixed stream](./docs/screenshots/domestic-mixed.png) |

---

## 📖 目次

- [なぜ作ったか](#-なぜ作ったか)
- [特徴](#-特徴)
- [データソース](#-データソース)
- [仕組み](#-仕組み)
- [プロジェクト構成](#-プロジェクト構成)
- [クイックスタート](#-クイックスタート)
- [設定](#️-設定)
- [FAQ](#-faq)
- [ライセンス](#-ライセンス)

## 🎯 なぜ作ったか

1 つのボードに映るのは 1 つのプラットフォームの視点だけ——しかも百度はエンタメ寄り。このプロジェクトは**国内の生活トレンド**（微博 / 知乎 / 抖音 / 今日頭条 / 百度 / ビリビリ / 贴吧 / 騰訊ニュース / 澎湃新聞）、**中国語の世界ニュース**（Google News / NYT 中文版）、**Tech 界隈**（Hacker News / GitHub Trending / V2EX / 掘金 / Product Hunt）を 1 ページに集約し、**複数ソースが同時に報じている**トピックをアルゴリズムでクラスタリングします。独立した複数のランキングが同じ話題で一致したとき、それこそが本当に重要なニュースだからです。

## ✨ 特徴

- 🌐 **クロスソースボード（目玉機能）**：タイトル類似度クラスタリングで、2 つ以上のソースから同一イベントの項目を統合し、ヒット数順にランク付け（同点は統合複合ヒートで比較）——「プラットフォームのノイズ」と「世間全体のニュース」が一目で分かる
- 🗂️ **3 カテゴリビュー**：🇨🇳 国内 / 🌍 国際 / 💻 Tech——単一ソース表示、または全ソースを順位でインターリーブする「ミックスストリーム」
- 🆕 **新着 / 掲載時間バッジ**：SQLite スナップショットで初登場トピックと掲載時間をマーク
- 🛡️ **3 段フォールバックで真っ白にならない**：ライブデータ → 15 分キャッシュ（経過時間表示付き）→ サンプルデータ
- 🩺 **ソース診断パネル**：16 ソースを並列プローブし、可用性・件数・レイテンシをレポート
- ⚖️ **レート制限にやさしい**：ソース別キャッシュ、短命な失敗キャッシュ、リクエストのずらし送り、429 バックオフ
- 🎨 **「PULSE GLASS」アップル風ダークテーマ**：すりガラスパネル、iOS セグメントコントロール、システム赤の LIVE アクセント、TOP-3 システムカラー順位、ブランドカラーソースチップ、リアルタイムティッカー

## 📡 データソース

| カテゴリ | ソース | 取得方式 |
|---|---|---|
| 🇨🇳 国内 | 今日頭条 / 抖音 / ビリビリ | 各社公式 API へ直接（抖音は ttwid 自動登録）、[60s API](https://github.com/vikiboss/60s) フォールバック |
| 🇨🇳 国内 | 微博 | 公式 API に直接（ログイン不要、ブロック時はビジター Cookie 自動取得、60s API フォールバック） |
| 🇨🇳 国内 | 知乎 | モバイル版オープン API に直接（ログイン不要）、[60s API](https://github.com/vikiboss/60s) フォールバック |
| 🇨🇳 国内 | 百度 | top.baidu.com へ直接（プロキシ対応） |
| 🇨🇳 国内 | 贴吧 / 騰訊ニュース / 澎湃新聞 | 各社公式 API へ直接（ログイン不要） |
| 🌍 国際 | Google News 中文 / NYT 中文版 | RSS（標準ライブラリのパーサ、依存ゼロ） |
| 💻 Tech | Hacker News | 公式 Algolia API |
| 💻 Tech | GitHub Trending | ページ解析 |
| 💻 Tech | V2EX | 公式オープン API |
| 💻 Tech | 掘金 / Product Hunt | 掘金オープン API、Product Hunt Atom フィード |

> 💡 16 ソースすべて Streamlit Cloud 上でオンラインを確認済み：国内ソースは各社第一方 API への直接接続で、微博と知乎は Cookie 不要（微博はブロック時にビジター Cookie を自動取得、知乎はモバイル経路）。公開 60s API インスタンスはフォールバック専用のため、データセンター IP へのレート制限がクラウドデプロイに影響しません。微博がブロックされた場合は、デプロイ担当者が `SUB=...` Cookie を設定するとさらに安定します（下の「設定」を参照）。60s API をセルフホストして指定すれば、公開インスタンスへの依存をさらに減らせます。

## 🧠 仕組み

```mermaid
flowchart LR
    A[16 ソース<br/>60s API · RSS · 公開 API] --> B[並列取得 sources.py<br/>統一スキーマ]
    B --> C[ソース別キャッシュ 15分<br/>スナップショット/サンプルへフォールバック]
    B --> D[SQLite スナップショット store.py<br/>新着バッジ · 掲載時間]
    B --> E[タイトルクラスタリング aggregate.py<br/>クロスソースボード]
    C --> F[Streamlit 描画<br/>カテゴリビュー · ミックスストリーム · バッジ]
    D --> F
    E --> F
```

## 📁 プロジェクト構成

```
├── app.py          # ページシェル：ビュー遷移、キャッシュ制御、フォールバック、行形式リーダーボード
├── sources.py      # ソースレジストリ＆フェッチャ（統一スキーマ、streamlit 非依存）
├── aggregate.py    # クロスソースボード：タイトル正規化 + 類似度クラスタリング
├── store.py        # SQLite 履歴スナップショット（新着 / 掲載時間）
├── styles.py       # テーマ CSS とコンポーネントスタイル
└── logo.svg
```

## 🚀 クイックスタート

```bash
pip install -r requirements.txt
streamlit run app.py
```

## ⚙️ 設定

プロキシ・API・Cookie の設定はサーバー自身の通信経路を変えるため、**既定では訪問者に表示しません**。デプロイ担当者が環境変数で設定します（Streamlit Cloud では App settings → Secrets に同名のルートレベルキーを記述）：

| 変数 | 用途 |
|---|---|
| `HOTRADAR_SIXTY_BASE` | セルフホスト 60s API の URL |
| `HOTRADAR_WEIBO_COOKIE` | 微博 Cookie（`SUB=...`） |
| `HTTPS_PROXY` | HTTPS プロキシ |
| `HOTRADAR_LOCAL_SETTINGS` | `1` にするとサイドバーに全ネットワーク設定を表示。**ローカル専用**。公開環境では有効にしないでください |

ローカルでの利用：`HOTRADAR_LOCAL_SETTINGS=1 streamlit run app.py`（Windows PowerShell では先に `$env:HOTRADAR_LOCAL_SETTINGS=1` を実行）

- **60s API インスタンス**：公式 + コミュニティインスタンスを内蔵し自動フェイルオーバー。公開インスタンスはレート制限が厳しいため、[セルフホストインスタンス](https://github.com/vikiboss/60s)（Docker / Node、Vercel / Zeabur へワンクリック）を指定できます
- **微博 Cookie**：1 回取得するだけ（weibo.com にログイン → F12 → 任意のリクエストヘッダから `SUB=...` をコピー）で微博公式 API に直接接続——クラウドデプロイでも動作。未設定時は 60s API 経由
- **プロキシ**：百度ソースは top.baidu.com に直接接続するため、中国本土外からは通常 HTTPS プロキシが必要。ローカル設定に「接続テスト / プロキシ自動選択」付き
- **サンプルデータ**：ネットワークなしで UI 全体をプレビュー（サイドバー、誰でも利用可）

## ❓ FAQ

**ソースに「一時的に利用不可」と出る**
公開インスタンスのレート制限か上流の一時的な不調の可能性が高く、2 分後に開き直すと自動でリトライします。診断パネルを確認するか、セルフホストの 60s API インスタンスに切り替えてください。

**履歴（新着バッジ）は永久に残る？**
Streamlit Cloud は再デプロイ時にファイルシステムを消去するため、履歴は 1 インスタンスの生存期間内でしか蓄積しません。長期保存したい場合は永続ボリューム付きでセルフホストしてください（デフォルトで 7 日間保持）。

**ランキングにヒート数やバーが表示されないのはなぜ？**
ヒートの単位はプラットフォームごとに異なり、ソース横断で比較すると誤解を招くためです（「1 位のヒートが 2 位より低い」という混乱も発生していました）。そこでボードは順位・ソースヒット数・掲載時間のみを表示します。ヒートは裏側の並び順には使われています：クロスソースボードはヒット数順（同点は複合ヒート）、単一ソースビューは各プラットフォーム固有の順序に従います。

## 👤 作者

**Unlimited Box** · [a18577y@gmail.com](mailto:a18577y@gmail.com)

すべてのデータは各プラットフォームの公開ランキングから取得しており、個人の学習と情報閲覧のみを目的としています。

## 📄 ライセンス

MIT
