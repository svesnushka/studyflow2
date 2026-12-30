// static/js/timer.js
// Таймер фокуса: старт, пауза, сброс.
// Достижение «Фокус-сессия» засчитывается только при завершении полного цикла (00:00).

const SESSION_SECONDS = 25 * 60; // 25 минут

let remaining = SESSION_SECONDS;
let intervalId = null;
let secondsThisSession = 0; // сколько секунд прошло в текущей сессии
let minutesSent = 0;        // сколько минут уже отправлено на сервер

const timeDisplay = document.getElementById("timeDisplay");
const startBtn = document.getElementById("startBtn");
const pauseBtn = document.getElementById("pauseBtn");
const resetBtn = document.getElementById("resetBtn");
const focusMinutesEl = document.getElementById("focusMinutes");

/**
 * Форматировать секунды как MM:SS.
 */
function formatTime(totalSeconds) {
  const m = Math.floor(totalSeconds / 60);
  const s = totalSeconds % 60;
  return String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
}

/**
 * Обновить отображение.
 */
function render() {
  timeDisplay.textContent = formatTime(remaining);
  if (focusMinutesEl) {
    focusMinutesEl.textContent = String(Math.floor(secondsThisSession / 60));
  }
}

/**
 * Отправить накопленные минуты на сервер.
 * sessionDone = true, только если таймер дошёл до 00:00.
 */
async function sendProgress(sessionDone = false) {
  const totalMinutes = Math.floor(secondsThisSession / 60);
  const toSend = totalMinutes - minutesSent;
  if (toSend <= 0 && !sessionDone) return;

  minutesSent = totalMinutes;
  try {
    const data = await api("/api/timer", {
      method: "POST",
      body: { seconds: toSend * 60, session_done: sessionDone },
    });
    if (typeof data.xp === "number") setXP(data.xp);
  } catch (err) {
    console.error("Не удалось отправить прогресс таймера:", err);
  }
}

/**
 * Один тик — раз в секунду.
 */
function tick() {
  if (remaining <= 0) {
    clearInterval(intervalId);
    intervalId = null;
    sendProgress(true); // сессия завершена
    return;
  }
  remaining -= 1;
  secondsThisSession += 1;
  render();

  // Каждую минуту отправляем накопленное
  const fullMinutes = Math.floor(secondsThisSession / 60);
  if (fullMinutes > minutesSent) {
    sendProgress(false);
  }
}

/**
 * Старт.
 */
startBtn.addEventListener("click", () => {
  if (intervalId !== null) return; // уже идёт
  if (remaining <= 0) remaining = SESSION_SECONDS;
  intervalId = setInterval(tick, 1000);
});

/**
 * Пауза.
 */
pauseBtn.addEventListener("click", () => {
  if (intervalId !== null) {
    clearInterval(intervalId);
    intervalId = null;
  }
});

/**
 * Сброс.
 */
resetBtn.addEventListener("click", () => {
  if (intervalId !== null) {
    clearInterval(intervalId);
    intervalId = null;
  }
  // Если были накопленные минуты — отправим их перед сбросом (без session_done)
  sendProgress(false);
  remaining = SESSION_SECONDS;
  secondsThisSession = 0;
  minutesSent = 0;
  render();
});

// Начальная отрисовка
render();