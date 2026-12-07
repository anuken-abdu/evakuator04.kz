// Отчёт о посетителях в Telegram: новый посетитель (с устройства, города и источника) и клики «Позвонить» / WhatsApp / чат.
// Переменные окружения в Vercel: TG_BOT_TOKEN (токен бота) и TG_CHAT_ID (куда присылать). Без них функция молча ничего не делает.
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|vkshare|headless|lighthouse|pingdom|uptime|python|curl|wget/i;
const hits = new Map();
function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < 600000);
  arr.push(now); hits.set(ip, arr); if (hits.size > 5000) hits.clear();
  return arr.length > 20;
}
const s = (v, n) => String(v == null ? "" : v).replace(/[<>&]/g, "").slice(0, n);
function device(ua) {
  let os = "Компьютер";
  if (/iPhone/.test(ua)) os = "iPhone"; else if (/iPad/.test(ua)) os = "iPad";
  else if (/Android/.test(ua)) { const m = ua.match(/Android [^;]*;\s*([^;)]+?)(?:\s+Build|\))/); os = "Android" + (m && m[1] && !/wv|K$/.test(m[1]) ? ", " + m[1].trim() : ""); }
  else if (/Windows/.test(ua)) os = "Windows"; else if (/Mac OS X/.test(ua)) os = "Mac";
  let br = "браузер";
  if (/YaBrowser/.test(ua)) br = "Яндекс Браузер"; else if (/Edg\//.test(ua)) br = "Edge"; else if (/OPR\//.test(ua)) br = "Opera";
  else if (/Instagram/.test(ua)) br = "Instagram"; else if (/FBAN|FBAV/.test(ua)) br = "Facebook";
  else if (/CriOS|Chrome\//.test(ua)) br = "Chrome"; else if (/Safari\//.test(ua)) br = "Safari"; else if (/Firefox\//.test(ua)) br = "Firefox";
  return os + ", " + br;
}
function source(ref, q) {
  if (q.gclid || q.gbraid || q.wbraid) return "Google Реклама";
  if (q.utm_source) return "Метка: " + s(q.utm_source, 40) + (q.utm_campaign ? " / " + s(q.utm_campaign, 40) : "");
  if (q.source === "app") return "Приложение на телефоне";
  if (!ref) return "Прямой заход или закладка";
  let h = ""; try { h = new URL(ref).hostname.replace(/^www\./, ""); } catch (e) { return "Неизвестно"; }
  if (/google\./.test(h)) return "Поиск Google"; if (/yandex\./.test(h)) return "Поиск Яндекс"; if (/bing\./.test(h)) return "Поиск Bing";
  if (/chatgpt|openai|perplexity|claude|gemini|copilot/.test(h)) return "ИИ-поиск (" + h + ")";
  if (/2gis/.test(h)) return "2ГИС"; if (/instagram/.test(h)) return "Instagram"; if (/olx/.test(h)) return "OLX";
  if (/wa\.me|whatsapp/.test(h)) return "WhatsApp"; if (/t\.me|telegram/.test(h)) return "Telegram";
  return h;
}
const LABEL = { pv: "Новый посетитель", call: "Нажал «Позвонить»", wa: "Нажал WhatsApp", chat: "Открыл чат с менеджером", app: "Установил приложение" };

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).end(); return; }
  const done = () => res.status(204).end();
  const token = process.env.TG_BOT_TOKEN, chat = process.env.TG_CHAT_ID;
  if (!token || !chat) return done();
  const ua = String(req.headers["user-agent"] || "");
  if (!ua || BOT.test(ua)) return done();
  const ip = (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  if (limited(ip)) return done();
  let b = req.body; if (typeof b === "string") { try { b = JSON.parse(b); } catch (e) { b = {}; } }
  b = b || {};
  const t = LABEL[b.t] ? b.t : "pv";
  const q = typeof b.q === "object" && b.q ? b.q : {};
  let city = ""; try { city = decodeURIComponent(req.headers["x-vercel-ip-city"] || ""); } catch (e) {}
  const where = [city, req.headers["x-vercel-ip-country"] || ""].filter(Boolean).join(", ");
  const time = new Date().toLocaleString("ru-RU", { timeZone: "Asia/Aqtobe", hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit" });
  const lines = [
    `<b>${LABEL[t]}</b> — ${s(process.env.SITE_NAME || "evakuator04.kz", 40)}`,
    `Устройство: ${s(device(ua), 80)}`,
    where ? `Откуда: ${s(where, 60)}` : "",
    `Источник: ${s(source(b.r, q), 90)}`,
    `Страница: ${s(b.p || "/", 120)}`,
    b.n > 1 ? `Заходит уже ${Math.min(+b.n || 0, 999)}-й раз` : (t === "pv" ? "Первый визит" : ""),
    b.d ? `На сайте: ${Math.round(Math.min(+b.d || 0, 7200) / 6) / 10} мин` : "",
    `Время: ${time}`,
  ].filter(Boolean);
  try {
    await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ chat_id: chat, text: lines.join("\n"), parse_mode: "HTML", disable_web_page_preview: true, disable_notification: t === "pv" }),
    });
  } catch (e) {}
  done();
};
