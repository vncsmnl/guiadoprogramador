const form = document.querySelector("#filtros");
const status = document.querySelector("#status");
const results = document.querySelector("#resultados");
const more = document.querySelector("#mais");
const query = document.querySelector("#consulta");
const category = document.querySelector("#categoria");
const language = document.querySelector("#idioma");
const level = document.querySelector("#nivel");
const access = document.querySelector("#acesso");
const filterPanel = document.querySelector("#painel-filtros");
const filterFields = document.querySelector("#opcoes");
const filterCount = document.querySelector("#total-filtros");
const reset = document.querySelector("#limpar-filtros");
const empty = document.querySelector("#sem-resultados");
const error = document.querySelector("#erro");
const retry = document.querySelector("#tentar");
const shortcuts = document.querySelectorAll(".atalhos a");
const fields = { q: query, categoria: category, idioma: language, nivel: level, acesso: access };
const pageSize = 24;
const number = new Intl.NumberFormat("pt-BR", { useGrouping: "always" });
const languageLabels = { pt: "Português", en: "Inglês", zh: "Chinês", "multilíngue": "Multilíngue" };
const accessLabels = { gratuito: "Gratuito", freemium: "Freemium", pago: "Pago" };
let resources = [];
let matches = [];
let visible = 0;

function normalize(value) {
  return value.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}

function options(select, values, labels = {}) {
  for (const value of [...new Set(values)].sort(
    (a, b) => (labels[a] ?? a).localeCompare(labels[b] ?? b, "pt-BR")
  )) {
    select.add(new Option(labels[value] ?? value, value));
  }
}

function itemView(item) {
  const li = document.createElement("li");
  const heading = document.createElement("h3");
  const link = document.createElement("a");
  link.href = item.url;
  link.textContent = item.nome;
  link.insertAdjacentHTML("beforeend", '<svg class="link-externo" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18 18 6M8 6h10v10"/></svg>');
  heading.append(link);
  const info = document.createElement("p");
  info.textContent = item.descricao;
  const metadata = document.createElement("p");
  metadata.className = "metadados";
  metadata.textContent = [
    item.categoria, ...(item.idiomas ?? []).map((code) => languageLabels[code] ?? code),
    item.nivel, accessLabels[item.acesso]
  ].filter(Boolean).join(" · ");
  li.append(heading, info, metadata);
  return li;
}

function updateAddress() {
  const address = new URL(window.location.href);
  for (const [name, field] of Object.entries(fields)) {
    const value = field.value.trim();
    if (value) address.searchParams.set(name, value);
    else address.searchParams.delete(name);
  }
  window.history.replaceState(null, "", address);
  const activeFilters = [category, language, level, access].filter((field) => field.value).length;
  filterCount.textContent = `(${activeFilters})`;
  filterCount.hidden = activeFilters === 0;
  reset.disabled = activeFilters === 0 && !query.value.trim();
  for (const shortcut of shortcuts) {
    const active = new URL(shortcut.href).searchParams.toString() === address.searchParams.toString();
    if (active) shortcut.setAttribute("aria-current", "true");
    else shortcut.removeAttribute("aria-current");
  }
}

function restoreAddress() {
  const params = new URLSearchParams(window.location.search);
  for (const [name, field] of Object.entries(fields)) {
    field.value = params.get(name) ?? "";
    if (field instanceof HTMLSelectElement && field.selectedIndex === -1) field.selectedIndex = 0;
  }
}

function showMore() {
  const next = matches.slice(visible, visible + pageSize);
  results.append(...next.map(itemView));
  visible += next.length;
  more.hidden = visible >= matches.length;
  empty.hidden = matches.length > 0;
  status.textContent = matches.length
    ? `${number.format(visible)} de ${number.format(matches.length)} ${matches.length === 1 ? "recurso" : "recursos"}`
    : "Nenhum recurso encontrado.";
}

function filter() {
  const term = normalize(query.value).trim();
  const words = term.split(/\s+/).filter(Boolean);
  matches = resources.filter((item) =>
    words.every((word) => item.search.includes(word)) &&
    (!category.value || item.categoria === category.value) &&
    (!language.value || item.idiomas?.includes(language.value)) &&
    (!level.value || item.nivel === level.value) &&
    (!access.value || item.acesso === access.value)
  );
  if (words.length) {
    function rank(item) {
      if (item.searchName === term) return 3;
      if (item.searchName.startsWith(term)) return 2;
      return Number(words.every((word) => item.searchName.includes(word)));
    }
    matches.sort((a, b) => rank(b) - rank(a));
  }
  visible = 0;
  results.replaceChildren();
  showMore();
  updateAddress();
}

async function load() {
  const recovering = !error.hidden;
  status.textContent = "Carregando catálogo…";
  retry.disabled = true;
  try {
    const response = await fetch("assets/catalogo.json");
    if (!response.ok) throw new Error(response.status);
    resources = (await response.json())
      .filter((item) => /^https?:\/\//i.test(item.url))
      .map((item) => ({
        ...item,
        searchName: normalize(item.nome.replace(/^❤️\s*/, "")),
        search: normalize(`${item.nome} ${item.descricao} ${item.categoria}`)
      }));
    options(category, resources.map((item) => item.categoria));
    options(language, resources.flatMap((item) => item.idiomas ?? []), languageLabels);
    options(access, resources.map((item) => item.acesso).filter(Boolean), accessLabels);
    restoreAddress();
    error.hidden = true;
    query.disabled = false;
    filterFields.disabled = false;
    filter();
    if (recovering) query.focus();
  } catch {
    status.textContent = "Não foi possível carregar o catálogo.";
    error.hidden = false;
    retry.disabled = false;
  }
}

filterPanel.open = window.matchMedia("(min-width: 46.01rem)").matches;
form.addEventListener("submit", (event) => { event.preventDefault(); filter(); });
query.addEventListener("input", filter);
filterFields.addEventListener("change", filter);
form.addEventListener("reset", () => window.setTimeout(() => {
  filter();
  query.focus();
}, 0));
window.addEventListener("popstate", () => { restoreAddress(); filter(); });
more.addEventListener("click", () => {
  const firstNew = visible;
  showMore();
  results.children[firstNew]?.querySelector("a")?.focus();
});
retry.addEventListener("click", load);
load();
