# xmas_core.html から3つの試作を作る
core=open("tools/src/xmas_core.html").read()
V={'xmaslight': {'MODE': 'light', 'TITLE': '光のツリー点灯式', 'NAME': '光のツリー点灯式', 'TAG': '光のツリー点灯式', 'DESC': 'ツリーをタップして飾りつけ、<br>なぞるとライトの電線が付くよ。<br>最後に<b>「点灯！」</b>でイルミネーション✨', 'WATCH': '✨ ツリーをながめる'}, 'xmasdome': {'MODE': 'dome', 'TITLE': 'スノードームツリー', 'NAME': 'スノードームツリー', 'TAG': 'スノードームツリー', 'DESC': 'ツリーをタップして飾りつけたら、<br><b>スノードーム</b>に閉じこめよう。<br>スマホを振ると雪が舞うよ❄', 'WATCH': '❄ ドームを振ってながめる'}, 'xmastree': {'MODE': 'combo', 'TITLE': 'ポンポン・クリスマスツリー', 'NAME': 'ポンポン・クリスマスツリー', 'TAG': 'ポンポンツリー', 'DESC': 'ボタンを押すだけで飾りがツリーへ<b>ポン！</b><br>💡でライトがくるっと巻きつくよ。<br>最後は点灯して<b>スノードーム</b>に❄', 'WATCH': '❄ ドームを振ってながめる'}}
for slug,v in V.items():
  t=core.replace("__SLUG__",slug)
  for k,val in v.items():t=t.replace("__"+k+"__",val)
  open(f"tools/src/{slug}.html","w").write(t)
