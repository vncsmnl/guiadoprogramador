const form = document.querySelector("#filtros");
const status = document.querySelector("#status");
const results = document.querySelector("#resultados");
const more = document.querySelector("#mais");
const query = document.querySelector("#consulta");
const category = document.querySelector("#categoria");
const language = document.querySelector("#idioma");
const level = document.querySelector("#nivel");
const access = document.querySelector("#acesso");
const pageSize = 24;
const languageLabels = { pt: "Português", en: "Inglês", zh: "Chinês", "multilíngue": "Multilíngue" };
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
  const heading = document.createElement("h2");
  const link = document.createElement("a");
  link.href = item.url;
  link.textContent = item.nome;
  heading.append(link);
  const info = document.createElement("p");
  info.textContent = item.descricao;
  const metadata = document.createElement("p");
  metadata.className = "metadados";
  metadata.textContent = [
    item.categoria, ...(item.idiomas ?? []).map((code) => languageLabels[code] ?? code),
    item.nivel, item.acesso
  ].filter(Boolean).join(" · ");
  li.append(heading, info, metadata);
  return li;
}

function showMore() {
  const next = matches.slice(visible, visible + pageSize);
  results.append(...next.map(itemView));
  visible += next.length;
  more.hidden = visible >= matches.length;
  status.textContent = matches.length
    ? `${visible} de ${matches.length} recursos encontrados`
    : "Nenhum recurso corresponde aos filtros.";
}

function filter() {
  const words = normalize(query.value).trim().split(/\s+/).filter(Boolean);
  matches = resources.filter((item) =>
    words.every((word) => item.search.includes(word)) &&
    (!category.value || item.categoria === category.value) &&
    (!language.value || item.idiomas?.includes(language.value)) &&
    (!level.value || item.nivel === level.value) &&
    (!access.value || item.acesso === access.value)
  );
  visible = 0;
  results.replaceChildren();
  showMore();
}

async function load() {
  try {
    const response = await fetch("assets/catalogo.json");
    if (!response.ok) throw new Error(response.status);
    resources = (await response.json())
      .filter((item) => /^https?:\/\//i.test(item.url))
      .map((item) => ({
        ...item, search: normalize(`${item.nome} ${item.descricao} ${item.categoria}`)
      }));
    options(category, resources.map((item) => item.categoria));
    options(language, resources.flatMap((item) => item.idiomas ?? []), languageLabels);
    options(access, resources.map((item) => item.acesso).filter(Boolean),
      { gratuito: "Gratuito", freemium: "Freemium", pago: "Pago" });
    form.addEventListener("submit", (event) => { event.preventDefault(); filter(); });
    form.addEventListener("input", filter);
    form.addEventListener("reset", () => window.setTimeout(filter, 0));
    more.addEventListener("click", () => {
      const firstNew = visible;
      showMore();
      results.children[firstNew]?.querySelector("a")?.focus();
    });
    filter();
  } catch {
    status.textContent = "Não foi possível carregar o catálogo. Recarregue a página para tentar novamente.";
  }
}

load();
