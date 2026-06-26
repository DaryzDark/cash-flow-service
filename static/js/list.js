
const form = document.getElementById("filters");
const rowsEl = document.getElementById("rows");
const emptyEl = document.getElementById("empty");

const moneyFmt = new Intl.NumberFormat("ru-RU", { minimumFractionDigits: 2 });

async function loadFilterOptions() {
  const [statuses, types, categories, subcategories] = await Promise.all([
    apiList("statuses/"),
    apiList("types/"),
    apiList("categories/"),
    apiList("subcategories/"),
  ]);
  fillSelect(form.status, statuses.map((s) => ({ value: s.id, label: s.name })), "Все");
  fillSelect(form.type, types.map((t) => ({ value: t.id, label: t.name })), "Все");
  fillSelect(
    form.category,
    categories.map((c) => ({ value: c.id, label: `${c.name} (${c.type_name})` })),
    "Все"
  );
  fillSelect(
    form.subcategory,
    subcategories.map((s) => ({ value: s.id, label: `${s.name} (${s.category_name})` })),
    "Все"
  );
}

function buildQuery() {
  const params = new URLSearchParams();
  new FormData(form).forEach((value, key) => {
    if (value) params.append(key, value);
  });
  const qs = params.toString();
  return qs ? `?${qs}` : "";
}

async function loadTransactions() {
  const items = await apiList(`transactions/${buildQuery()}`);
  rowsEl.innerHTML = items.map(renderRow).join("");
  emptyEl.classList.toggle("d-none", items.length > 0);
}

function renderRow(t) {
  const date = t.occurred_on.split("-").reverse().join(".");
  return `
    <tr>
      <td>${date}</td>
      <td>${escapeHtml(t.status_name) || "—"}</td>
      <td>${escapeHtml(t.type_name)}</td>
      <td>${escapeHtml(t.category_name)}</td>
      <td>${escapeHtml(t.subcategory_name)}</td>
      <td class="text-end">${moneyFmt.format(t.amount)}</td>
      <td class="comment">${escapeHtml(t.comment)}</td>
      <td class="text-end">
        <a href="/transactions/${t.id}/edit/" class="btn btn-sm btn-outline-primary">Изм.</a>
        <button class="btn btn-sm btn-outline-danger" data-delete="${t.id}">Удал.</button>
      </td>
    </tr>`;
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  loadTransactions();
});

form.addEventListener("reset", () => {
  setTimeout(loadTransactions, 0);
});

rowsEl.addEventListener("click", async (e) => {
  const id = e.target.dataset.delete;
  if (!id) return;
  if (!confirm("Удалить запись?")) return;
  try {
    await apiSend("DELETE", `transactions/${id}/`);
    loadTransactions();
  } catch (err) {
    alert(err.message);
  }
});

(async function init() {
  try {
    await loadFilterOptions();
    await loadTransactions();
  } catch (err) {
    alert(err.message);
  }
})();
