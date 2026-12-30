// static/js/common.js
// Общие утилиты для всех страниц StudyFlow.

/**
 * Обёртка над fetch для JSON-API.
 * Возвращает распарсенный JSON или бросает ошибку.
 */
async function api(url, options = {}) {
  const opts = Object.assign({}, options);
  opts.headers = Object.assign(
    { "Content-Type": "application/json" },
    opts.headers || {}
  );
  if (opts.body && typeof opts.body !== "string") {
    opts.body = JSON.stringify(opts.body);
  }
  const res = await fetch(url, opts);
  if (!res.ok) {
    let message = "Ошибка запроса";
    try {
      const data = await res.json();
      if (data && data.error) message = data.error;
    } catch (_) {
      /* тело не JSON — оставляем общее сообщение */
    }
    throw new Error(message);
  }
  return res.json();
}

/**
 * Обновить бейдж XP в шапке.
 */
function setXP(value) {
  const el = document.getElementById("xpBadge");
  if (el) el.textContent = "XP: " + value;
}

// Экспортируем в глобальную область (обычные скрипты, не модули).
window.api = api;
window.setXP = setXP;