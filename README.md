# A1 mini 今日の5選

A1 miniで作れる、世界の実用3Dプリントモデルを毎日2回紹介するサイト。
[EmDash](https://github.com/emdash-cms/emdash)（Astro製CMS）を Cloudflare Workers + D1 + R2 で運用します。

## デプロイ

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/tstarryheavens-prog/A1miniLabo)

デプロイ後、サイトURLの `/_emdash/admin` を開いてセットアップウィザードを完了すると、
管理者アカウントの作成と初期コンテンツ（第1〜5号の記事）の投入が行われます。

## ローカル開発

```bash
pnpm install
pnpm dev
```

## 記事について

- 記事原稿（Markdown）は `articles/` にあります（vol1〜vol5 = 第1〜5号）。
- `python3 convert_articles.py` で原稿を `seed/seed.json` のEmDashシード形式へ変換します。
- 新しい号は原稿を追加して変換し、EmDash管理画面またはAPIから公開する運用です。
