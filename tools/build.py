"""src/ のテンプレートから public/ の index.html を組み立てる。
使い方: python3 tools/build.py            （全部）
        python3 tools/build.py kaleido    （指定のみ）
テンプレート内の置き換え: /*HEAD*/=common_head.html, /*DARK*/=dark_head.html,
/*COMMON*/=common.js, /*MOCHI*/=mochi_draw.js（もちっこ描画）
"""
import os,sys
T=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(T);S=os.path.join(T,'src')
rd=lambda n:open(os.path.join(S,n),encoding='utf-8').read()
# テンプレート名 → 出力先（public/ 以下）。試作は proto/xxx、本番は xxx
# paint・mochitsuki は 2026-12-10 に公開終了（tools/src に原本だけ残す。復活させるときはここに戻す）
TARGETS={'mochitower':'mochitower','kaleido':'kaleido',
         'yakimochi':'proto/yakimochi','washer':'proto/washer','neon':'proto/neon','seiza':'proto/seiza','snowflake':'snowflake','xmaslight':'proto/xmaslight','xmasdome':'proto/xmasdome','xmastree':'xmastree','oneshot':'proto/oneshot'}
rep={'/*HEAD*/':rd('common_head.html'),'/*DARK*/':rd('dark_head.html'),'/*COMMON*/':rd('common.js'),'/*MOCHI*/':rd('mochi_draw.js')}
for n,dst in TARGETS.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    s=rd(n+'.html')
    for k,v in rep.items():s=s.replace(k,v)
    out=os.path.join(ROOT,'public',dst);os.makedirs(out,exist_ok=True)
    open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(s);print('built',dst)
