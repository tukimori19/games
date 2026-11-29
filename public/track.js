// 匿名アクセス計測（Cookieなし・個人情報なし）。/api/e に送るだけの小さなスクリプト。
(function () {
  try {
    if (location.protocol === 'file:') { window.track = function () {}; return; }
    var seg = location.pathname.split('/').filter(Boolean)[0] || 'hub';
    function send(t, s) {
      try {
        var d = JSON.stringify({ t: t, g: seg, s: s == null ? undefined : Math.round(s), r: document.referrer });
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
