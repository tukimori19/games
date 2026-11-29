# games
## アクセス解析（自作）
- `public/track.js` … 各ページから匿名イベント(view/play/score/share)を送る（Cookieなし）
- `src/worker.js` … `/api/e`(受信) `/api/stats`(集計) を担当。データは Cloudflare D1 に保存
- `public/admin/` … 管理ダッシュボード（`/admin/`、パスワード=ADMIN_KEY）
- 設定: D1 を作成して `wrangler.jsonc` の `database_id` に入れ、Worker の Secret に `ADMIN_KEY` を設定
