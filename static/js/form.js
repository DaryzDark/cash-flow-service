const txForm = document.getElementById("tx-form");
const formError = document.getElementById("form-error");
const txId = window.TRANSACTION_ID;

const fields = {
  occurred_on: txForm.occurred_on,
  status: txForm.status,
  type: txForm.type,
  category: txForm.category,
  subcategory: txForm.subcategory,
  amount: txForm.amount,
  comment: txForm.comment,
};
async function loadCategories(typeId, selected) {
  const cats = typeId ? await apiList(`categories/?type=${typeId}`) : [];
  fillSelect(fields.category, cats.map((c) => ({ value: c.id, label: c.name })), "— выберите —", selected);
  fields.category.disabled = !typeId;
}

async function loadSubcategories(categoryId, selected) {
  const subs = categoryId ? await apiList(`subcategories/?category=${categoryId}`) : [];
  fillSelect(fields.subcategory, subs.map((s) => ({ value: s.id, label: s.name })), "— выберите —", selected);
  fields.subcategory.disabled = !categoryId;
}

fields.type.addEventListener("change", async () => {
  await loadCategories(fields.type.value);
  await loadSubcategories("");
});

fields.category.addEventListener("change", async () => {
  await loadSubcategories(fields.category.value);
});

async function init() {
  const [statuses, types] = await Promise.all([apiList("statuses/"), apiList("types/")]);
  fillSelect(fields.status, statuses.map((s) => ({ value: s.id, label: s.name })), "— не выбран —");
  fillSelect(fields.type, types.map((t) => ({ value: t.id, label: t.name })), "— выберите —");

  if (txId) {
    document.getElementById("form-title").textContent = "Редактирование записи";
    const t = await apiGet(`transactions/${txId}/`);
    fields.occurred_on.value = t.occurred_on;
    fields.status.value = t.status || "";
    fields.type.value = t.type;
    await loadCategories(t.type, t.category);
    await loadSubcategories(t.category, t.subcategory);
    fields.amount.value = t.amount;
    fields.comment.value = t.comment;
  } else {
    fields.occurred_on.value = new Date().toISOString().slice(0, 10);
  }
}

function validateClient() {
  clearErrors();
  let ok = true;
  const required = {
    occurred_on: "Укажите дату.",
    type: "Выберите тип.",
    category: "Выберите категорию.",
    subcategory: "Выберите подкатегорию.",
  };
  for (const [name, msg] of Object.entries(required)) {
    if (!fields[name].value) {
      setFieldError(name, msg);
      ok = false;
    }
  }
  if (!fields.amount.value || Number(fields.amount.value) <= 0) {
    setFieldError("amount", "Сумма должна быть больше нуля.");
    ok = false;
  }
  return ok;
}

function setFieldError(name, message) {
  const input = fields[name];
  input.classList.add("is-invalid");
  const feedback = input.parentElement.querySelector(".invalid-feedback");
  if (feedback) feedback.textContent = message;
}

function clearErrors() {
  formError.classList.add("d-none");
  txForm.querySelectorAll(".is-invalid").forEach((el) => el.classList.remove("is-invalid"));
}

txForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!validateClient()) return;

  const payload = {
    occurred_on: fields.occurred_on.value,
    status: fields.status.value || null,
    type: fields.type.value,
    category: fields.category.value,
    subcategory: fields.subcategory.value,
    amount: fields.amount.value,
    comment: fields.comment.value,
  };

  try {
    if (txId) {
      await apiSend("PUT", `transactions/${txId}/`, payload);
    } else {
      await apiSend("POST", "transactions/", payload);
    }
    window.location.href = "/";
  } catch (err) {
    showServerErrors(err);
  }
});

function showServerErrors(err) {
  clearErrors();
  const data = err.data || {};
  let hasFieldError = false;
  for (const [name, messages] of Object.entries(data)) {
    if (fields[name]) {
      setFieldError(name, Array.isArray(messages) ? messages.join(" ") : messages);
      hasFieldError = true;
    }
  }
  if (!hasFieldError) {
    formError.textContent = err.message;
    formError.classList.remove("d-none");
  }
}

init().catch((err) => {
  formError.textContent = err.message;
  formError.classList.remove("d-none");
});
