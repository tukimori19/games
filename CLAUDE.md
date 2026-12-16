# ひまつぶしゲーム広場 — 作業の引き継ぎ（Claude向け）

ユーザーと毎日1本、暇つぶしブラウザゲームを作って公開している。ユーザーは日本語・主にスマホから操作。
返事は結論から、短く。ダッシュボード等の手順は画面の見たままに案内する。

## 公開の仕組み
- サイト: https://games.tukimori19.workers.dev/ （GitHub `tukimori19/games` の main に push → Cloudflare が自動デプロイ、数分で反映）
- 1ゲーム = `public/<slug>/index.html`（外部ライブラリなし・PC/スマホ両対応）＋ `og.png`(1200×630) ＋ `thumb.jpg`(480×252)
- ハブ `public/index.html`（2026-12-10 整理）：上から「🔥連続日数」「📅今日の3本」（`Kit.daily()`・遊んだら✅）「⭐人気」（`<!-- POPULAR -->`）「🆕新作」（`<!-- NEW -->`、カードに `class="g new"` で NEW 表示）「もっと見る」（`<!-- GAMES -->`、閉じた details）。新作を出したら前の新作は「もっと見る」か人気へ移す。今日の3本に入ったゲームは下の一覧から隠れる
- `public/kit.js` の `GAMES` 配列にも追加（今日の3本・結果画面の「次はこれ」の候補）。`Kit.result()` を呼ぶと、その日の遊んだ記録（localStorage `hg_today`）と連続日数（`hg_streak`）が付き、結果画面に「🔥N日連続・今日の3本✅⬜⬜・次はこれ（今日の3本の未プレイ優先）」、シェア文にも同じ内容が入る。Kit を使わないゲームも結果画面で必ず `Kit.result` を呼ぶ（流れ星キャッチは `#resKit` に表示）
- `public/sitemap.xml`（2026-12-12〜、検索向け）にも本番ゲームのURLを追加。公開終了したら消す
- Google Search Console 登録済み（2026-12-12、HTMLタグ方式・sitemap.xml 送信済み）。`public/index.html` の `google-site-verification` の meta は消さない
- `public/admin/index.html` の `NAMES` に `slug:'表示名'` を追加
- コミットの author は `tukimori19`、push は `git -c push.negotiate=true push origin main`（Claude Code の環境では作業ブランチ→PR→自分でマージ。試作も本番もマージ任せてOKとユーザー確認済み）

## 計測（Cloudflare Worker `src/worker.js` ＋ D1 `games-analytics`）
- `track.js` が閲覧・初回操作・Xシェアを自動で数える。スコアを送るゲームは `<script>window.__trackManual=true;</script>` を track.js の前に置き、開始時 `track('play')`、終了時 `track('score',n)`
- 管理画面 `/admin/`。`ADMIN_KEY` は Worker シークレットでユーザーだけが知る。聞かない・記録しない
- 自分の端末は `?notrack=1` か管理画面のボタンで計測から除外（localStorage `trk_off`）
- 再訪計測（2026-12-06〜）：track.js が localStorage `trk_last`（サイト）・`trk_last_<slug>`（ゲーム）に「最後に来た日:判定」だけを保存し、view イベントに `rv`/`rg`（前日以前に来ていれば1）を付ける。D1 の events に `rv`,`rg` 列（Worker が自動で ALTER）。`/api/stats` は daily/games に `mv`（計測できた訪問者）・`rvis`（再訪者）、さらに `recent`（直近7日のゲーム別 views/plays）と `first`（各ページの最初の記録日）、`todayGames`（今日のゲーム別 visitors/players、管理画面「今日来た人（ゲーム別）」）を返す
- 管理画面の「改良候補」ルール：直近7日の表示20以上かつプレイ率30%未満があれば最優先、なければ直近7日の「遊んだ人」（players＝プレイしたユニーク訪問者）1位（初記録から3日以内は除外）。プレイ率＝players÷visitors（plays は回数なので、ラウンドごとに数えるゲームでは表示より多くなる）
- 試作（`/proto/`）には track.js を入れない・`noindex`

## 作り方の流れ（毎回これ）
1. ユーザーが条件を出す（よく出る条件：簡単操作／爽快感／ストレスフリー／短時間／パッと見の見栄え・SNS映え／競える）
2. 4〜5案を出す（既存と被らないように）→ ユーザーが2〜3個選ぶ
3. 試作を `public/proto/<slug>/` に置いて push、URLを渡す。スマホで遊んでもらって本番を決める
4. 採用したら本番化チェックリスト（下）
5. Xに直接投稿（下の「宣伝」。Typefully は使わない）

### 本番化チェックリスト
- `tools/src/<slug>.html` の `<title>` から「（試作）」と `noindex`、タイトル画面の「試作版」を外す
- OGP: `og:*`・`twitter:card=summary_large_image`・絶対URL `https://games.tukimori19.workers.dev/<slug>/og.png`
- 計測フック（__trackManual / play / score）
- `og.png` を `tools/og/<slug>.html` などで描いて Playwright でスクショ、`thumb.jpg` は og.png を PIL で 480×252 に縮小
- ハブ・kit.js・admin の3か所に追加、`tools/build.py` の出力先を本番に、`git rm -r public/proto/<slug>`
- Playwright で本番URL（localhost）を自動プレイしてエラー0を確認

## ソースの置き場所（tools/）
- `tools/src/*.html` がテンプレート。`python3 tools/build.py [名前]` で public に書き出す
  - `/*HEAD*/`=common_head.html（明るいUI）、`/*DARK*/`=dark_head.html（暗いネオン系UI）、`/*COMMON*/`=common.js（rng・today・音・保存・シェア・flash 等）、`/*MOCHI*/`=mochi_draw.js
- 古いゲーム（sushi, onestroke, blackhole, mirrorcut, gravityseesaw, hanabi）は public 直書き
- `tools/og/*.html` = OGP画像の描画ページ、`tools/test/*.py` = Playwright の自動プレイテスト（パスは書き換えて使う）
- 確認用サーバー: `cd public && python3 -m http.server 8765`（バックグラウンドは `setsid nohup ... &`）

## 公開中のゲーム
| slug | 名前 | 中身 |
|---|---|---|
| onestroke | 一筆書きパズル | レベル制。全26問が手作りの「絵・星座・もちっこ」ステージ（`PICS` 配列：pic=色ぬり＋描きこみ、star=夜空の星座＋うっすら絵文字）、一筆書き成功で変身して図鑑（localStorage `os_dex`）に登録。📖図鑑から遊んだ問題を選び直せる。ランダム生成（なぞの星座）はユーザー希望で廃止、全クリア後は図鑑から選び直す。mochi型＝もちっこ（mochi_draw.js をインライン）を描く。カーソルのキャラももちっこ。問題の線＝元の形（v,e：完成絵の輪郭）＋難しくする追加の点と線（xv,xe）。追加分は `node tools/onestroke_harden.js` で計算して埋め込む（奇数の点ちょうど2個・形の内側・追加線は交差なし）。完成演出は元の形だけで描く（ユーザー希望：絵にぴったり合わせず、形が合っていればよい／もちっこは完成画面に出さず、なぞる時だけ）。テスト用 `window.__os` |
| blackhole | ブラックホール・スイーパー | 45秒で吸い尽くす |
| gravityseesaw | グラビティ・シーソー | 物理パズル（難易度はユーザーが遊んでから調整予定） |
| hanabi | 連鎖花火 | 1タップ連鎖、1日3発。音は効果音ラボ（launch.mp3＝打ち上げ、booms.mp3＝開く音8種を1.2秒おきに並べたスプライト） |
| hanabi（クリスマス版） | 連鎖花火 クリスマスの夜空 | **2026-12-25（日本時間）まで `/hanabi/` に自動で差し替え、26日0時から通常版に自動で戻る**（`src/worker.js` の `XMAS_LAST_DAY`。ハブの説明文も `public/index.html` の日付判定で戻る）。中身は `public/hanabi/xmas/`（直接開くと /hanabi/ へ転送）。`tools/gen_hanabi_xmas.py` が通常版に `tools/src/hanabi_xmas.js` を差し込んで作る（手で直さない）。1発10/20/35連鎖で雪の結晶・ツリー・もちっこサンタ（絵ではなく光の線）のしめの花火。左下もちっこサンタ・右下もちっこトナカイ、結果画像の下にも2匹。結果画像にサンタ花火は入れない（ユーザー希望）。計測は hanabi のまま |
| mochitower | もちもちタワー | もちっこ積み、30秒。16種の表情 |
| kaleido | 光の万華鏡 | 15秒なぞる＋完成ボタン。完成後はリングごとに逆回転する万華鏡アニメ、6秒ループの mp4 保存 |
| xmastree | ポンポン・クリスマスツリー | ボタンで飾りがツリーへ飛んでポン、💡でライトが巻きつく→点灯→スノードーム（振る・こすると雪）。完成時に鈴（/sounds/xmas_bell.mp3、ユーザー提供、音量0.3）。映え度＝数・種類・色・散らばり・ライト。`tools/src/xmas_core.html` を `tools/gen_xmas.py` で3つに書き出す（試作 proto/xmaslight・proto/xmasdome も残置） |
| snowflake | 雪の結晶カット | くさび形の紙を20秒切って広げる（12枚の鏡うつし）。切り離された部分は落ちる。繊細さ＝周長/√面積×10。完成した結晶が雪になって降る（次回タイトルでも）。練習は7色から選べる |
| mochistar | もちっこ 流れ星キャッチ | 頭の焼き網で流れ星をキャッチ、30秒（12/7公開）。星で本物の星座7種を完成、アイテムで7つの姿に変身（ちびもち〜でかもち）。いん石で目が回る。public 直書き（Kit 不使用・ユーザーが別チャットで作ったHTMLをそのまま公開）。テスト用 `window.__star`。OGPは `/home/claude/og_star.py` 相当（プレイ動画のコマ2枚＋タイトル） |

公開終了（2026-12-10、遊ばれていなかったので削除）：sushi・mirrorcut・paint・mochichain・mochitsuki。`public/<slug>/index.html` はトップへの転送ページだけ残す（SNSの古いリンク対策、`proto/mochichain`・`proto/mochitsuki` も同じ）。ソースは git 履歴と `tools/src`・`tools/test` に残っている。admin の NAMES は過去データ表示のため残す。

試作のまま残しているもの：`proto/oneshot`（ネオン・ワンショット）、`proto/domino`（ワンライン・ドミノ）、`proto/yakimochi`、`proto/washer`（高圧洗浄）、`proto/neon`（ネオン・スラッシュ）、`proto/seiza`（星座つなぎ）。どれも仕上げればすぐ本番にできる。

## ゲーム作りのノウハウ
- **ウケた路線**：暗い背景に光るもの（連鎖花火・万華鏡）、遊んだあとに絵が残るもの（ペンキ）、オリジナルキャラ「もちっこ」（`mochi_draw.js` の `PERSONAS` にスタンプ16種の顔と小物）
- **デイリー**：日本時間の日付（`Kit.today()`）を種に乱数 → その日は全員同じ盤面。練習モードはランダム
- **結果画面**：`Kit.result({game,el,ratio,score,fmt,text})` でランク絵文字バー（D〜SS）・今日のベスト・ほかのゲームが出る。`ratio` は自動プレイの点が S くらいになるように（機械は人よりかなり上手い）
- **結果画像**：1080×1350 の canvas を作って「画像を保存」。スマホは `navigator.share({files})`、だめならダウンロード。Xのシェア文はURL付き
- **画面**：論理サイズ 600×900 を画面に合わせて拡大縮小。`touch-action:none`。オーバーレイは `overflow:auto; justify-content:safe center`
- **加算合成（lighter）は重ねすぎると真っ白になる**。軌跡を残す系は透明度を低く（0.05〜0.2）
- **音**：Web Audio の合成で十分なことが多いが、リアルさが要る音（花火など）はユーザーが効果音ラボから渡してくれる。効果音ラボはクレジット不要・ゲーム内で鳴らすのはOK（素材の再配布はNG）。ffmpeg で切り出し・スプライト化
- **動画**：`canvas.captureStream()`＋`MediaRecorder`（mp4 を優先、なければ webm）。12回対称の模様は30度回すと元に戻るのでループが作れる
- **テスト**：Playwright（Python）で自動プレイ→スクショを横並びにして目で確認。IIFE で関数が外から呼べないゲームは `page.clock` で時間を早送り
- 日本語フォントは `/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc`（PIL で文字入れ）

## 宣伝
### X（Chrome から直接投稿）
- **2026-12-16〜 ユーザー希望で、Xは Typefully を通さず直接投稿する**。ミニPCの Chrome（Claude in Chrome、Xにログイン済み。内蔵ブラウザは未ログイン）を使う
  1. `x.com/home` を開き、左下のアカウントが @mochikkoomochi か確認（`/compose/post` のダイアログだと動画が裏のホーム側の欄に入ることがある）
  2. 投稿欄の file input に `file_upload` で動画・画像（合計10MB未満）→ 文章を入力（ハッシュタグの後は半角スペース）
  3. 「投稿を追加」で2つ目の欄を出し、ゲームのURLを入力
  4. **アカウント・2つの文章・動画をユーザーに見せてOKをもらってから**「すべて投稿」を押す
  5. プロフィールで2つとも出たか確認し、タブを閉じる
  - Chrome につながらないときは、ミニPCで Chrome を開いてもらうか、文章と動画を渡してスマホのXアプリから投稿してもらう
- **@mochikkoomochi**（表示名「月森」。旧ユーザー名 @0wmka、2026-12-16 時点で改名済み）、Typefully の social_set_id **371934**。形は2投稿のスレッド：1つ目＝紹介文＋ハッシュタグ（＋画像/動画）、2つ目のリプ＝URL
- Typefully（今は使わない）：無料枠は月10回まで。古い下書きが残っているだけなので、文章を使うときは get_draft で読む
- 文字数は加重280まで（日本語は1文字=2）
- 未整理：エラー下書き 12174010
- 12/12：12/7〜11 はゲーム告知が0本で、その日の訪問者も0だった（投稿した日だけ人が来る）。ゲーム紹介の下書き 12615742（連鎖花火）・12615743（一筆書き）・12615746（万華鏡）を作成、公開はユーザー。計測テストで `test-ping` という行が1件入っている（実訪問ではない）
- もちっこ ぷにぷに連鎖 12428839 は 12/5 19:26 に公開済み（URLは試作の /proto/mochichain/ → 本番化後は `public/proto/mochichain/index.html` を本番への転送ページとして残している。消さない）
- ポンポン・クリスマスツリーの下書き 12404850（動画 reel_xmastree.mp4 を添付・公開はユーザー）
- 雪の結晶カット：12380269 は 20:57 に公開済み（声なし動画）。ずんだもん動画版の下書き 12381115（同じ文の連投はXで弾かれやすいので文を変えた）
### note（tukimori1234）
- 1本目「AIと毎日1本ゲームを作って公開している話」 https://note.com/tukimori1234/n/n6731446bf1c2
- 2本目：元のタイトルは「noteを1本書いたら、訪問者が1日1人から7人になった」。公開後にユーザーが「AI」「ゲーム」を入れたタイトルに変更（正確なタイトルとURLは未確認）
- 書き方の希望：結論から先に／AIっぽい構成にしない（「はじめに」「まとめ」・箇条書きだらけ禁止、体験として語る）／ゲームサイトのリンクを入れる。noteは表が使えない
- 3本目（12/3）「AIに『インスタに投稿して』と言うだけでリールが出るようになった｜AIでゲームを作って5日目」の原稿（Doc）: https://claude.ai/artifact/6WmauNkhm8atRmmizdRvR1 。画像4枚（雪の結晶）入り。ハッシュタグ #AI #ゲーム制作 #個人開発 #ブラウザゲーム #Claude ＋その回のもの
- 12/3時点の数字：3本で計45PV（note内28・直接11・Google4）。1本目が22PV・スキ10・表示123
- noteへの投稿はコネクタなし → ユーザーのPCのClaudeアプリの内蔵ブラウザで note を操作して下書き保存まで（公開ボタンはユーザーに確認してから）。12/4に初挑戦する予定
- 学び：タイトルに「AI」「ゲーム」が入ると読まれやすい（note内の一覧と検索が主な入口）。noteから実際にサイトへ人が来た
### Instagram
- Windsor.ai for Social Media コネクタで投稿（2つ目のアカウント）。**投稿前に必ず連携アカウントを確認してユーザーに見せる**
- アカウントは **@mochimochi5743**（表示名「もちっこ」。旧ユーザー名 scat2279、2026-12-10 時点で改名済み）。投稿の execute_action の account は **17841462971216124**（get_data の account_id 28555244154148465 は使えない）
- 成績表（Data）: https://claude.ai/artifact/36dWCHNgPwfG5LAzy2wtr1 ／ リール企画テンプレ（Doc）: https://claude.ai/artifact/BsxtzdkQUrS8rYX5y3ULc3 。12/2〜7の5本は3秒以内の離脱が70〜100%・保存0 → 「結果を先に見せる冒頭」をテスト中
- 連鎖花火・結果ファースト版 reel_hanabi_v2.mp4（約10秒、冒頭に「タップ1回で42発！」、最後にコメントを促す帯）を 2026-12-10 投稿（media id 17952444900358443、https://www.instagram.com/mochimochi5743/reel/DgxDsEoBBjY/ ）。元版（離脱81.6%・平均視聴3秒）と比べる
- 連鎖花火クリスマス版 reel_hanabi_xmas_voice.mp4（約16秒、結果ファースト＋ずんだもん。2026-12-16 Instagram投稿済み、media id 17982646308153028。声なし版は reel_hanabi_xmas.mp4）。作り方は `tools/reel/rec_hanabixmas.py` → `compose_hanabixmas.py`。Xは 2026-12-16 に Chrome から直接投稿済み（Typefully 下書き 12722248 は不要）
- ずんだもん音声の取り込みには、ミニPCのClaudeアプリの前で `voice` フォルダの許可を押してもらう必要がある（スマホからは不可のことがある）
- 動画は公開URLで渡す → `public/media/` に置く（このリポジトリに push すればURLになる）
- **ユーザーが「インスタに投稿して」と言ったら（動画・画像付き）、動画/画像の作成 → `public/media/` に置いて push → 投稿文作成 → 連携アカウントを見せてOKをもらう → 投稿、まで自動で進める**。URLを置く作業をユーザーに頼まない
- 投稿済み：光の万華鏡（reel_kaleido.mp4）、もちっこスタンプ使用例（reel_mochikko_stamps.mp4）、もちっこ動くスタンプ＋ずんだもん音声（reel_mochikko_anime.mp4、動くスタンプは未承認のため削除希望→Windsorに削除権限がなくアプリから手動削除を案内）、もちっこ敬語スタンプ＋ずんだもん（reel_mochikko_keigo.mp4）、ポンポン・クリスマスツリー（reel_xmastree.mp4・ずんだもん＋鈴、2026-12-04）、もちっこ ぷにぷに連鎖（reel_mochichain.mp4・ずんだもん、2026-12-05、media id 18145492717718138）
- Windsor経由のInstagramは削除不可（instagram_manage_contents 権限なし。Facebook経由で再接続すれば可能）
- push直後は Cloudflare の反映前で Instagram がエラーになることがある → 2分ほど待って再実行、雪の結晶カット（reel_snowflake.mp4・ずんだもん音声入り、2026-12-03）
- もちっこLINEスタンプ「もちっこ｜のびる・ふくらむ毎日スタンプ」 https://line.me/S/sticker/38395355 。スタンプ画像の素材は未収録（ユーザーの16個プレビュー画像から切り出して使った）
- 投稿時は `thumb_offset`（ミリ秒）か `cover_url` でサムネの場面を指定する（指定しないと最初のフレーム＝無地背景がサムネになる）
- プロフィールのリンク欄にゲーム広場とLINEスタンプの2つを登録済み
- **リールはテンプレートで作る**：`tools/reel/`（`rec_<game>.py` で自動プレイ録画 → ずんだもん音声 → `compose.py <設定>.json` で字幕・効果音・声を合成）。手順は `tools/reel/README.md`。`page.clock.pause_at()` は秒で渡す（ミリ秒だと日付が壊れる）。連鎖花火のリール reel_hanabi.mp4（2026-12-06 Instagram投稿済み、media id 17938671450420321）。もちっこ もちつきのリール reel_mochitsuki.mp4（2026-12-06 Instagram投稿済み https://www.instagram.com/scat2279/reel/Dgm2chohEDQ/ 、Xは Typefully 下書き 12451043）。Windsor の create_video_post は60秒でタイムアウトしても投稿は成功していることがある → 再実行せず、内蔵ブラウザで instagram.com/scat2279/reels/ を開いて確認する
- 流れ星キャッチのリール reel_mochistar.mp4（ユーザー提供のプレイ動画＋ずんだもん、設定 `tools/reel/mochistar.json`）を 2026-12-07 Instagram投稿（media id 18113788346629790）。Xは Typefully 下書き 12476920（動画添付・公開はユーザー）。push直後は動画URLが404→Instagram側でERRORになる。反映を確認し、2分ほど待ってから `?v=2` を付けて再実行したら成功
- **ずんだもん音声（2026-12-06〜）**：ユーザーのミニPCの Docker で VOICEVOX エンジンが常時動き、n8n の Webhook `POST localhost:5678/webhook/zunda`（`{"text","name"}`）で `C:\Users\Satoshi\Documents\AI-Automation\voice\<name>.wav` に保存される。内蔵ブラウザの n8n タブから javascript_tool で fetch → `device_stage_files` で取り込む。詳しくは `tools/reel/README.md`。旧方式（VOICEVOXアプリの画面操作・コンテナでの VOICEVOX core）は使わない。**内蔵ブラウザのダウンロードで音声を渡さない**（保存ダイアログが毎回ユーザーの画面に出る）。投稿文と動画に「VOICEVOX:ずんだもん」のクレジット必須
- リールは 1080×1920：PIL でタイトル入りの背景を作り、ffmpeg で動画を重ねる。投稿文には「プロフィールのリンクから遊べます」（投稿内のURLは押せない）

## もちっこLINEスタンプ
- キャラ設定書（Design）: https://claude.ai/artifact/NNGjbPVPCbYoGgJeDVA9NS ／ 第2弾言葉リスト（Doc）: https://claude.ai/artifact/HNec5qbcV8k11Tes8P8gu1
- 設定：のんびり屋でもちもち、好きなものはもちもちしたもの、兄弟にもちきなこ・もちいそべ
- `tools/stickers/`：スタンプ生成（sticker.html＝mochi_draw.js＋小物、render.py の S にセリフ・顔・小物を並べる → Playwright で 2x 描画 → 余白10pxで 370×320 に縮小、main 240×240・tab 96×74）。フォントは M PLUS Rounded 1c 900（npm @fontsource）。mochi_draw.js は tools/src からコピーして同じフォルダに置く
- アニメーションスタンプ（癒し系16個：ごくらく〜・すやぁ…・ほっこり・ぎゅ〜・ととのう〜・ふなたび〜・ぬくぬく・ゆら〜り・ぽかぽか・ぷは〜・ぷかぷか・きれい〜・おさんぽ・きもちい〜・ふわふわ・ごろごろ）は `tools/stickers/anime16/`（APNG 320×270・12コマ・2回ループ、main・tab付き。ユーザーが別チャットで作ったもの）
- 第2弾「敬語・お仕事」24個を作成（2026-12-03）。シリーズ計画：第3弾 感情・リアクション／第4弾 友人・家族／第5弾 季節・イベント

## 分かっていること（アクセス）
- 最初は訪問者ほぼ自分だけ → noteを出した翌日に1日7人。流入元に note.com・t.co
- ハブに来ても遊ばずに帰る人がいた → ハブにサムネを付けた
- アメリカからのアクセスはリンクプレビューのボットが多い
