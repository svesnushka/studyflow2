// static/js/pet.js
// Переименование питомца Кодика.

const renameBtn = document.getElementById("renameBtn");
const newNameInput = document.getElementById("newName");
const petNameEl = document.getElementById("petName");
const petMessage = document.getElementById("petMessage");

renameBtn.addEventListener("click", async () => {
  const name = newNameInput.value.trim();
  if (!name) {
    petMessage.textContent = "Введите имя.";
    return;
  }

  renameBtn.disabled = true;
  petMessage.textContent = "";

  try {
    const pet = await api("/api/pet/rename", {
      method: "POST",
      body: { name: name },
    });

    petNameEl.textContent = pet.name;
    newNameInput.value = "";
    petMessage.textContent = "Имя сохранено.";
  } catch (err) {
    petMessage.textContent = "Не удалось сохранить: " + err.message;
  } finally {
    renameBtn.disabled = false;
  }
});

// Enter в поле = нажать кнопку
newNameInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    renameBtn.click();
  }
});