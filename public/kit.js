// 共通キット：結果画面の「ランク表示・今日のベスト・連続日数・今日の3本・次のゲーム」とシェア文を作る。
// 連続日数と「今日遊んだゲーム」は端末の localStorage（hg_streak / hg_today）にだけ保存する。
// 使い方: Kit.result({game:'sushi', el:結果パネル要素, ratio:0〜1以上, label:'1234点', score:数値, lower:false})
//   → シェア用テキスト（ランク絵文字バー・日付・ハッシュタグ入り）を返す。
(function () {
  var GAMES = [
    { id: 'onestroke', name: '一筆書きパズル', icon: '✏️', tag: '一筆書きで絵や星座が完成' },
    { id: 'blackhole', name: 'ブラックホール・スイーパー', icon: '🕳️', tag: '指がブラックホール！45秒で吸い尽くせ' },
    { id: 'gravityseesaw', name: 'グラビティ・シーソー', icon: '⚖️', tag: '消すと傾く物理パズル' },
    { id: 'hanabi', name: '連鎖花火', icon: '🎆', tag: '1タップで夜空を満開に' },
    { id: 'mochitower', name: 'もちもちタワー', icon: '🍡', tag: 'もちっこを30秒で積み上げろ' },
    { id: 'kaleido', name: '光の万華鏡', icon: '🔮', tag: 'なぞるだけで光の模様' },
    { id: 'snowflake', name: '雪の結晶カット', icon: '❄️', tag: '切って広げて雪の結晶' },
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
  // 今日の3本（日替わり・全員共通）
  function daily() { return pick(3, ''); }
  function load(k) { try { return JSON.parse(localStorage.getItem(k) || 'null') } catch (e) { return null } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) {} }
  function prevDay(d) { return new Date(new Date(d + 'T00:00:00Z').getTime() - 864e5).toISOString().slice(0, 10) }
  // 遊んだ記録をつける（同じ日に何回呼んでもOK）
  function mark(game) {
    var d = today(), t = load('hg_today');
    if (!t || t.d !== d) t = { d: d, g: [] };
    if (game && t.g.indexOf(game) < 0) t.g.push(game);
    put('hg_today', t);
    var st = load('hg_streak') || { last: '', n: 0 };
    if (st.last !== d) { st.n = st.last === prevDay(d) ? st.n + 1 : 1; st.last = d; put('hg_streak', st) }
    return status();
  }
  // 今の状態：連続日数（今日か昨日まで続いていれば有効）・今日遊んだゲーム・今日の3本
  function status() {
    var d = today(), t = load('hg_today'), st = load('hg_streak');
    var played = t && t.d === d ? t.g : [];
    var n = st && (st.last === d || st.last === prevDay(d)) ? st.n : 0;
    var three = daily().map(function (g) { return { id: g.id, name: g.name, icon: g.icon, tag: g.tag, done: played.indexOf(g.id) >= 0 } });
    return { streak: n, today: !!(st && st.last === d), played: played, three: three };
  }
  // 次に遊ぶゲーム：今日の3本のうち未プレイ → ほかの未プレイ → 残り
  function next(n, exclude) {
    var s = status(), out = [], seen = {}; seen[exclude] = 1;
    function add(g) { if (out.length < n && !seen[g.id]) { seen[g.id] = 1; out.push(g) } }
    s.three.forEach(function (g) { if (!g.done) add(g) });
    pick(GAMES.length, exclude).forEach(function (g) { if (s.played.indexOf(g.id) < 0) add(g) });
    pick(GAMES.length, exclude).forEach(add);
    return out;
  }
  function checks(s) { return s.three.map(function (g) { return g.done ? '✅' : '⬜' }).join('') }

  var css = '.kit{margin:10px auto 0;max-width:340px;width:100%;font-size:13px;text-align:left;color:inherit}' +
    '.kit .kr{display:flex;align-items:center;justify-content:center;gap:8px;font-size:18px;letter-spacing:1px}' +
    '.kit .kr b{font-size:20px;padding:0 8px;border-radius:8px;background:#ffe45c;color:#3d2314}' +
    '.kit .kd{text-align:center;opacity:.85;margin:4px 0 8px;font-size:12px}' +
    '.kit .km{font-weight:800;font-size:12px;opacity:.8;margin:8px 0 4px;text-align:center}' +
    '.kit a.kg{display:flex;align-items:center;gap:8px;padding:7px 10px;margin:5px 0;border-radius:10px;background:rgba(255,255,255,.88);color:#3d2314;text-decoration:none;border:2px solid rgba(61,35,20,.35);box-shadow:0 2px 0 rgba(61,35,20,.35)}' +
    '.kit .ks{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;font-weight:800;font-size:13px;margin:6px 0 2px}' +
    '.kit .ks span{padding:2px 10px;border-radius:999px;background:rgba(255,228,92,.9);color:#3d2314}' +
    '.kit a.kg em{margin-left:auto;font-style:normal;font-size:10px;font-weight:800;padding:1px 6px;border-radius:6px;background:#e8412f;color:#fff;white-space:nowrap}' +
    '.kit a.ki{display:block;margin-top:10px;text-align:center;font-size:12px;font-weight:700;color:inherit;opacity:.85;text-decoration:none}.kit a.ki u{text-decoration:underline}' +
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
    var r = Math.max(0, o.ratio || 0), rk = rankOf(r), b = bar(r), ss = mark(o.game), three = {};
    ss.three.forEach(function (g) { three[g.id] = 1 });
    var box = o.el && (o.el.querySelector('.kit') || o.el.appendChild(el('div', 'kit')));
    if (box) {
      box.replaceChildren();
      var kr = el('div', 'kr'); kr.append(el('span', '', b), el('b', '', rk)); box.append(kr);
      if (best != null && o.fmt) box.append(el('div', 'kd', (isBest ? '🎉 今日のベスト更新！ ' : '今日のベスト ') + o.fmt(best)));
      var ks = el('div', 'ks'); ks.append(el('span', '', '🔥 ' + ss.streak + '日連続'), el('span', '', '今日の3本 ' + checks(ss))); box.append(ks);
      box.append(el('div', 'km', '次はこれ'));
      next(o.n || 2, o.game).forEach(function (g) {
        var a = el('a', 'kg'); a.href = (window.KIT_BASE || '') + '/' + g.id + '/'; if (window.KIT_BASE) { a.target = '_blank'; a.rel = 'noopener' }
        var t = el('span'); t.append(el('b', '', g.name), el('small', '', g.tag));
        a.append(el('i', '', g.icon), t); if (three[g.id]) a.append(el('em', '', '今日の3本')); box.append(a);
      });
      var ki = el('a', 'ki'); ki.href = 'https://www.instagram.com/mochimochi5743/'; ki.target = '_blank'; ki.rel = 'noopener noreferrer';
      ki.append(el('span', '', '🎬 新作の動画はインスタで '), el('u', '', '@mochimochi5743')); box.append(ki);
    }
    var md = day.slice(5).replace('-', '/').replace(/^0/, '');
    return (o.text || '') + '\n' + b + ' ランク' + rk + '\n📅 ' + md + ' 今日の3本' + checks(ss) + ' 🔥' + ss.streak + '日連続 #ひまつぶしゲーム広場';
  }
  window.Kit = { result: result, games: GAMES, pick: pick, today: today, daily: daily, mark: mark, status: status, next: next };
})();
