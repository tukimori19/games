// 一筆書きパズルの「絵・星座」ステージを難しくする（追加の点 xv と線 xe を計算して表示する）
// 使い方: node tools/onestroke_harden.js  → 各ステージの xv/xe を JSON で出す（python で index.html に埋め込む）
// ルール：元の形の線(e)は消さない。追加の点は形の内側。奇数の点はちょうど2個（スタート地点が決まる＝難しい）。
//        点どうし0.11以上・線と点0.075以上・同じ点から出る線の角度0.45rad以上・追加の線は他の線と交差しない
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../public/onestroke/index.html', 'utf8');
const a = src.indexOf('const PICS=['), b = src.indexOf('const NPICS');
const rngSrc = src.match(/function rng\(seed\)\{[^\n]*\}/)[0];
eval(rngSrc);
const PICS = eval(src.slice(a, b).replace(/^const PICS=/, '').replace(/;\s*$/, ''));

function distPS(p, a, b) { const dx = b.x - a.x, dy = b.y - a.y; let t = ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy); t = Math.max(0, Math.min(1, t)); return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy)) }
function cross(a, b, c, d) { const o = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0 }
function inside(p, poly) { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const a = poly[i], b = poly[j]; if ((a.y > p.y) !== (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) c = !c } return c }
const key = (u, v) => u < v ? u + '_' + v : v + '_' + u;

function harden(p, level) {
  const nb = p.v.length;
  const baseE = p.e.map(q => q.slice());
  const target = Math.max(baseE.length + 3, Math.round(7 + level * 0.72));
  const wantPts = Math.max(2, Math.min(5, 1 + Math.round(level / 6) + (baseE.length < 8 ? 1 : 0)));
  // 形の内側の判定：絵は最初のぬり多角形、星座・もちっこは点の外周（凸包）
  let poly;
  if (p.shape) poly = p.shape.map(i => ({ x: p.v[i][0], y: p.v[i][1] }));
  else if (p.fill) poly = p.fill[0].slice(0, -1).map(i => ({ x: p.v[i][0], y: p.v[i][1] }));
  else {
    const P = p.v.map(q => ({ x: q[0], y: q[1] })).sort((a, b) => a.x - b.x || a.y - b.y);
    const cr = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
    const lo = [], up = [];
    for (const q of P) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q) }
    for (const q of P.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q) }
    poly = lo.slice(0, -1).concat(up.slice(0, -1));
  }
  // 元の形に交差がある（おうち・星）なら追加線の交差も許す。見つからなければ条件を少しずつゆるめる
  const baseCross = baseE.some((e, i) => baseE.some((f, j) => j > i && !e.some(x => f.includes(x)) && cross(...[e[0], e[1], f[0], f[1]].map(k => ({ x: p.v[k][0], y: p.v[k][1] })))));
  for (let attempt = 0; attempt < 6000; attempt++) {
    const relax = attempt >= 2000 ? (attempt >= 4000 ? 2 : 1) : 0;
    const r = rng(level * 9973 + attempt * 7919 + 17);
    const V = p.v.map(q => ({ x: q[0], y: q[1] }));
    const E = baseE.map(q => q.slice());
    const has = new Set(E.map(q => key(q[0], q[1])));
    // 追加の点
    let guard = 0;
    while (V.length < nb + wantPts && guard++ < 400) {
      const q = { x: .08 + r() * .84, y: .06 + r() * .88 };
      if (!inside(q, poly)) continue;
      if (V.some(w => Math.hypot(w.x - q.x, w.y - q.y) < (relax ? .12 : .13))) continue;
      if (E.some(e => distPS(q, V[e[0]], V[e[1]]) < .08)) continue;
      V.push(q);
    }
    const adj = () => { const A = V.map(() => []); E.forEach(e => { A[e[0]].push(e[1]); A[e[1]].push(e[0]) }); return A };
    const angOk = (u, v) => {
      const A = adj();
      for (const [x, y] of [[u, v], [v, u]]) {
        const a1 = Math.atan2(V[y].y - V[x].y, V[y].x - V[x].x);
        for (const w of A[x]) { let d = Math.abs(a1 - Math.atan2(V[w].y - V[x].y, V[w].x - V[x].x)); if (d > Math.PI) d = 2 * Math.PI - d; if (d < .5) return false }
      }
      return true;
    };
    const ok = (u, v) => {
      if (u === v || has.has(key(u, v))) return false;
      const A = V[u], B = V[v], L = Math.hypot(A.x - B.x, A.y - B.y);
      if (L > (relax ? .65 : .55)) return false; // 長すぎる線は形を崩す
      const mid = { x: (A.x + B.x) / 2, y: (A.y + B.y) / 2 };
      if (!inside(mid, poly) && poly.length > 2) { // 外側を通る線は、両端が外周上で短いときだけ
        if (L > .3) return false;
      }
      for (let k = 0; k < V.length; k++) if (k !== u && k !== v && distPS(V[k], A, B) < .08) return false;
      if (!baseCross && relax < 2) for (const e of E) { if (e[0] === u || e[0] === v || e[1] === u || e[1] === v) continue; if (cross(A, B, V[e[0]], V[e[1]])) return false }
      return angOk(u, v);
    };
    const addE = (u, v) => { E.push([u, v]); has.add(key(u, v)) };
    // 追加の点を2本以上の線でつなぐ
    let bad = false;
    for (let k = nb; k < V.length; k++) {
      const cand = []; for (let u = 0; u < V.length; u++) if (u !== k && ok(k, u)) cand.push(u);
      cand.sort((x, y) => Math.hypot(V[x].x - V[k].x, V[x].y - V[k].y) - Math.hypot(V[y].x - V[k].x, V[y].y - V[k].y));
      const n = Math.min(cand.length, 2 + Math.floor(r() * 2));
      if (n < 2) { bad = true; break }
      for (let i = 0; i < n; i++) if (ok(k, cand[i])) addE(k, cand[i]);
    }
    if (bad) continue;
    // 目標の本数まで線を足す
    let g2 = 0;
    while (E.length < target && g2++ < 300) {
      const u = Math.floor(r() * V.length), v = Math.floor(r() * V.length);
      if (ok(u, v)) addE(u, v);
    }
    // 奇数の点をちょうど2個にする（追加線の追加・削除で調整）
    const deg = () => { const d = V.map(() => 0); E.forEach(e => { d[e[0]]++; d[e[1]]++ }); return d };
    let g3 = 0;
    while (g3++ < 200) {
      const d = deg(), odd = d.map((x, i) => x % 2 ? i : -1).filter(i => i >= 0);
      if (odd.length === 2) break;
      let fixed = false;
      for (let i = 0; i < odd.length && !fixed; i++) for (let j = i + 1; j < odd.length && !fixed; j++) {
        const u = odd[i], v = odd[j];
        if (odd.length > 2 && ok(u, v)) { addE(u, v); fixed = true; break }
        const idx = E.findIndex((e, n) => n >= baseE.length && key(e[0], e[1]) === key(u, v));
        if (odd.length > 2 && idx >= 0 && d[u] > 2 && d[v] > 2) { has.delete(key(u, v)); E.splice(idx, 1); fixed = true }
      }
      if (!fixed && odd.length === 0) {
        // 全部偶数なら、追加の線を1本抜くか足して奇数2個にする
        const idx = E.findIndex((e, n) => n >= baseE.length && deg()[e[0]] > 2 && deg()[e[1]] > 2);
        if (idx >= 0) { const e = E[idx]; has.delete(key(e[0], e[1])); E.splice(idx, 1); fixed = true }
        else for (let u = 0; u < V.length && !fixed; u++) for (let v = u + 1; v < V.length && !fixed; v++) if (ok(u, v)) { addE(u, v); fixed = true }
      }
      if (!fixed) break;
    }
    const d = deg();
    if (d.filter(x => x % 2).length !== 2) continue;
    if (d.some(x => x < 2 && false)) continue;
    // 連結
    const A = adj(), seen = new Set([0]), q = [0]; while (q.length) for (const w of A[q.pop()]) if (!seen.has(w)) { seen.add(w); q.push(w) }
    if (seen.size !== V.length) continue;
    if (E.length < baseE.length + 3 - relax) continue;
    // 3本以上の線が出る点が多いほど迷う
    const branchy = d.filter(x => x >= 3).length;
    if (branchy < Math.min(V.length - 1, 2 + Math.floor(level / 5)) - relax) continue;
    return {
      xv: V.slice(nb).map(q => [+q.x.toFixed(3), +q.y.toFixed(3)]),
      xe: E.slice(baseE.length),
      edges: E.length, verts: V.length, branchy, attempt
    };
  }
  return null;
}
const out = {};
PICS.forEach((p, i) => {
  const h = harden(p, i + 1);
  if (!h) { console.error('FAILED', p.id); process.exitCode = 1; return }
  out[p.id] = { xv: h.xv, xe: h.xe };
  console.error((i + 1) + ' ' + p.id + ' base ' + p.e.length + ' -> ' + h.edges + ' edges, ' + h.verts + ' pts, 分かれ道' + h.branchy + ' (try ' + h.attempt + ')');
});
console.log(JSON.stringify(out));
