# リールの作り方（ずんだもん音声つき・1080×1920）

連鎖花火（2026-12-06）で作った流れ。ゲームを変えるときは 1 と 3 だけ書き換える。

## 1. 自動プレイを録画する（コンテナ）
- `cd public && setsid nohup python3 -m http.server 8765 &`
- 作業フォルダ（例 `/home/claude/reel`）で `python3 /home/claude/games/tools/reel/rec_hanabi.py`
  → `frames/f0000.jpg…`（viewport 432×768 × 2.5 = 1080×1920）と `events.json`（`[秒, "shot1"]` などの出来事）
- 他のゲームは `rec_hanabi.py` をコピーして「遊び方」の部分を書き換える。出来事の名前（start / shot1 / end1 …）は自由
- **`page.clock.pause_at()` は秒で渡す**（ミリ秒を渡すと遠い未来になり、日付表示が「00/07」のように壊れる）
- ゲームの関数はIIFEの中にあって外から差し替えられない。音のタイミングは画面の状態（例：消えた玉の数）の変化から拾う
- 録ったら数コマを横並びにして目で確認してから次へ

## 2. ずんだもんの声を作る（ユーザーのミニPC）
- ミニPCの Docker で VOICEVOX エンジンが常時動いている（`localhost:50021`、PCの中からだけ）
- n8n のワークフロー「ずんだもん音声を作る」（Webhook `POST http://localhost:5678/webhook/zunda`）が声を作って
  `C:\Users\Satoshi\Documents\AI-Automation\voice\<name>.wav` に保存する
  - 送るもの: `{"text": "セリフ", "name": "z1", "speaker": 3, "speed": 1.1}`（speaker・speed は省略可。3＝ずんだもんノーマル）
  - 呼び方: Claudeアプリの内蔵ブラウザで n8n のタブ（localhost:5678）を開き、javascript_tool で `fetch('/webhook/zunda', …)`
- 取り込み: `device_stage_files` で z1.wav… を取り込み、作業フォルダの `voice/` に置く
- **やってはいけない**: 内蔵ブラウザからのダウンロードで渡す（2個目から保存ダイアログが毎回ユーザーの画面に出る）。
  device_bash（PCの中のLinux）からは PC の localhost に届かない。VOICEVOX アプリの画面操作も不要になった

## 3. 合成する（コンテナ）
- 設定ファイル（例 `hanabi.json`）にセリフと開始位置（秒、または `"shot1+0.9"` のように出来事＋秒）を書く
- プレビュー: `python3 compose.py hanabi.json 3 10 21` → `p_3.jpg` などを目で確認
- 本番: `python3 compose.py hanabi.json` → mp4
- 字幕は画面下（y=1560）、最後に `cta` の帯、右下に「VOICEVOX:ずんだもん」。声が重ならないよう自動でずらす
- 効果音は `sfx` を書いたときだけ（花火用：打ち上げ＋開く音のスプライト）

## 4. 投稿
- できた mp4 を `public/media/` に置いて push → Instagram（Windsor.ai）／X（ミニPCの Chrome から直接投稿）へ。CLAUDE.md の「宣伝」を参照
- 投稿文に「VOICEVOX:ずんだもん」のクレジット必須

## メモ（もちっこ もちつき・2026-12-06）
- Python の Playwright が無い環境では Node 版で録画：`node tools/reel/rec_mochitsuki.js`（作業フォルダで実行、出力は同じ frames/ と events.json）
- ゲーム音は録画に入らないので、Web Audio の合成音は `synth_mochitsuki.py` で events.json から作り直して `game.wav` に → 設定JSONの `"bgm": {"path": "game.wav", "gain": 0.45}` で下に敷く
- 声は n8n で `name` を `mt1`… のように付けて作り、取り込んだあと `voice/z1.wav`… にリネーム
- 日本語フォントは NotoSansCJK-Black が無ければ Bold を使う（`apt-get install fonts-noto-cjk`）
