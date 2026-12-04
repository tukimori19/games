# xmas_core.html から3つの試作を作る
core=open("tools/src/xmas_core.html").read()
V={'xmaslight': {'MODE': 'light', 'TITLE': '光のツリー点灯式', 'NAME': '光のツリー点灯式', 'TAG': '光のツリー点灯式', 'DESC': 'ツリーをタップして飾りつけ、<br>なぞるとライトの電線が付くよ。<br>最後に<b>「点灯！」</b>でイルミネーション✨', 'WATCH': '✨ ツリーをながめる'}, 'xmasdome': {'MODE': 'dome', 'TITLE': 'スノードームツリー', 'NAME': 'スノードームツリー', 'TAG': 'スノードームツリー', 'DESC': 'ツリーをタップして飾りつけたら、<br><b>スノードーム</b>に閉じこめよう。<br>スマホを振ると雪が舞うよ❄', 'WATCH': '❄ ドームを振ってながめる'}, 'xmastree': {'MODE': 'combo', 'TITLE': 'ポンポン・クリスマスツリー', 'NAME': 'ポンポン・クリスマスツリー', 'TAG': 'ポンポンツリー', 'DESC': 'ボタンを押すだけで飾りがツリーへ<b>ポン！</b><br>💡でライトがくるっと巻きつくよ。<br>最後は点灯して<b>スノードーム</b>に❄', 'WATCH': '❄ ドームを振ってながめる'}}
for slug,v in V.items():
  t=core.replace("__SLUG__",slug)
  for k,val in v.items():t=t.replace("__"+k+"__",val)
  open(f"tools/src/{slug}.html","w").write(t)

# 本番にしたもの
PROD={"xmastree":dict(desc="ボタンを押すだけで飾りがツリーへポン！ 💡でライトが巻きつき、最後は点灯してスノードームに。振ると雪が舞うクリスマスツリーゲーム。",title="ポンポン・クリスマスツリー｜押すだけでツリーが完成")}
U="https://games.tukimori19.workers.dev/"
for slug,o in PROD.items():
  p=f"tools/src/{slug}.html";t=open(p).read()
  name=V[slug]["NAME"]
  t=t.replace('<meta name="robots" content="noindex">\n','').replace(name+'（試作）| ',name+' | ').replace('  <div class="sub">試作版</div>\n','')
  meta=f"""<meta name="description" content="{o['desc']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ひまつぶしゲーム広場">
<meta property="og:title" content="{o['title']}">
<meta property="og:description" content="{o['desc']}">
<meta property="og:url" content="{U}{slug}/">
<meta property="og:image" content="{U}{slug}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{o['title']}">
<meta name="twitter:description" content="{o['desc']}">
<meta name="twitter:image" content="{U}{slug}/og.png">
<script>window.__trackManual=true;</script>
<script src="/track.js" defer></script>
"""
  t=t.replace('<script src="/kit.js"></script>',meta+'<script src="/kit.js"></script>',1)
  assert 'noindex' not in t and '試作' not in t
  open(p,'w').write(t)
