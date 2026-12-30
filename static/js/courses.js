// static/js/courses.js
// Отметка урока пройденным на странице «Курсы».

document.addEventListener("click", async (event) => {
  const btn = event.target.closest(".lesson-done-btn");
  if (!btn) return;

  const lessonId = btn.dataset.lessonId;
  if (!lessonId) return;

  btn.disabled = true;
  btn.textContent = "Сохраняем...";

  try {
    const data = await api("/api/lessons/" + encodeURIComponent(lessonId) + "/done", {
      method: "POST",
    });

    // Обновляем бейдж XP
    if (typeof data.xp === "number") setXP(data.xp);

    // Заменяем кнопку на отметку «пройдено»
    const done = document.createElement("p");
    done.className = "done";
    done.textContent = "✓ Урок пройден (+20 XP)";
    btn.replaceWith(done);

    // Добавляем метку в summary
    const details = btn.closest("details");
    if (details) {
      const summary = details.querySelector("summary");
      if (summary && !summary.querySelector(".done")) {
        const mark = document.createElement("span");
        mark.className = "done";
        mark.textContent = "✓ пройдено";
        summary.appendChild(mark);
      }
    }
  } catch (err) {
    btn.disabled = false;
    btn.textContent = "Отметить как пройденное";
    alert("Не удалось сохранить: " + err.message);
  }
});