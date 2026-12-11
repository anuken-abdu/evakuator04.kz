// Данные для панели stats.evakuator04.com. Пароль — переменная STATS_PASSWORD, база — Upstash Redis (KV_REST_API_URL, KV_REST_API_TOKEN).
const crypto = require("crypto");
const { redis, chats } = require("./_lib");
const { tgUser } = require("./_extra");
const tries = new Map();
function eq(a, b) { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); }
function days(n) {
  const out = [], now = Date.now();
  for (let i = n - 1; i >= 0; i--) out.push(new Date(now - i * 864e5).toLocaleDateString("sv-SE", { timeZone: "Asia/Aqtobe" }));
  return out;
}
module.exports = async (req, res) => {
  if (require("./_lib").cors(req, res)) return;
  res.setHeader("Cache-Control", "no-store"); res.setHeader("X-Robots-Tag", "noindex");
  const PASS = process.env.STATS_PASSWORD;
  const KVU = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL, KVT = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  if (!PASS) { res.status(503).json({ error: "no_password" }); return; }
  const ip = req.headers["x-client-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  const tr = (tries.get(ip) || []).filter((t) => Date.now() - t < 900000);
  if (tr.length >= 10) { res.status(429).json({ error: "rate" }); return; }
  const given = req.headers["x-stats-key"] || "";
  const tgu = req.headers["x-tg-init"] ? tgUser(req.headers["x-tg-init"]) : null;
  const viaTg = tgu && (await chats()).includes(tgu);
  if (!viaTg && !eq(given, PASS)) { tr.push(Date.now()); tries.set(ip, tr); res.status(401).json({ error: "auth" }); return; }
  if (!KVU || !KVT) { res.status(503).json({ error: "no_db" }); return; }
  if (req.query && req.query.live) {
    const r = await redis([["LRANGE", "ev", 0, 199]]);
    if (!r) { res.status(502).json({ error: "db" }); return; }
    const ev = (r[0] || []).map((x) => { try { return JSON.parse(x); } catch (e) { return null; } }).filter((e) => e && Date.now() - e.ts < 864e5);
    const online = ev.filter((e) => Date.now() - e.ts < 5 * 60000).length;
    res.status(200).json({ ev, online, now: Date.now() }); return;
  }
  const n = Math.max(1, Math.min(90, parseInt((req.query && req.query.days) || "7", 10) || 7));
  const ds = days(n), cmds = [];
  for (const d of ds) cmds.push(["HGETALL", "d:" + d]);
  for (const k of ["dev", "os", "src", "city", "page"]) for (const d of ds) cmds.push(["HGETALL", k + ":" + d]);
  cmds.push(["LRANGE", "ev", 0, 59]);
  try {
    const raw = await redis(cmds);
    if (!raw) throw new Error("db");
    const out = raw.map((result) => ({ result }));
    const obj = (x) => { const a = (x && x.result) || [], o = {}; if (Array.isArray(a)) for (let i = 0; i < a.length; i += 2) o[a[i]] = +a[i + 1] || 0; else Object.assign(o, a); return o; };
    let i = 0;
    const daily = ds.map((d) => ({ d, ...obj(out[i++]) }));
    const top = {};
    for (const k of ["dev", "os", "src", "city", "page"]) {
      const sum = {};
      for (let j = 0; j < ds.length; j++) { const o = obj(out[i++]); for (const key in o) sum[key] = (sum[key] || 0) + o[key]; }
      top[k] = Object.entries(sum).sort((a, b) => b[1] - a[1]).slice(0, 12);
    }
    const ev = ((out[i] && out[i].result) || []).map((x) => { try { return JSON.parse(x); } catch (e) { return null; } }).filter(Boolean);
    const tot = {}; for (const r2 of daily) for (const k of ["pv", "call", "wa", "chat", "app", "ret"]) tot[k] = (tot[k] || 0) + (r2[k] || 0);
    res.status(200).json({ days: n, daily, top, tot, ev });
  } catch (e) { res.status(502).json({ error: "db" }); }
};
