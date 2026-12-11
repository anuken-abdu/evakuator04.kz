// Дополнения к отчётам: достижения сайта, вход в панель из Telegram без пароля.
const crypto = require("crypto");

// ---------- достижения: круглые числа обращений и рекорд дня ----------
const MILESTONES = [1, 10, 25, 50, 100, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 5000, 7500, 10000];
const obj = (a) => { const o = {}; if (Array.isArray(a)) for (let i = 0; i < a.length; i += 2) o[a[i]] = a[i + 1]; else if (a) Object.assign(o, a); return o; };
const leads = (x) => (Array.isArray(x) ? (+x[0] || 0) + (+x[1] || 0) : 0);

// вызывается после звонка или WhatsApp; L — функции из _lib (redis, day, chats, tg)
async function achieve(L, site, panel) {
  const today = L.day(0);
  const r = await L.redis([["EXISTS", "tot:lead"], ["HMGET", "d:" + today, "call", "wa"], ["HGETALL", "best"]]);
  if (!r) return;
  let total, best = obj(r[2]);
  if (!+r[0]) {
    // первый запуск: считаем все обращения за прошлые дни, чтобы счёт был честным
    const ds = []; for (let i = 0; i < 400; i++) ds.push(L.day(i));
    const h = await L.redis(ds.map((d) => ["HMGET", "d:" + d, "call", "wa"]));
    if (!h) return;
    total = 0; let bv = 0, bd = "";
    h.forEach((x, i) => { const n = leads(x); total += n; if (i > 0 && n > bv) { bv = n; bd = ds[i]; } });
    best = { v: bv, d: bd };
    await L.redis([["SET", "tot:lead", total], ["HSET", "best", "v", bv, "d", bd]]);
  } else {
    const t = await L.redis([["INCR", "tot:lead"]]);
    total = t ? +t[0] : 0;
  }
  const now = leads(r[1]), msgs = [];
  if (MILESTONES.includes(total)) {
    msgs.push(total === 1
      ? `<b>Достижение: первое обращение с сайта!</b>\n\nКто-то нажал «Позвонить» или WhatsApp на ${site}. Дальше будет больше.`
      : `<b>Достижение: ${total}-е обращение с сайта!</b>\n\nСайт ${site} принёс уже ${total} звонков и сообщений в WhatsApp.`);
  }
  if (now > (+best.v || 0)) {
    if (best.d !== today && (+best.v || 0) >= 3) msgs.push(`<b>Рекорд дня!</b>\n\nСегодня уже ${now} обращений с сайта ${site}. Прошлый рекорд был ${best.v}.`);
    await L.redis([["HSET", "best", "v", now, "d", today]]);
  }
  if (!msgs.length) return;
  const list = await L.chats();
  await Promise.all(list.flatMap((c) => msgs.map((text) => L.tg("sendMessage", {
    chat_id: c, text, parse_mode: "HTML", disable_web_page_preview: true,
    reply_markup: { inline_keyboard: [[+c > 0 ? { text: "Панель статистики", web_app: { url: panel } } : { text: "Панель статистики", url: panel }]] },
  }))));
}

// ---------- вход в панель из Telegram: проверка подписи initData ----------
function tgUser(initData) {
  const token = process.env.TG_BOT_TOKEN;
  if (!token || !initData) return null;
  try {
    const p = new URLSearchParams(String(initData));
    const hash = p.get("hash"); if (!hash) return null;
    p.delete("hash");
    const check = [...p.entries()].sort((a, b) => a[0].localeCompare(b[0])).map(([k, v]) => k + "=" + v).join("\n");
    const secret = crypto.createHmac("sha256", "WebAppData").update(token).digest();
    const sign = crypto.createHmac("sha256", secret).update(check).digest("hex");
    if (sign.length !== hash.length || !crypto.timingSafeEqual(Buffer.from(sign), Buffer.from(hash))) return null;
    if (Date.now() / 1000 - (+p.get("auth_date") || 0) > 86400 * 7) return null;
    const u = JSON.parse(p.get("user") || "{}");
    return u && u.id ? String(u.id) : null;
  } catch (e) { return null; }
}

module.exports = { achieve, tgUser };
