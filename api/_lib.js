// Общие функции для отчётов: база Upstash Redis и список чатов Telegram, куда идут отчёты.
const KVU = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const KVT = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
const hasDB = () => Boolean(KVU && KVT);
// Своя приставка ключей: базу можно делить с другими сайтами (например, с x.anuken.kz), данные не смешиваются.
const P = process.env.STATS_PREFIX || "e04:";

async function redis(cmds) {
  if (!hasDB()) return null;
  try {
    const r = await fetch(KVU.replace(/\/$/, "") + "/pipeline", {
      method: "POST", headers: { Authorization: "Bearer " + KVT, "content-type": "application/json" }, body: JSON.stringify(cmds.map((c) => [c[0], P + c[1], ...c.slice(2)])),
    });
    if (!r.ok) return null;
    return (await r.json()).map((x) => x.result);
  } catch (e) { return null; }
}

// Чаты-получатели: TG_CHAT_ID (через запятую) + чаты, подтвердившие пароль в боте + старый одиночный чат.
const mem = new Set();
async function chats() {
  const out = new Set(mem);
  String(process.env.TG_CHAT_ID || "").split(",").map((x) => x.trim()).filter(Boolean).forEach((x) => out.add(x));
  const r = await redis([["SMEMBERS", "tgchats"], ["GET", "tgchat"]]);
  if (r) { (r[0] || []).forEach((x) => out.add(String(x))); if (r[1]) out.add(String(r[1])); }
  return [...out];
}
async function addChat(id) { mem.add(String(id)); await redis([["SADD", "tgchats", String(id)]]); }
async function delChat(id) { mem.delete(String(id)); await redis([["SREM", "tgchats", String(id)], ["DEL", "tgchat"]]); }

function tg(method, body) {
  return fetch(`https://api.telegram.org/bot${process.env.TG_BOT_TOKEN}/${method}`, {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body),
  }).then((r) => r.json()).catch(() => ({ ok: false }));
}

const day = (offset = 0) => new Date(Date.now() - offset * 864e5).toLocaleDateString("sv-SE", { timeZone: "Asia/Aqtobe" });
const PANEL = "https://stats.evakuator04.kz/";

module.exports = { hasDB, redis, chats, addChat, delChat, tg, day, PANEL };
