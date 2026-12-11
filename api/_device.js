// Модель устройства посетителя.
// iPhone не сообщает модель сайтам, поэтому её определяем по размеру экрана: одинаковые экраны у нескольких моделей дают список через «/».
// Android в Chrome, Samsung Internet, Edge и Opera отдаёт код модели (например SM-S928B), его переводим в название.
const IPHONE = {
  "320x568@2": "iPhone SE (1-е поколение) / 5s",
  "375x667@2": "iPhone SE (2-е или 3-е поколение) / 6s / 7 / 8",
  "414x736@3": "iPhone 6s Plus / 7 Plus / 8 Plus",
  "375x812@3": "iPhone X / XS / 11 Pro / 12 mini / 13 mini",
  "414x896@2": "iPhone XR / 11",
  "414x896@3": "iPhone XS Max / 11 Pro Max",
  "390x844@3": "iPhone 12 / 12 Pro / 13 / 13 Pro / 14 / 16e",
  "428x926@3": "iPhone 12 Pro Max / 13 Pro Max / 14 Plus",
  "393x852@3": "iPhone 14 Pro / 15 / 15 Pro / 16",
  "430x932@3": "iPhone 14 Pro Max / 15 Plus / 15 Pro Max / 16 Plus",
  "402x874@3": "iPhone 16 Pro / 17 / 17 Pro",
  "420x912@3": "iPhone Air",
  "440x956@3": "iPhone 16 Pro Max / 17 Pro Max",
};
const IPAD = {
  "768x1024@2": "iPad 9,7″ / mini 4–5", "744x1133@2": "iPad mini 6–7", "810x1080@2": "iPad 10,2″",
  "820x1180@2": "iPad 10,9″ / Air 4–5", "834x1112@2": "iPad Air 3 / Pro 10,5″", "834x1194@2": "iPad Pro 11″ / Air 11″",
  "834x1210@2": "iPad Pro 11″ (M4)", "1024x1366@2": "iPad Pro 12,9″ / Air 13″", "1032x1376@2": "iPad Pro 13″ (M4)",
};
const SAMSUNG = {
  S948: "Galaxy S26 Ultra", S947: "Galaxy S26+", S942: "Galaxy S26",
  S938: "Galaxy S25 Ultra", S936: "Galaxy S25+", S931: "Galaxy S25", S937: "Galaxy S25 Edge", S731: "Galaxy S25 FE",
  S928: "Galaxy S24 Ultra", S926: "Galaxy S24+", S921: "Galaxy S24", S721: "Galaxy S24 FE",
  S918: "Galaxy S23 Ultra", S916: "Galaxy S23+", S911: "Galaxy S23", S711: "Galaxy S23 FE",
  S908: "Galaxy S22 Ultra", S906: "Galaxy S22+", S901: "Galaxy S22", G998: "Galaxy S21 Ultra", G996: "Galaxy S21+", G991: "Galaxy S21", G990: "Galaxy S21 FE",
  F966: "Galaxy Z Fold7", F956: "Galaxy Z Fold6", F946: "Galaxy Z Fold5", F936: "Galaxy Z Fold4",
  F766: "Galaxy Z Flip7", F741: "Galaxy Z Flip6", F731: "Galaxy Z Flip5", F721: "Galaxy Z Flip4",
  A566: "Galaxy A56", A366: "Galaxy A36", A266: "Galaxy A26", A165: "Galaxy A16", A166: "Galaxy A16 5G", A065: "Galaxy A06",
  A556: "Galaxy A55", A356: "Galaxy A35", A256: "Galaxy A25", A155: "Galaxy A15", A156: "Galaxy A15 5G", A057: "Galaxy A05s", A055: "Galaxy A05",
  A546: "Galaxy A54", A346: "Galaxy A34", A245: "Galaxy A24", A145: "Galaxy A14", A146: "Galaxy A14 5G", A047: "Galaxy A04s", A045: "Galaxy A04",
  A536: "Galaxy A53", A336: "Galaxy A33", A235: "Galaxy A23", A135: "Galaxy A13", A137: "Galaxy A13", A035: "Galaxy A03", A037: "Galaxy A03s",
  A525: "Galaxy A52", A526: "Galaxy A52 5G", A528: "Galaxy A52s", A325: "Galaxy A32", A225: "Galaxy A22", A125: "Galaxy A12", A127: "Galaxy A12", A022: "Galaxy A02",
  M156: "Galaxy M15", M346: "Galaxy M34", M146: "Galaxy M14", X200: "Galaxy Tab A8", X210: "Galaxy Tab A9+", X110: "Galaxy Tab A9",
};
const clean = (v, n) => String(v == null ? "" : v).replace(/[<>&"]/g, "").trim().slice(0, n);

function androidName(code) {
  const c = clean(code, 60);
  if (!c || /^K$/i.test(c)) return "";
  const sm = c.match(/^SM-([A-Z]\d{3})/i);
  if (sm) return (SAMSUNG[sm[1].toUpperCase()] || "Samsung") + " (" + c + ")";
  if (/^Pixel/i.test(c)) return "Google " + c;
  if (/^(Redmi|POCO|Mi |Xiaomi|HONOR|HUAWEI|OnePlus|realme|OPPO|vivo|TECNO|Infinix|motorola|moto|Nokia|Galaxy)/i.test(c)) return c;
  if (/^\d{4,5}[A-Z0-9]{4,7}$/i.test(c)) return "Xiaomi / Redmi / POCO (" + c + ")";
  if (/^(RMX)/i.test(c)) return "realme (" + c + ")";
  if (/^(CPH)/i.test(c)) return "OPPO (" + c + ")";
  if (/^(V2\d{3})/i.test(c)) return "vivo (" + c + ")";
  if (/^(TECNO|KJ|KI|CK|BG)/i.test(c)) return "TECNO (" + c + ")";
  if (/^X6\d{2}/i.test(c)) return "Infinix (" + c + ")";
  return c;
}

// b.m — модель из браузера (Client Hints), b.sw/b.sh — экран в CSS-пикселях, b.dpr — плотность
function model(ua, b) {
  b = b || {};
  const w = Math.min(+b.sw || 0, +b.sh || 0), h = Math.max(+b.sw || 0, +b.sh || 0), dpr = Math.round(+b.dpr || 0);
  const scr = w && h ? `${w}x${h}@${dpr}` : "";
  if (/iPhone/.test(ua)) return IPHONE[scr] || "iPhone" + (w ? ` (экран ${w}×${h})` : "");
  if (/iPad/.test(ua) || (/Macintosh/.test(ua) && +b.tp > 1)) return IPAD[scr] || "iPad";
  if (/Android/.test(ua)) {
    let n = androidName(b.m);
    if (!n) { const m = ua.match(/Android [^;]*;\s*([^;)]+?)(?:\s+Build|\))/); n = androidName(m && m[1]); }
    return n || "Android";
  }
  if (/Windows/.test(ua)) return "Компьютер, Windows" + (w ? ` (${h}×${w})` : "");
  if (/Mac OS X/.test(ua)) return "Mac" + (w ? ` (${h}×${w})` : "");
  if (/CrOS/.test(ua)) return "Chromebook";
  if (/Linux/.test(ua)) return "Компьютер, Linux";
  return "Неизвестно";
}
function browser(ua) {
  if (/YaBrowser/.test(ua)) return "Яндекс Браузер"; if (/SamsungBrowser/.test(ua)) return "Samsung Internet";
  if (/Edg[A-Za-z]*\//.test(ua)) return "Edge"; if (/OPR\/|OPT\//.test(ua)) return "Opera";
  if (/Instagram/.test(ua)) return "Instagram"; if (/FBAN|FBAV/.test(ua)) return "Facebook"; if (/Telegram/.test(ua)) return "Telegram";
  if (/MiuiBrowser/.test(ua)) return "Mi Браузер"; if (/CriOS|Chrome\//.test(ua)) return "Chrome";
  if (/FxiOS|Firefox\//.test(ua)) return "Firefox"; if (/Safari\//.test(ua)) return "Safari";
  return "браузер";
}
// ov — настоящая версия Android из браузера (в строке браузера Chrome всегда пишет «Android 10»)
function osVer(ua, ov) {
  let m = ua.match(/OS (\d+)_(\d+)[^ ]* like Mac OS X/);
  // Safari на iOS 26 и новее по-прежнему называет себя iOS 18.6
  if (m) return (/iPad/.test(ua) ? "iPadOS " : "iOS ") + m[1] + (m[2] !== "0" ? "." + m[2] : "") + (m[1] === "18" && m[2] === "6" ? " или новее" : "");
  if (/Android/.test(ua) && ov && /^\d+(\.\d+)*$/.test(String(ov))) return "Android " + String(ov).split(".")[0];
  m = ua.match(/Android (\d+(?:\.\d+)?)/); if (m) return "Android " + m[1];
  return "";
}
module.exports = { model, browser, osVer, clean };
