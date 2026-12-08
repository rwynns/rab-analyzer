const views = Array.from(document.querySelectorAll("[data-view]"));
const links = document.querySelectorAll("[data-screen]");
const menu = document.querySelector(".menu-toggle");
const currentLabel = document.querySelector("[data-current]");

function showView(moveFocus = false) {
  const hash = location.hash.slice(1);
  if (hash === "konten") return;

  const active = views.find((view) => view.id === hash) ?? document.getElementById("dataset");
  for (const view of views) view.hidden = view !== active;
  for (const link of links) {
    if (link.dataset.screen === active.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  currentLabel.textContent = active.dataset.title;
  document.title = active.dataset.title + " | RAB Analyzer";
  menu.setAttribute("aria-expanded", "false");
  if (moveFocus) {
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
const documentForm = document.getElementById("document-form");
const documentToggle = document.getElementById("add-document");
const documentFeedback = document.getElementById("document-feedback");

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

documentSearch.addEventListener("input", filterDocuments);
documentFilter.addEventListener("change", filterDocuments);
documentToggle.addEventListener("click", () => {
  documentForm.hidden = !documentForm.hidden;
  documentToggle.setAttribute("aria-expanded", String(!documentForm.hidden));
  if (!documentForm.hidden) documentForm.elements.event.focus();
});
documentForm.elements.file.addEventListener("change", (event) => event.target.setCustomValidity(""));
for (const name of ["event", "category"]) {
  documentForm.elements[name].addEventListener("input", (event) => event.target.setCustomValidity(""));
}
documentForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const fields = documentForm.elements;
  const fileName = fields.file.files[0]?.name ?? "";
  for (const name of ["event", "category"]) {
    if (fields[name].value.trim() !== "") continue;
    fields[name].setCustomValidity("Isi kolom ini terlebih dahulu.");
    fields[name].reportValidity();
    return;
  }
  if (!/\.(pdf|xlsx)$/i.test(fileName)) {
    fields.file.setCustomValidity("Pilih berkas PDF atau XLSX.");
    fields.file.reportValidity();
    return;
  }

  const row = documentTable.insertRow(documentEmpty.sectionRowIndex);
  row.dataset.document = "demo";
  const number = row.insertCell();
  number.className = "row-number";
  number.textContent = documentTable.querySelectorAll("[data-document]").length;
  const heading = document.createElement("th");
  heading.scope = "row";
  heading.textContent = fields.event.value.trim();
  row.append(heading);
  row.insertCell().textContent = fields.category.value.trim();
  const source = row.insertCell();
  source.className = "source-cell";
  const file = document.createElement("span");
  file.textContent = fileName;
  const description = document.createElement("small");
  description.textContent = "Tambahan demo";
  source.append(file, description);
  const amount = row.insertCell();
  amount.className = "amount";
  amount.textContent = "—";
  amount.setAttribute("aria-label", "Total anggaran belum tersedia");
  documentFilter.querySelector('[value="demo"]').hidden = false;
  documentFilter.value = "demo";
  documentSearch.value = "";
  documentForm.reset();
  documentFeedback.textContent = heading.textContent + " ditambahkan ke daftar demo.";
  filterDocuments();
});

const transactionDocument = document.getElementById("transaction-document");
const transactionGroup = document.getElementById("transaction-group");

function updateTransaction() {
  for (const example of document.querySelectorAll("[data-transaction]")) {
    example.hidden = example.dataset.transaction !== transactionGroup.value;
  }
}

transactionGroup.addEventListener("change", updateTransaction);
transactionDocument.addEventListener("change", () => {
  const documentId = transactionDocument.value;
  for (const option of transactionGroup.options) {
    option.disabled = option.dataset.doc !== documentId;
    option.hidden = option.disabled;
  }
  transactionGroup.value = Array.from(transactionGroup.options).find((option) => !option.disabled).value;
  for (const row of document.querySelectorAll("[data-basket-doc]")) {
    row.hidden = row.dataset.basketDoc !== documentId;
  }
  updateTransaction();
});

const numberFormat = new Intl.NumberFormat("id-ID", { maximumFractionDigits: 2 });
const analysisForms = Array.from(document.querySelectorAll(".analysis-form"));
const settingsForm = document.getElementById("settings-form");

function metrics(row, scenario) {
  return row.dataset[scenario].split(",").map(Number);
}

function qualifies(values, minimumSupport, minimumConfidence) {
  return values[0] >= minimumSupport &&
    (minimumConfidence === undefined || (values[1] >= minimumConfidence && values[2] > 1));
}

function updateAnalysis(form) {
  const section = form.closest("[data-view]");
  const scenario = form.elements.scenario.value === "gabungan" ? "combined" : "source";
  const minimumSupport = form.elements.support.valueAsNumber;
  const minimumConfidence = form.elements.confidence?.valueAsNumber;
  const isRule = form.dataset.rule === "yes";
  let visibleCount = 0;

  for (const row of section.querySelectorAll("[data-result]")) {
    const values = metrics(row, scenario);
    row.hidden = !qualifies(values, minimumSupport, minimumConfidence);
    if (!row.hidden) visibleCount += 1;
    row.querySelectorAll("[data-metric]").forEach((cell, index) => {
      const suffix = index === 0 || (isRule && index === 1) ? "%" : "";
      cell.textContent = numberFormat.format(values[index]) + suffix;
    });
  }
  section.querySelector(".empty-result").hidden = visibleCount !== 0;
  section.querySelector(".result-count").textContent = visibleCount + " contoh";
}

function updateComparison(minimumSupport, minimumConfidence) {
  const itemsets = Array.from(document.querySelectorAll("#fp-growth [data-result]"));
  const rules = Array.from(document.querySelectorAll("#asosiasi [data-result]"));
  for (const scenario of ["source", "combined"]) {
    const setCount = itemsets.filter((row) => qualifies(metrics(row, scenario), minimumSupport)).length;
    const ruleCount = rules.filter((row) => qualifies(metrics(row, scenario), minimumSupport, minimumConfidence)).length;
    document.querySelector('[data-compare="' + scenario + '-itemsets"]').textContent = setCount;
    document.querySelector('[data-compare="' + scenario + '-rules"]').textContent = ruleCount;
  }
  document.getElementById("comparison-thresholds").textContent =
    "Ambang demo sama untuk kedua skenario · Support " + numberFormat.format(minimumSupport) +
    "% · Confidence " + numberFormat.format(minimumConfidence) + "%";
}

for (const form of analysisForms) {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    updateAnalysis(form);
  });
}

settingsForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const { support, confidence } = settingsForm.elements;
  for (const form of analysisForms) {
    form.elements.support.value = support.value;
    if (form.elements.confidence) form.elements.confidence.value = confidence.value;
    updateAnalysis(form);
  }
  updateComparison(support.valueAsNumber, confidence.valueAsNumber);
  document.getElementById("settings-feedback").textContent =
    "Parameter diterapkan pada Frequent Itemset, Aturan Asosiasi, dan Perbandingan.";
});
