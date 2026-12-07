// 共通キット：結果画面の「ランク表示・今日のベスト・ほかのゲーム」とシェア文を作る。
// 使い方: Kit.result({game:'sushi', el:結果パネル要素, ratio:0〜1以上, label:'1234点', score:数値, lower:false})
//   → シェア用テキスト（ランク絵文字バー・日付・ハッシュタグ入り）を返す。
(function () {
  var GAMES = [
    { id: 'sushi', name: 'お寿司キャラ合体パズル', icon: '🍣', tag: '同じお寿司をタップして合体' },
    { id: 'onestroke', name: '一筆書きパズル', icon: '✏️', tag: '全部の線を1回ずつなぞる' },
    { id: 'blackhole', name: 'ブラックホール・スイーパー', icon: '🕳️', tag: '指がブラックホール！45秒で吸い尽くせ' },
    { id: 'mirrorcut', name: 'ミラー・カット', icon: '🔪', tag: '食べ物をぴったり半分こ' },
    { id: 'gravityseesaw', name: 'グラビティ・シーソー', icon: '⚖️', tag: '消すと傾く物理パズル' },
    { id: 'hanabi', name: '連鎖花火', icon: '🎆', tag: '1タップで夜空を満開に' },
    { id: 'mochitower', name: 'もちもちタワー', icon: '🍡', tag: 'もちっこを30秒で積み上げろ' },
    { id: 'paint', name: 'ペンキ爆弾アート', icon: '🎨', tag: 'ベチャッと塗って作品づくり' },
    { id: 'kaleido', name: '光の万華鏡', icon: '🔮', tag: 'なぞるだけで光の模様' },
    { id: 'snowflake', name: '雪の結晶カット', icon: '❄️', tag: '切って広げて雪の結晶' },
    { id: 'mochichain', name: 'もちっこ ぷにぷに連鎖', icon: '🎅', tag: '1タップで大連鎖' },
    { id: 'mochitsuki', name: 'もちっこ もちつき', icon: '🍡', tag: 'リズムでぺったん、もちっこを育てる' },
    { id: 'mochistar', name: 'もちっこ 流れ星キャッチ', icon: '🌠', tag: '流れ星を集めて星座をつくる' },
    { id: 'xmastree', name: 'ポンポン・クリスマスツリー', icon: '🎄', tag: '押すだけでツリーが完成' }
  ];
  var RANKS = [['D', 0], ['C', .2], ['B', .4], ['A', .6], ['S', .8], ['SS', 1]];

  function today() {
    var d = new Date(Date.now() + 9 * 3600e3); // 日本時間で日付を切り替える
    return d.toISOString().slice(0, 10);
  }
  function seedRand(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) } return function () { h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296 } }
  function rankOf(r) { var k = 'D'; RANKS.forEach(function (x) { if (r >= x[1]) k = x[0] }); return k }
  function bar(r) {
    if (r >= 1) return '🟪🟪🟪🟪🟪👑';
    var n = Math.max(1, Math.min(5, Math.ceil(r * 5))), s = '';
    for (var i = 0; i < 5; i++) s += i < n ? (n <= 1 ? '🟥' : n <= 2 ? '🟧' : n <= 3 ? '🟨' : '🟩') : '⬜';
    return s;
  }
  // 今日のおすすめ（日替わり・全員共通）
  function pick(n, exclude) {
    var rnd = seedRand(today() + (exclude || '')), list = GAMES.filter(function (g) { return g.id !== exclude });
    for (var i = list.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)); var t = list[i]; list[i] = list[j]; list[j] = t }
    return list.slice(0, n);
  }
  var css = '.kit{margin:10px auto 0;max-width:340px;width:100%;font-size:13px;text-align:left;color:inherit}' +
    '.kit .kr{display:flex;align-items:center;justify-content:center;gap:8px;font-size:18px;letter-spacing:1px}' +
    '.kit .kr b{font-size:20px;padding:0 8px;border-radius:8px;background:#ffe45c;color:#3d2314}' +
    '.kit .kd{text-align:center;opacity:.85;margin:4px 0 8px;font-size:12px}' +
    '.kit .km{font-weight:800;font-size:12px;opacity:.8;margin:8px 0 4px;text-align:center}' +
    '.kit a.kg{display:flex;align-items:center;gap:8px;padding:7px 10px;margin:5px 0;border-radius:10px;background:rgba(255,255,255,.88);color:#3d2314;text-decoration:none;border:2px solid rgba(61,35,20,.35);box-shadow:0 2px 0 rgba(61,35,20,.35)}' +
    '.kit a.kg i{font-style:normal;font-size:20px}.kit a.kg b{display:block;font-size:13px}.kit a.kg small{display:block;font-size:11px;opacity:.75}';
  function style() { if (document.getElementById('kit-css')) return; var s = document.createElement('style'); s.id = 'kit-css'; s.textContent = css; document.head.appendChild(s) }
  function el(t, c, txt) { var e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e }

  function result(o) {
    style();
    var day = today(), key = 'kit_day_' + o.game, best = null, isBest = false;
    try { var v = JSON.parse(localStorage.getItem(key) || 'null'); if (v && v.d === day) best = v.s } catch (e) {}
    if (o.score != null) {
      if (best == null || (o.lower ? o.score < best : o.score > best)) { isBest = best != null; best = o.score; try { localStorage.setItem(key, JSON.stringify({ d: day, s: best })) } catch (e) {} }
    }
    var r = Math.max(0, o.ratio || 0), rk = rankOf(r), b = bar(r);
    var box = o.el && (o.el.querySelector('.kit') || o.el.appendChild(el('div', 'kit')));
    if (box) {
      box.replaceChildren();
      var kr = el('div', 'kr'); kr.append(el('span', '', b), el('b', '', rk)); box.append(kr);
      if (best != null && o.fmt) box.append(el('div', 'kd', (isBest ? '🎉 今日のベスト更新！ ' : '今日のベスト ') + o.fmt(best)));
      box.append(el('div', 'km', 'ほかのゲームも遊ぶ'));
      pick(o.n || 2, o.game).forEach(function (g) {
        var a = el('a', 'kg'); a.href = (window.KIT_BASE || '') + '/' + g.id + '/'; if (window.KIT_BASE) { a.target = '_blank'; a.rel = 'noopener' }
        var t = el('span'); t.append(el('b', '', g.name), el('small', '', g.tag));
        a.append(el('i', '', g.icon), t); box.append(a);
      });
    }
    var md = day.slice(5).replace('-', '/').replace(/^0/, '');
    return (o.text || '') + '\n' + b + ' ランク' + rk + '\n📅 ' + md + ' の挑戦 #ひまつぶしゲーム広場';
  }
  window.Kit = { result: result, games: GAMES, pick: pick, today: today };
})();
