// static/js/kanban.js
// Канбан: добавление, перемещение (drag-n-drop) и удаление задач.

const lists = {
  todo: document.getElementById("list-todo"),
  doing: document.getElementById("list-doing"),
  done: document.getElementById("list-done"),
};

const taskForm = document.getElementById("taskForm");
const taskTitleInput = document.getElementById("taskTitle");

/**
 * Отрисовать задачи в соответствующих колонках.
 */
function renderTasks(tasks) {
  // Очищаем колонки
  Object.values(lists).forEach((list) => {
    list.innerHTML = "";
  });

  // Раскладываем задачи по статусам
  const byStatus = { todo: [], doing: [], done: [] };
  tasks.forEach((t) => {
    if (byStatus[t.status]) byStatus[t.status].push(t);
  });

  // Рендерим каждую колонку
  Object.keys(byStatus).forEach((status) => {
    const list = lists[status];
    if (byStatus[status].length === 0) {
      const hint = document.createElement("p");
      hint.className = "empty-hint";
      hint.textContent = "Пусто";
      list.appendChild(hint);
      return;
    }
    byStatus[status].forEach((task) => {
      list.appendChild(createTaskElement(task));
    });
  });
}

/**
 * Создать DOM-элемент задачи.
 */
function createTaskElement(task) {
  const el = document.createElement("div");
  el.className = "task";
  el.draggable = true;
  el.dataset.id = task.id;

  const title = document.createElement("span");
  title.textContent = task.title;

  const del = document.createElement("button");
  del.className = "del";
  del.type = "button";
  del.title = "Удалить";
  del.textContent = "×";

  el.appendChild(title);
  el.appendChild(del);

  // Drag-n-drop: запоминаем id
  el.addEventListener("dragstart", (e) => {
    e.dataTransfer.setData("text/plain", String(task.id));
    e.dataTransfer.effectAllowed = "move";
  });

  // Удаление
  del.addEventListener("click", async () => {
    try {
      const tasks = await api("/api/tasks/" + task.id + "/delete", {
        method: "POST",
      });
      renderTasks(tasks);
    } catch (err) {
      alert("Не удалось удалить: " + err.message);
    }
  });

  return el;
}

/**
 * Добавление задачи.
 */
taskForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = taskTitleInput.value.trim();
  if (!title) return;

  try {
    const tasks = await api("/api/tasks", {
      method: "POST",
      body: { title: title },
    });
    taskTitleInput.value = "";
    renderTasks(tasks);
  } catch (err) {
    alert("Не удалось добавить: " + err.message);
  }
});

/**
 * Настройка колонок как зон для drop.
 */
document.querySelectorAll(".column").forEach((column) => {
  column.addEventListener("dragover", (e) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
    column.classList.add("drag-over");
  });

  column.addEventListener("dragleave", () => {
    column.classList.remove("drag-over");
  });

  column.addEventListener("drop", async (e) => {
    e.preventDefault();
    column.classList.remove("drag-over");

    const idStr = e.dataTransfer.getData("text/plain");
    if (!idStr) return;
    const taskId = Number(idStr);
    const status = column.dataset.status;

    try {
      const data = await api("/api/tasks/" + taskId + "/move", {
        method: "POST",
        body: { status: status },
      });
      renderTasks(data.tasks);
      if (typeof data.xp === "number") setXP(data.xp);
    } catch (err) {
      alert("Не удалось переместить: " + err.message);
    }
  });
});

/**
 * Начальная загрузка задач с сервера.
 */
(async function init() {
  try {
    const tasks = await api("/api/tasks", { method: "GET" });
    renderTasks(tasks);
  } catch (err) {
    // тихо игнорируем — колонки останутся пустыми
    console.error("Не удалось загрузить задачи:", err);
  }
})();