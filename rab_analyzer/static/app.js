const views = Array.from(document.querySelectorAll("[data-view]"));
const initialView = views.find((view) => !view.hidden);
const links = document.querySelectorAll("[data-screen]");
const menu = document.querySelector(".menu-toggle");
const currentLabel = document.querySelector("[data-current]");

function showView(moveFocus = false) {
  const hash = location.hash.slice(1);
  if (hash === "konten") return;

  const analysisLink = Array.from(links).find((link) => link.dataset.screen === hash && !link.hash);
  if (analysisLink && !document.getElementById(hash)) {
    location.replace(analysisLink.href);
    return;
  }

  const active = views.find((view) => view.id === hash)
    ?? document.getElementById(hash)?.closest("[data-view]") ?? initialView;
  for (const view of views) view.hidden = view !== active;
  for (const link of links) {
    if (link.dataset.screen === active.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  currentLabel.textContent = active.dataset.title;
  document.title = active.dataset.title + " | RAB Analyzer";
  menu.setAttribute("aria-expanded", "false");
  if (moveFocus) {
    if (hash === "rincian-dokumen") {
      document.getElementById(hash).scrollIntoView();
      return;
    }
    window.scrollTo(0, 0);
    active.querySelector("h1").focus({ preventScroll: true });
  }
}

menu.addEventListener("click", () => {
  menu.setAttribute("aria-expanded", String(menu.getAttribute("aria-expanded") !== "true"));
});
document.querySelector(".navigation").addEventListener("click", (event) => {
  const link = event.target.closest("[data-screen]");
  if (link?.hash === location.hash) showView(true);
});
window.addEventListener("hashchange", () => showView(true));
showView();

const documentTable = document.getElementById("documents");
const documentEmpty = document.getElementById("documents-empty");
const documentCount = document.getElementById("dataset-count");
const documentSearch = document.getElementById("document-search");
const documentFilter = document.getElementById("document-filter");
function filterDocuments() {
  const query = documentSearch.value.trim().toLocaleLowerCase("id");
  const category = documentFilter.value;
  let visibleCount = 0;
  for (const row of documentTable.querySelectorAll("[data-document]")) {
    const matchesQuery = row.textContent.toLocaleLowerCase("id").includes(query);
    row.hidden = !matchesQuery || (category !== "" && row.dataset.document !== category);
    if (!row.hidden) visibleCount += 1;
  }
  documentEmpty.hidden = visibleCount !== 0;
  documentCount.textContent = visibleCount + " dokumen";
}

documentSearch?.addEventListener("input", filterDocuments);
documentFilter?.addEventListener("change", filterDocuments);

const ruleSearch = document.getElementById("rule-search");
if (ruleSearch) {
  const rows = document.querySelectorAll("#association-rules [data-rule]");
  const ruleCount = document.getElementById("rule-count");
  const rulesEmpty = document.getElementById("rules-empty");

  function filterRules() {
    const query = ruleSearch.value.trim().toLocaleLowerCase("id");
    let visibleCount = 0;
    for (const row of rows) {
      const items = Array.from(row.querySelectorAll("[data-rule-items]"));
      row.hidden = !items.some((cell) => cell.textContent.toLocaleLowerCase("id").includes(query));
      if (!row.hidden) visibleCount += 1;
    }
    ruleCount.textContent = visibleCount + " aturan";
    rulesEmpty.hidden = visibleCount !== 0;
  }

  ruleSearch.addEventListener("input", filterRules);
  filterRules();
}
