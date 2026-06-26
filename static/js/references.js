
const cards = Array.from(document.querySelectorAll("[data-ref]"));

const PARENTS = {
  categories: { endpoint: "types/", label: (p) => p.name },
  subcategories: { endpoint: "categories/", label: (p) => `${p.name} (${p.type_name})` },
};

function itemLabel(ref, item) {
  if (ref === "categories") return `${item.name} (${item.type_name})`;
  if (ref === "subcategories") return `${item.name} (${item.category_name})`;
  return item.name;
}

async function renderCard(card) {
  const ref = card.dataset.ref;
  const list = card.querySelector("[data-list]");

  const items = await apiList(`${ref}/`);
  list.innerHTML =
    items
      .map(
        (item) => `
      <li class="list-group-item d-flex justify-content-between align-items-center px-0">
        <span>${escapeHtml(itemLabel(ref, item))}</span>
        <button class="btn btn-sm btn-outline-danger py-0" data-delete="${item.id}">×</button>
      </li>`
      )
      .join("") || `<li class="list-group-item text-muted px-0">Пусто</li>`;

  const parent = PARENTS[ref];
  if (parent) {
    const select = card.querySelector("[data-parent]");
    const parents = await apiList(parent.endpoint);
    fillSelect(
      select,
      parents.map((p) => ({ value: p.id, label: parent.label(p) })),
      "— родитель —"
    );
  }
}

async function renderAll() {
  await Promise.all(cards.map(renderCard));
}

cards.forEach((card) => {
  const ref = card.dataset.ref;

  card.querySelector("[data-add]").addEventListener("submit", async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const body = Object.fromEntries(formData.entries());
    try {
      await apiSend("POST", `${ref}/`, body);
      e.target.reset();
      await renderAll();
    } catch (err) {
      alert(err.message);
    }
  });

  card.querySelector("[data-list]").addEventListener("click", async (e) => {
    const id = e.target.dataset.delete;
    if (!id) return;
    const warning =
      ref === "statuses"
        ? "Удалить статус? У связанных записей он будет очищен."
        : "Удалить элемент? Все связанные записи ДДС также будут удалены.";
    if (!confirm(warning)) return;
    try {
      await apiSend("DELETE", `${ref}/${id}/`);
      await renderAll();
    } catch (err) {
      alert(err.message);
    }
  });
});

renderAll().catch((err) => alert(err.message));
