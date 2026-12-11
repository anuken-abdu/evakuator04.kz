// Telegram-бот отчётов evakuator04.com: кнопки со статистикой сайта.
// POST — обновления от Telegram (вебхук с секретом). GET ?setup=1&key=ПАРОЛЬ_ПАНЕЛИ — настройка бота: вебхук, кнопки, команды, описание, аватар.
const crypto = require("crypto");
const { hasDB, redis, chats, addChat, delChat, tg, day, PANEL } = require("./_lib");

const SITE = "https://www.evakuator04.com";
const secret = () => crypto.createHash("sha256").update(String(process.env.TG_BOT_TOKEN) + "ev04-hook").digest("hex").slice(0, 48);
const eq = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); };

const B = { today: "Сегодня", yest: "Вчера", week: "Неделя", month: "Месяц", last: "Последние визиты", src: "Откуда приходят", panel: "Панель статистики", ban: "Блокировка" };
const KEYBOARD = {
  keyboard: [
    [{ text: B.today }, { text: B.yest }, { text: B.week }],
    [{ text: B.month }, { text: B.last }],
    [{ text: B.src }, { text: B.ban }, { text: B.panel }],
  ],
  resize_keyboard: true, is_persistent: true, input_field_placeholder: "Выберите отчёт",
};
const PANEL_BTN = { inline_keyboard: [[{ text: "Открыть панель статистики", url: PANEL }], [{ text: "Открыть сайт", url: SITE + "/" }]] };
// в личном чате панель открывается прямо в Telegram, без пароля
const PANEL_WEB = { inline_keyboard: [[{ text: "Открыть панель статистики", web_app: { url: PANEL } }], [{ text: "Открыть сайт", url: SITE + "/" }]] };
const COMMANDS = [
  { command: "today", description: "Сегодня" }, { command: "yesterday", description: "Вчера" },
  { command: "week", description: "Последние 7 дней" }, { command: "month", description: "Последние 30 дней" },
  { command: "last", description: "Последние визиты" }, { command: "sources", description: "Откуда приходят клиенты" },
  { command: "panel", description: "Панель статистики" }, { command: "ban", description: "IP для блокировки в рекламе" }, { command: "stop", description: "Отключить отчёты в этом чате" },
];
const ACT = { "/today": "today", "/yesterday": "yest", "/week": "week", "/month": "month", "/last": "last", "/sources": "src", "/panel": "panel", "/ban": "ban" };
for (const k in B) ACT[B[k].toLowerCase()] = k;

const MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"];
const ruDate = (k) => { const [, m, d] = k.split("-"); return `${+d} ${MONTHS[+m - 1]}`; };
const esc = (v) => String(v == null ? "" : v).replace(/[<>&]/g, "");
const obj = (a) => { const o = {}; if (Array.isArray(a)) for (let i = 0; i < a.length; i += 2) o[a[i]] = +a[i + 1] || 0; else if (a) Object.assign(o, a); return o; };
const top = (o, n) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, n);
const NO_DB = "Статистика появится после подключения базы. Отчёты о новых посетителях и кликах приходят и без неё.";

async function period(from, n, title) {
  const ds = []; for (let i = from + n - 1; i >= from; i--) ds.push(day(i));
  const cmds = [];
  for (const d of ds) cmds.push(["HGETALL", "d:" + d]);
  for (const k of ["src", "city", "dev", "os"]) for (const d of ds) cmds.push(["HGETALL", k + ":" + d]);
  const r = await redis(cmds);
  if (!r) return NO_DB;
  let i = 0; const t = {};
  for (const _ of ds) { const o = obj(r[i++]); for (const k in o) t[k] = (t[k] || 0) + o[k]; }
  const sums = {};
  for (const k of ["src", "city", "dev", "os"]) { sums[k] = {}; for (const _ of ds) { const o = obj(r[i++]); for (const x in o) sums[k][x] = (sums[k][x] || 0) + o[x]; } }
  const head = n === 1 ? `<b>${title}, ${ruDate(ds[0])}</b>` : `<b>${title}</b>  ${ruDate(ds[0])} — ${ruDate(ds[ds.length - 1])}`;
  const line = (lab, v) => `${lab}: <b>${v || 0}</b>`;
  const out = [head, "",
    line("Посетители", t.pv) + (t.ret ? `, из них вернулись ${t.ret}` : ""),
    line("Нажали «Позвонить»", t.call), line("Нажали WhatsApp", t.wa), line("Открыли чат", t.chat), line("Установили приложение", t.app)];
  const list = (lab, o) => { const tp = top(o, 4); if (tp.length) out.push("", `<b>${lab}</b>`, ...tp.map(([k, v]) => `${esc(k)}: ${v}`)); };
  list("Откуда", sums.src); list("Города", sums.city); list("Устройства", sums.dev); list("Модели", sums.os);
  return out.join("\n");
}

async function sources() {
  const ds = []; for (let i = 29; i >= 0; i--) ds.push(day(i));
  const r = await redis(ds.map((d) => ["HGETALL", "src:" + d]));
  if (!r) return NO_DB;
  const s = {}; for (const x of r) { const o = obj(x); for (const k in o) s[k] = (s[k] || 0) + o[k]; }
  const tp = top(s, 12);
  if (!tp.length) return "За последние 30 дней посетителей ещё не было.";
  const all = tp.reduce((a, [, v]) => a + v, 0);
  return ["<b>Откуда приходят посетители</b>  за 30 дней", "", ...tp.map(([k, v]) => `${esc(k)}: <b>${v}</b> (${Math.round((v / all) * 100)}%)`)].join("\n");
}

const LABEL = { pv: "Зашёл на сайт", call: "Нажал «Позвонить»", wa: "Нажал WhatsApp", chat: "Открыл чат", app: "Установил приложение" };
async function last() {
  const r = await redis([["LRANGE", "ev", 0, 11]]);
  if (!r) return NO_DB;
  const ev = (r[0] || []).map((x) => { try { return JSON.parse(x); } catch (e) { return null; } }).filter(Boolean);
  if (!ev.length) return "Визитов пока не было.";
  const tm = (ts) => new Date(ts).toLocaleString("ru-RU", { timeZone: "Asia/Aqtobe", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  return ["<b>Последние визиты</b>", ""].concat(ev.map((e) =>
    `<b>${tm(e.ts)}</b>  ${LABEL[e.t] || e.t}\n${esc([e.dev, e.city].filter(Boolean).join(", "))}\n${esc(e.src)}, страница ${esc(e.p)}${e.n > 1 ? `, ${e.n}-й визит` : ""}`
  ).join("\n\n")).join("\n");
}

async function reply(chat, text, markup) {
  return tg("sendMessage", { chat_id: chat, text, parse_mode: "HTML", disable_web_page_preview: true, reply_markup: markup || KEYBOARD });
}

const IPRE = /^(\d{1,3}\.){3}\d{1,3}$|^[0-9a-f:]{3,45}$/i;
async function banList() {
  const r = await redis([["SMEMBERS", "ban"]]);
  const ips = ((r && r[0]) || []).sort();
  if (!ips.length) return "<b>Список блокировки пуст</b>\n\nПод отчётом о переходе с рекламы есть кнопка «Заблокировать IP в рекламе». Заблокированные IP появятся здесь.";
  return [`<b>IP для блокировки в рекламе: ${ips.length}</b>`, "", "<code>" + ips.join("\n") + "</code>", "",
    "Как добавить: Google Реклама → кампания → Настройки → Другие настройки → Исключение IP-адресов → вставьте список целиком → Сохранить. Лимит Google: 500 адресов на кампанию.",
    "", "Важно: у мобильного интернета один IP бывает у многих людей сразу. Блокируйте только явных накрутчиков, иначе реклама перестанет показываться и обычным клиентам.",
    "", "Убрать адрес из списка: /unban и адрес, например <code>/unban " + ips[0] + "</code>"].join("\n");
}
async function onCallback(cq) {
  const chat = String((cq.message && cq.message.chat && cq.message.chat.id) || "");
  const answer = (text) => tg("answerCallbackQuery", { callback_query_id: cq.id, text, show_alert: false });
  if (!chat || !(await chats()).includes(chat)) return answer("Нет доступа");
  const [cmd, ip] = String(cq.data || "").split(/:(.+)/);
  if (cmd !== "ban" || !IPRE.test(ip || "")) return answer("Неизвестная команда");
  await redis([["SADD", "ban", ip]]);
  const kb = ((cq.message.reply_markup || {}).inline_keyboard || []).filter((row) => !row.some((b) => b.callback_data));
  kb.unshift([{ text: "IP в списке блокировки, нажмите «Блокировка»", callback_data: "noop:1" }]);
  await tg("editMessageReplyMarkup", { chat_id: chat, message_id: cq.message.message_id, reply_markup: { inline_keyboard: kb } });
  return answer("IP " + ip + " добавлен в список блокировки");
}

async function onUpdate(u) {
  if (u.callback_query) { if (/^noop:/.test(u.callback_query.data || "")) return tg("answerCallbackQuery", { callback_query_id: u.callback_query.id }); return onCallback(u.callback_query); }
  const m = u.message; if (!m || !m.chat || typeof m.text !== "string") return;
  const chat = String(m.chat.id), text = m.text.trim(), low = text.toLowerCase().split("@")[0];
  const allowed = (await chats()).includes(chat);
  const PASS = process.env.STATS_PASSWORD || "";
  if (!allowed) {
    if (PASS && eq(text, PASS)) {
      await addChat(chat);
      await tg("deleteMessage", { chat_id: chat, message_id: m.message_id });
      return reply(chat, "<b>Готово, отчёты подключены.</b>\n\nСюда будут приходить новые посетители сайта evakuator04.com, звонки, WhatsApp и чат. Кнопки внизу показывают статистику." + (hasDB() ? "" : "\n\n" + NO_DB));
    }
    return tg("sendMessage", { chat_id: chat, text: "Это бот отчётов сайта evakuator04.com.\n\nЧтобы получать отчёты, отправьте сюда пароль от панели статистики.", reply_markup: { remove_keyboard: true } });
  }
  if (low === "/stop") { await delChat(chat); return tg("sendMessage", { chat_id: chat, text: "Отчёты в этом чате отключены. Чтобы включить снова, отправьте пароль от панели.", reply_markup: { remove_keyboard: true } }); }
  if (low.startsWith("/unban")) {
    const ip = text.split(/\s+/)[1] || "";
    if (!IPRE.test(ip)) return reply(chat, "Напишите адрес после команды, например <code>/unban 95.56.10.20</code>");
    await redis([["SREM", "ban", ip]]);
    return reply(chat, `IP <code>${esc(ip)}</code> убран из списка блокировки. Если он уже добавлен в Google Рекламу, удалите его и там.`);
  }
  const a = ACT[low];
  if (a === "ban") return reply(chat, await banList());
  if (a === "today") return reply(chat, await period(0, 1, "Сегодня"));
  if (a === "yest") return reply(chat, await period(1, 1, "Вчера"));
  if (a === "week") return reply(chat, await period(0, 7, "Неделя"));
  if (a === "month") return reply(chat, await period(0, 30, "Месяц"));
  if (a === "last") return reply(chat, await last());
  if (a === "src") return reply(chat, await sources());
  if (a === "panel") return +chat > 0 ? reply(chat, "<b>Панель статистики</b>\n\nОткроется прямо в Telegram, пароль не нужен. Также есть кнопка «Статистика» слева от поля ввода.", PANEL_WEB) : reply(chat, `<b>Панель статистики</b>\n\n${PANEL}\nПароль тот же, что вы отправляли боту.`, PANEL_BTN);
  return reply(chat, "<b>Отчёты сайта evakuator04.com</b>\n\nВыберите отчёт кнопкой внизу.");
}

async function setup(req) {
  const out = {};
  // кто уже писал боту до включения вебхука: подключаем их, чтобы отчёты не прервались
  const up = await tg("getUpdates", { limit: 100 });
  const found = new Set();
  for (const x of (up && up.result) || []) { const m = x.message || x.channel_post; if (m && m.chat && m.chat.id) found.add(String(m.chat.id)); }
  const r0 = await redis([["GET", "tgchat"]]);
  if (r0 && r0[0]) found.add(String(r0[0]));
  out.chats = [...found];
  for (const c of found) await addChat(c);
  const host = req.headers["x-forwarded-host"] || req.headers.host;
  const hook = `https://${/vercel\.app$/.test(host) ? host : "evakuator04.vercel.app"}/api/tg/`;
  out.webhook = (await tg("setWebhook", { url: hook, secret_token: secret(), allowed_updates: ["message", "callback_query"], drop_pending_updates: false })).ok;
  out.commands = (await tg("setMyCommands", { commands: COMMANDS })).ok;
  out.menu = (await tg("setChatMenuButton", { menu_button: { type: "web_app", text: "Статистика", web_app: { url: PANEL } } })).ok;
  out.name = (await tg("setMyName", { name: "Эвакуатор 04 | Отчёты сайта" })).ok;
  out.short = (await tg("setMyShortDescription", { short_description: "Отчёты сайта evakuator04.com: посетители, звонки, WhatsApp и статистика" })).ok;
  out.desc = (await tg("setMyDescription", { description: "Бот отчётов сайта evakuator04.com.\n\nСразу сообщает о новых посетителях сайта, нажатиях «Позвонить», WhatsApp и чате с менеджером: устройство, город и откуда пришёл клиент.\n\nКнопки показывают статистику за сегодня, вчера, неделю и месяц.\n\nНажмите «Старт» и отправьте пароль от панели статистики." })).ok;
  try {
    const img = await fetch("https://evakuator04.vercel.app/assets/img/bot.jpg").then((r) => r.arrayBuffer());
    const fd = new FormData();
    fd.append("photo", JSON.stringify({ type: "static", photo: "attach://avatar" }));
    fd.append("avatar", new Blob([img], { type: "image/jpeg" }), "bot.jpg");
    const pr = await fetch(`https://api.telegram.org/bot${process.env.TG_BOT_TOKEN}/setMyProfilePhoto`, { method: "POST", body: fd }).then((r) => r.json());
    out.photo = pr.ok || pr.description;
  } catch (e) { out.photo = "error"; }
  for (const c of await chats()) await reply(c, "<b>Бот обновлён.</b>\n\nВнизу появились кнопки: статистика за сегодня, вчера, неделю и месяц, последние визиты, источники и панель." + (hasDB() ? "" : "\n\n" + NO_DB));
  out.db = hasDB();
  return out;
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (!process.env.TG_BOT_TOKEN) { res.status(503).end(); return; }
  if (req.method === "GET") {
    const q = req.query || {};
    if (q.setup && process.env.STATS_PASSWORD && eq(q.key || "", process.env.STATS_PASSWORD)) { res.status(200).json(await setup(req)); return; }
    res.status(404).end(); return;
  }
  if (req.method !== "POST" || !eq(req.headers["x-telegram-bot-api-secret-token"] || "", secret())) { res.status(401).end(); return; }
  let b = req.body; if (typeof b === "string") { try { b = JSON.parse(b); } catch (e) { b = {}; } }
  try { await onUpdate(b || {}); } catch (e) {}
  res.status(200).json({ ok: true });
};
