// ひまつぶしゲーム広場 アクセス解析 Worker
// - POST /api/e      : 計測イベントを受け取って D1 に保存（匿名・Cookieなし）
// - GET  /api/stats  : 集計結果（ADMIN_KEY が必要）
// - それ以外は静的ファイル(ASSETS)にそのまま渡す

const GAME_RE = /^[a-z0-9-]{1,32}$/;
const TYPES = new Set(['view', 'play', 'score', 'share']);
const BOT_RE = /bot|crawl|spider|slurp|facebookexternalhit|headless|preview|monitor/i;
let ready = false;

// 連鎖花火のクリスマス版：この日（日本時間）まで /hanabi/ の中身を /hanabi/xmas/ に差し替え、翌日0時から自動で通常版に戻る
const XMAS_LAST_DAY = '2026-12-25';

const json = (o, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const jstDay = (ms) => new Date(ms + 9 * 3600e3).toISOString().slice(0, 10);

async function sha(str) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function init(db) {
  if (ready) return;
  await db.batch([
    db.prepare(`CREATE TABLE IF NOT EXISTS events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      ts INTEGER NOT NULL, day TEXT NOT NULL, type TEXT NOT NULL, game TEXT NOT NULL,
      score INTEGER, ref TEXT, country TEXT, dev TEXT, vid TEXT)`),
    db.prepare('CREATE INDEX IF NOT EXISTS idx_events_day ON events(day, type, game)'),
  ]);
  // 再訪フラグの列（後から追加）。既にある場合はエラーになるので無視する
  for (const col of ['rv', 'rg']) {
    try { await db.prepare(`ALTER TABLE events ADD COLUMN ${col} INTEGER`).run(); } catch {}
  }
  ready = true;
}

async function collect(req, env, ctx, url) {
  const ok = new Response(null, { status: 204 });
  if (!env.DB) return ok;
  const ua = req.headers.get('user-agent') || '';
  if (!ua || BOT_RE.test(ua)) return ok;
  const origin = req.headers.get('origin');
  if (origin) { try { if (new URL(origin).host !== url.host) return ok; } catch { return ok; } }
  let b;
  try { b = JSON.parse((await req.text()).slice(0, 600)); } catch { return ok; }
  const t = String(b.t || ''), g = String(b.g || '');
  if (!TYPES.has(t) || !GAME_RE.test(g)) return ok;
  const s = Number.isFinite(+b.s) && b.s != null ? Math.max(0, Math.min(1e7, Math.round(+b.s))) : null;
  const flag = (v) => (t === 'view' && (v === 0 || v === 1) ? v : null); // 再訪フラグ（閲覧イベントのみ）
  const rv = flag(b.rv), rg = flag(b.rg);
  let ref = '';
  try { const h = new URL(String(b.r || '')).hostname; if (h && h !== url.hostname) ref = h.slice(0, 60); } catch {}
  const now = Date.now(), day = jstDay(now);
  const country = (req.cf && req.cf.country) || req.headers.get('cf-ipcountry') || '??';
  const dev = /Mobi|Android|iPhone|iPad/i.test(ua) ? 'mobile' : 'desktop';
  const ip = req.headers.get('cf-connecting-ip') || '';
  const vid = (await sha(ip + '|' + ua + '|' + day + '|' + (env.ADMIN_KEY || ''))).slice(0, 16);
  const job = (async () => {
    await init(env.DB);
    await env.DB.prepare('INSERT INTO events (ts,day,type,game,score,ref,country,dev,vid,rv,rg) VALUES (?,?,?,?,?,?,?,?,?,?,?)')
      .bind(now, day, t, g, s, ref, country, dev, vid, rv, rg).run();
    if (Math.random() < 0.01) await env.DB.prepare('DELETE FROM events WHERE ts < ?').bind(now - 400 * 86400e3).run();
  })().catch(() => {});
  ctx.waitUntil(job);
  return ok;
}

async function authed(req, env) {
  const h = req.headers.get('authorization') || '';
  const k = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!env.ADMIN_KEY || !k) return false;
  const [a, b] = await Promise.all([sha(k), sha(env.ADMIN_KEY)]);
  return a === b;
}

async function stats(req, env, url) {
  if (!env.ADMIN_KEY) return json({ error: 'ADMIN_KEY が未設定です' }, 503);
  if (!(await authed(req, env))) return json({ error: 'unauthorized' }, 401);
  if (!env.DB) return json({ error: 'D1 (DB) が未接続です' }, 503);
  await init(env.DB);
  const days = Math.max(1, Math.min(365, parseInt(url.searchParams.get('days') || '30', 10) || 30));
  const from = jstDay(Date.now() - (days - 1) * 86400e3);
  const from7 = jstDay(Date.now() - 6 * 86400e3);
  const q = (sql, f = from) => env.DB.prepare(sql).bind(f).all().then((r) => r.results || []);
  // 再訪：mv=再訪フラグ付きで計測できた訪問者、rvis=そのうち前日以前にも来ていた訪問者（いずれも日ごとの匿名ユニーク）
  const today = jstDay(Date.now());
  const [daily, games, refs, countries, devices, recent, first, todayGames] = await Promise.all([
    q(`SELECT day, SUM(type='view') views, COUNT(DISTINCT CASE WHEN type='view' THEN vid END) visitors, SUM(type='play') plays, COUNT(DISTINCT CASE WHEN type='play' THEN vid END) players, SUM(type='share') shares,
       COUNT(DISTINCT CASE WHEN type='view' AND rv IS NOT NULL THEN vid END) mv, COUNT(DISTINCT CASE WHEN type='view' AND rv=1 THEN vid END) rvis
       FROM events WHERE day>=? GROUP BY day ORDER BY day`),
    q(`SELECT game, SUM(type='view') views, COUNT(DISTINCT CASE WHEN type='view' THEN vid END) visitors, SUM(type='play') plays, COUNT(DISTINCT CASE WHEN type='play' THEN vid END) players, SUM(type='share') shares,
       SUM(type='score') rounds, AVG(CASE WHEN type='score' THEN score END) avg_score, MAX(CASE WHEN type='score' THEN score END) max_score,
       COUNT(DISTINCT CASE WHEN type='view' AND rg IS NOT NULL THEN day||vid END) mv, COUNT(DISTINCT CASE WHEN type='view' AND rg=1 THEN day||vid END) rvis
       FROM events WHERE day>=? GROUP BY game ORDER BY views DESC`),
    q(`SELECT COALESCE(NULLIF(ref,''),'(直接・不明)') name, COUNT(*) n FROM events WHERE type='view' AND day>=? GROUP BY name ORDER BY n DESC LIMIT 10`),
    q(`SELECT country name, COUNT(*) n FROM events WHERE type='view' AND day>=? GROUP BY country ORDER BY n DESC LIMIT 10`),
    q(`SELECT dev name, COUNT(*) n FROM events WHERE type='view' AND day>=? GROUP BY dev ORDER BY n DESC`),
    // 改良候補の判定用：直近7日の数字（表示期間の切替に関係なく固定）
    q(`SELECT game, SUM(type='view') views, COUNT(DISTINCT CASE WHEN type='view' THEN vid END) visitors, SUM(type='play') plays, COUNT(DISTINCT CASE WHEN type='play' THEN vid END) players FROM events WHERE day>=? GROUP BY game`, from7),
    // 各ページの最初の記録日（公開日の目安）
    env.DB.prepare('SELECT game, MIN(day) first_day FROM events GROUP BY game').all().then((r) => r.results || []),
    // 今日（日本時間）のゲーム別：来た人・遊んだ人
    q(`SELECT game, SUM(type='view') views, COUNT(DISTINCT CASE WHEN type='view' THEN vid END) visitors, SUM(type='play') plays, COUNT(DISTINCT CASE WHEN type='play' THEN vid END) players FROM events WHERE day=? GROUP BY game ORDER BY visitors DESC`, today),
  ]);
  return json({ days, from, today, daily, games, refs, countries, devices, recent, first, todayGames });
}

async function hanabi(req, env, url) {
  if (url.pathname === '/hanabi/xmas/') return Response.redirect(url.origin + '/hanabi/' + url.search, 302);
  if (jstDay(Date.now()) <= XMAS_LAST_DAY) {
    const u = new URL(url);
    u.pathname = url.pathname === '/hanabi/thumb.jpg' ? '/hanabi/xmas/thumb.jpg' : '/hanabi/xmas/';
    const r = await env.ASSETS.fetch(new Request(u, req));
    if (r.ok || r.status === 304) return r; // うまく取れないときは通常版を出す
  }
  return env.ASSETS.fetch(req);
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname === '/api/e' && req.method === 'POST') return collect(req, env, ctx, url);
    if (url.pathname === '/api/stats' && req.method === 'GET') return stats(req, env, url);
    if (url.pathname === '/api/ping') return json({ ok: true, db: !!env.DB, key: !!env.ADMIN_KEY });
    if (env.ASSETS && /^\/hanabi\/(index\.html|thumb\.jpg|xmas\/)?$/.test(url.pathname)) return hanabi(req, env, url);
    return env.ASSETS ? env.ASSETS.fetch(req) : new Response('Not found', { status: 404 });
  },
};
