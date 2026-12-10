# Эвакуатор 04 (evakuator04.com)

Эвакуатор в Актобе и Актюбинской области, межгород по Казахстану. Генератор: `python3 src/build.py` → `dist/` (Vercel собирает сам).

- Тексты, телефон, города, маршруты, FAQ — `src/data.py`.
- Иконки и иллюстрация — `python3 src/images.py` (исходники в `images/`, нужен Pillow).
- Баннеры-превью ссылок — `python3 src/render_brand.py` (нужен Playwright), затем снова `build.py`.
- ИИ-помощник: `api/chat.js`, переменная `ANTHROPIC_API_KEY` в Vercel. Без ключа чат отвечает по встроенной базе.
- Отчёт о посетителях в Telegram: `api/hit.js`, переменные `TG_BOT_TOKEN` и `TG_CHAT_ID` в Vercel.
- Статистика: Vercel → проект → Analytics → Enable (скрипт уже подключён).
- Приложение (PWA): `site.webmanifest`, `sw.js`, страница `/prilozhenie/`.
