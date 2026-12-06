// 匿名アクセス計測（Cookieなし・個人情報なし）。/api/e に送るだけの小さなスクリプト。
(function () {
  try {
    // ?notrack=1 でこの端末を計測から除外、?notrack=0 で解除（管理画面のボタンでも切替可）
    var m = /[?&]notrack=([01])/.exec(location.search);
    if (m) { try { if (m[1] === '1') localStorage.setItem('trk_off', '1'); else localStorage.removeItem('trk_off') } catch (e) {} }
    var off = false; try { off = localStorage.getItem('trk_off') === '1' } catch (e) {}
    if (location.protocol === 'file:' || off) { window.track = function () {}; return; }
    var seg = location.pathname.split('/').filter(Boolean)[0] || 'hub';
    // 再訪フラグ：端末に「最後に来た日（日本時間）」だけを保存し、前日以前に来ていれば 1。
    // 個人を識別するIDは作らない。サイト全体(rv)とこのゲーム(rg)の2種類。
    var today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
    function back(k) {
      try {
        // 保存形式 "YYYY-MM-DD:f"（f=その日の判定）。同じ日の2回目以降も同じ判定を返す
        var v = localStorage.getItem(k) || '', day = v.slice(0, 10);
        if (day === today) return v.slice(11) === '1' ? 1 : 0;
        var f = day && day < today ? 1 : 0;
        localStorage.setItem(k, today + ':' + f);
        return f;
      } catch (e) { return undefined; }
    }
    var rv = back('trk_last'), rg = back('trk_last_' + seg);
    function send(t, s) {
      try {
        var o = { t: t, g: seg, s: s == null ? undefined : Math.round(s), r: document.referrer };
        if (t === 'view') { o.rv = rv; o.rg = rg; }
        var d = JSON.stringify(o);
        if (navigator.sendBeacon) navigator.sendBeacon('/api/e', new Blob([d], { type: 'text/plain' }));
        else fetch('/api/e', { method: 'POST', body: d, keepalive: true });
      } catch (e) {}
    }
    window.track = send;
    send('view');
    var played = false;
    function first() {
      if (played) return; played = true;
      if (seg === 'hub' || window.__trackManual) return;
      send('play');
    }
    addEventListener('pointerdown', first, { once: true, capture: true });
    addEventListener('keydown', first, { once: true, capture: true });
    document.addEventListener('click', function (e) {
      var a = e.target && e.target.closest && e.target.closest('a[href*="intent/tweet"]');
      if (a) send('share');
    }, true);
  } catch (e) {}
})();
