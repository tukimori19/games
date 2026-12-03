import json, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image

S = [
 dict(id='01_otsukare', text='お疲れさまです', col='genki', face='smile', props=['tea']),
 dict(id='02_ohayou', text='おはよう\nございます', col='genki', face='happy', arms='up', body=dict(h=290), props=['nametag', 'sparkle']),
 dict(id='03_osaki', text='お先に\n失礼します', col='naruhodo', face='smile', props=['bag', 'wave'], body=dict(dx=20)),
 dict(id='04_yoroshiku', text='よろしく\nお願いします', col='onegai', face='smile', body=dict(rot=.38, dx=-20), props=['smallSpark']),
 dict(id='05_arigatou', text='ありがとう\nございます', col='kansha', face='smile', arms=True, body=dict(rot=.15), props=['hearts']),
 dict(id='06_moushiwake', text='申し訳\nございません', col='ayamaru', face='cry', body=dict(w=390, h=150), props=['drop']),
 dict(id='07_shouchi', text='承知しました', col='ryokai', face='sure', props=['nametag', 'salute', 'smallSpark']),
 dict(id='08_kakunin', text='確認します', col='naruhodo', face='sure', props=['glasses'], body=dict(dx=-20)),
 dict(id='09_kakunin_zumi', text='確認しました', col='ryokai', face='happy', props=['check'], body=dict(dx=-50)),
 dict(id='10_shoushou', text='少々\nお待ちください', col='onegai', face='sure', props=['hourglass'], body=dict(dx=-40)),
 dict(id='11_ryoukai', text='了解です', col='ryokai', face='ok', props=['okplate'], body=dict(dx=-50)),
 dict(id='12_naruhodo', text='なるほどです', col='naruhodo', face='sure', arms=True, props=['bulb']),
 dict(id='13_tasukari', text='助かります', col='kansha', face='smile', body=dict(w=340, h=185), props=['relief']),
 dict(id='14_gokakunin', text='ご確認\nお願いします', col='onegai', face='dot', props=['paper']),
 dict(id='15_kaigi', text='会議中です', col='yoru', face='sure', body=dict(h=230, dx=-50), props=['meeting', 'zipper']),
 dict(id='16_omedetou', text='おめでとう\nございます', col='kansha', face='happy', arms='up', body=dict(h=230), props=['kusudama']),
 dict(id='17_sasuga', text='さすがです', col='genki', face='happy', props=['clap', 'sparkle']),
 dict(id='18_okuremasu', text='遅れます、\nすみません', col='ayamaru', face='x', body=dict(rot=.28, dx=30), props=['run', 'sweat2']),
 dict(id='19_odaiji', text='お大事に\nなさってください', col='kansha', face='smile', props=['medicine'], body=dict(dx=-40)),
 dict(id='20_ganbari', text='がんばり\nましょう', col='genki', face='happy', props=['hachimaki']),
 dict(id='21_osoreirimasu', text='恐れ入ります', col='onegai', face='x', body=dict(w=280, h=200), props=['mojimoji']),
 dict(id='22_nochihodo', text='後ほど\n連絡します', col='naruhodo', face='wink', props=['phone'], body=dict(dx=-30)),
 dict(id='23_teiji', text='定時です！', col='genki', face='happy', arms='up', body=dict(h=290, dx=50), props=['clock']),
 dict(id='24_shouchi_puku', text='承知しました…', col='okoru', face='angry', puff=True, sub='ぷくー', props=['salute','anger']),
]

only = sys.argv[1:]
os.makedirs('out2x', exist_ok=True); os.makedirs('stickers', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 740, 'height': 640})
    pg.goto('file://' + os.path.abspath('sticker.html')); pg.evaluate('document.fonts.load("900 40px R","承知おはよう")'); pg.wait_for_timeout(800)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for s in S:
        if only and s['id'] not in only: continue
        spec = dict(s); spec['col'] = pg.evaluate(f'COL["{s["col"]}"]')
        pg.evaluate('s=>draw(s)', spec)
        f = f'out2x/{s["id"]}.png'
        pg.locator('#c').screenshot(path=f, omit_background=True)
        Image.open(f).resize((370, 320), Image.LANCZOS).save(f'stickers/{s["id"]}.png')
    b.close()
print('errors', errs)
