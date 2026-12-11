const { chats, PANEL, redis } = require("./_lib");
const D = require("./_device");
const X = require("./_extra");
// Отчёт о посетителях в Telegram: новый посетитель (с устройства, города и источника) и клики «Позвонить» / WhatsApp / чат.
// Telegram: TG_BOT_TOKEN (TG_CHAT_ID необязателен: отчёты уходят тому, кто последним написал боту /start). Панель stats.evakuator04.com: база Upstash Redis (KV_REST_API_URL, KV_REST_API_TOKEN).
// Без этих переменных соответствующая часть молча пропускается.
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|vkshare|headless|lighthouse|pingdom|uptime|python|curl|wget/i;
const hits = new Map();
function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < 600000);
  arr.push(now); hits.set(ip, arr); if (hits.size > 5000) hits.clear();
  return arr.length > 20;
}
const s = (v, n) => String(v == null ? "" : v).replace(/[<>&]/g, "").slice(0, n);
function source(ref, q, own) {
  if (q.gclid || q.gbraid || q.wbraid) return "Google Реклама";
  if (q.utm_source) return "Метка: " + s(q.utm_source, 40) + (q.utm_campaign ? " / " + s(q.utm_campaign, 40) : "");
  if (q.source === "app") return "Приложение на телефоне";
  if (!ref) return "Прямой заход или закладка";
  let h = ""; try { h = new URL(ref).hostname.replace(/^www\./, ""); } catch (e) { return "Неизвестно"; }
  // переход с этого же сайта (вернулся на открытую вкладку, обновил страницу) — считаем прямым заходом
  if (own && h === own) return "Прямой заход или закладка";
  if (/google\./.test(h)) return "Поиск Google"; if (/yandex\./.test(h)) return "Поиск Яндекс"; if (/bing\./.test(h)) return "Поиск Bing";
  if (/chatgpt|openai|perplexity|claude|gemini|copilot/.test(h)) return "ИИ-поиск (" + h + ")";
  if (/2gis/.test(h)) return "2ГИС"; if (/instagram/.test(h)) return "Instagram"; if (/olx/.test(h)) return "OLX";
  if (/wa\.me|whatsapp/.test(h)) return "WhatsApp"; if (/t\.me|telegram/.test(h)) return "Telegram";
  return h;
}
const CITY_RU = { Aktobe: "Актобе", Aqtobe: "Актобе", Kandyagash: "Кандыагаш", Qandyaghash: "Кандыагаш", Khromtau: "Хромтау", Alga: "Алга", Shalkar: "Шалкар", Emba: "Эмба", Temir: "Темир",
  Almaty: "Алматы", Astana: "Астана", Shymkent: "Шымкент", Atyrau: "Атырау", Oral: "Уральск", Uralsk: "Уральск", Kostanay: "Костанай", Aktau: "Актау", Kyzylorda: "Кызылорда", Karaganda: "Караганда", Qaraghandy: "Караганда", Orenburg: "Оренбург" };
const LABEL = { pv: "Новый посетитель", call: "Нажал «Позвонить»", wa: "Нажал WhatsApp", chat: "Открыл чат с менеджером", app: "Установил приложение" };

// примерные координаты города посетителя (от Vercel) — для радара в панели
function geo(req, k) { const v = parseFloat(req.headers["x-vercel-ip-" + k]); return isFinite(v) ? Math.round(v * 100) / 100 : undefined; }

module.exports = async (req, res) => {
  if (require("./_lib").cors(req, res)) return;
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).end(); return; }
  const done = () => res.status(204).end();
  const token = process.env.TG_BOT_TOKEN;
  const KVU = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL, KVT = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
  if (!token && !(KVU && KVT)) return done();
  const ua = String(req.headers["user-agent"] || "");
  if (!ua || BOT.test(ua)) return done();
  const ip = req.headers["x-client-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  if (limited(ip)) return done();
  let b = req.body; if (typeof b === "string") { try { b = JSON.parse(b); } catch (e) { b = {}; } }
  b = b || {};
  const t = LABEL[b.t] ? b.t : "pv";
  const q = typeof b.q === "object" && b.q ? b.q : {};
  // через казахстанский сервер-прокладку город и IP посетителя приходят в X-Geo-City / X-Client-IP
  let city = ""; try { city = decodeURIComponent(req.headers["x-geo-city"] || req.headers["x-vercel-ip-city"] || ""); } catch (e) {}
  city = CITY_RU[city] || city;
  const where = [city, (req.headers["x-geo-city"] !== undefined ? req.headers["x-geo-country"] : req.headers["x-vercel-ip-country"]) || ""].filter(Boolean).join(", ");
  let OWN = ""; try { OWN = new URL(req.headers.origin || "").hostname.replace(/^www\./, ""); } catch (e) {}
  const kind = /iPad|Tablet/.test(ua) || (/Android/.test(ua) && !/Mobile/.test(ua)) ? "Планшет" : /Mobi|iPhone|Android/.test(ua) ? "Телефон" : "Компьютер";
  const mdl = D.model(ua, b);
  const time = new Date().toLocaleString("ru-RU", { timeZone: "Asia/Aqtobe", hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit" });
  // переходы с рекламы: IP для блокировки в Google Ads и счётчик переходов с одного IP за день
  const srcName = source(b.r, q, OWN), isAd = srcName === "Google Реклама";
  const aip = s(String(req.headers["x-forwarded-for"] || req.headers["x-real-ip"] || "").split(",")[0].trim(), 45);
  let adN = 0, banned = false;
  if (aip && KVU && KVT) {
    const day0 = new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Almaty" });
    const rr = await redis(isAd ? [["SISMEMBER", "ban", aip], ["INCR", "adip:" + day0 + ":" + aip], ["EXPIRE", "adip:" + day0 + ":" + aip, 172800]] : [["SISMEMBER", "ban", aip]]);
    if (rr) { banned = +rr[0] === 1; adN = isAd ? +rr[1] || 0 : 0; }
  }
  const lines = [
    `<b>${LABEL[t]}</b> — ${s(process.env.SITE_NAME || "evakuator04.com", 40)}`,
    `Устройство: ${kind}`,
    `Модель: ${s(mdl, 80)}`,
    `Система: ${s([D.osVer(ua, b.ov), D.browser(ua)].filter(Boolean).join(", "), 60)}`,
    where ? `Откуда: ${s(where, 60)}` : "",
    `Источник: ${s(source(b.r, q, OWN), 90)}`,
    `Страница: ${s(b.p || "/", 120)}`,
    b.n > 1 ? `Заходит уже ${Math.min(+b.n || 0, 999)}-й раз` : (t === "pv" ? "Первый визит" : ""),
    b.d ? `На сайте: ${Math.round(Math.min(+b.d || 0, 7200) / 6) / 10} мин` : "",
    `Время: ${time}`,
    aip ? `IP: <code>${aip}</code>` + (adN > 1 ? `, переходов с рекламы сегодня: ${adN}` : "") : "",
    isAd && adN >= 3 && t === "pv" ? "<b>Похоже на скликивание</b>: много переходов с рекламы с одного IP" : "",
    banned ? "Этот IP уже в списке блокировки" : "",
  ].filter(Boolean);
  const jobs = [];
  if (KVU && KVT) {
    const day = new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Aqtobe" });
    const src = source(b.r, q, OWN).replace(/^Метка: .*/, "Рекламная метка");
    const ttl = 60 * 60 * 24 * 400, cmds = [["HINCRBY", "d:" + day, t, 1], ["EXPIRE", "d:" + day, ttl]];
    if (t === "pv") {
      for (const [k, v] of [["dev", kind], ["os", s(mdl, 60)], ["src", s(src, 60)], ["city", s(city || "Неизвестно", 40)], ["page", s(b.p || "/", 100)]])
        cmds.push(["HINCRBY", k + ":" + day, v, 1], ["EXPIRE", k + ":" + day, ttl]);
      if (+b.n > 1) cmds.push(["HINCRBY", "d:" + day, "ret", 1]);
    }
    cmds.push(["LPUSH", "ev", JSON.stringify({ t, ts: Date.now(), dev: s(mdl + ", " + D.browser(ua), 90), city: s(where, 50), src: s(source(b.r, q, OWN), 80), p: s(b.p || "/", 100), n: Math.min(+b.n || 1, 999), la: geo(req, "latitude"), lo: geo(req, "longitude") })], ["LTRIM", "ev", 0, 299]);
    jobs.push(redis(cmds));
  }
  const list = token ? await chats() : [];
  for (const chat of list) jobs.push(fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ chat_id: chat, text: lines.join("\n"), parse_mode: "HTML", disable_web_page_preview: true, disable_notification: t === "pv",
        reply_markup: { inline_keyboard: [...(aip && !banned ? [[{ text: "Заблокировать IP в рекламе", callback_data: "ban:" + aip }]] : []), [+chat > 0 ? { text: "Панель статистики", web_app: { url: PANEL } } : { text: "Панель статистики", url: PANEL }]] } }),
    }).catch(() => {}));
  await Promise.all(jobs);
  if (KVU && KVT && (t === "call" || t === "wa")) { try { await X.achieve(require("./_lib"), s(process.env.SITE_NAME || "evakuator04.com", 40), PANEL); } catch (e) {} }
  done();
};
