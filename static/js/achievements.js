// static/js/achievements.js
// Страница достижений: подгружает актуальный список с /api/achievements
// и обновляет карточки (например, если открыть страницу в другой вкладке
// после действий на канбане/курсах/таймере).

async function refreshAchievements() {
  const list = document.getElementById("achievementsList");
  if (!list) return;

  try {
    const achievements = await api("/api/achievements", { method: "GET" });

    const unlockedCount = achievements.filter((a) => a.unlocked).length;
    const countEl = document.getElementById("achCount");
    if (countEl) countEl.textContent = String(unlockedCount);

    // Перерисовываем карточки
    list.innerHTML = "";
    achievements.forEach((a) => {
      const card = document.createElement("div");
      card.className = "badge " + (a.unlocked ? "badge-unlocked" : "badge-locked");
      card.dataset.achievementId = a.id;

      const icon = document.createElement("span");
      icon.className = "badge-icon";
      icon.textContent = a.unlocked ? "🏆" : "🔒";

      const title = document.createElement("span");
      title.className = "badge-title";
      title.textContent = a.title;

      const xp = document.createElement("span");
      xp.className = "badge-xp";
      xp.textContent = "+" + a.xp + " XP";

      const desc = document.createElement("span");
      desc.className = "badge-desc";
      desc.textContent = a.description;

      card.appendChild(icon);
      card.appendChild(title);
      card.appendChild(xp);
      card.appendChild(desc);
      list.appendChild(card);
    });
  } catch (err) {
    console.error("Не удалось загрузить достижения:", err);
  }
}

refreshAchievements();