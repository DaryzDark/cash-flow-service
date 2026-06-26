const API = window.API_BASE;

async function toError(response) {
  let data = {};
  try {
    data = await response.json();
  } catch (e) {
  }
  const error = new Error(data.detail || "Ошибка запроса к серверу.");
  error.status = response.status;
  error.data = data; 
  return error;
}

async function apiList(path) {
  let url = `${API}/${path}`;
  const items = [];
  while (url) {
    const response = await fetch(url);
    if (!response.ok) throw await toError(response);
    const data = await response.json();
    if (Array.isArray(data)) {
      items.push(...data);
      url = null;
    } else {
      items.push(...data.results);
      url = data.next; 
    }
  }
  return items;
}

async function apiGet(path) {
  const response = await fetch(`${API}/${path}`);
  if (!response.ok) throw await toError(response);
  return response.json();
}

async function apiSend(method, path, body) {
  const response = await fetch(`${API}/${path}`, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : null,
  });
  if (!response.ok) throw await toError(response);
  return response.status === 204 ? null : response.json();
}

function fillSelect(select, items, placeholder, selectedValue) {
  select.innerHTML = "";
  if (placeholder !== null) {
    const opt = new Option(placeholder, "");
    select.add(opt);
  }
  items.forEach(({ value, label }) => {
    const opt = new Option(label, value);
    if (String(value) === String(selectedValue)) opt.selected = true;
    select.add(opt);
  });
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value == null ? "" : value;
  return div.innerHTML;
}
