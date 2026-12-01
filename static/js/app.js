(() => {
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => [...document.querySelectorAll(sel)];

  const toastEl = $("#toast");
  const logEl = $("#log");
  const logIntro = $("#log-intro");
  const chartList = $("#chart-list");
  const chartFilters = $("#chart-filters");
  const chartView = $("#chart-view");
  const chartTitle = $("#chart-title");
  const chartBlurb = $("#chart-blurb");
  const chartTag = $("#chart-tag");
  const statsEl = $("#summary-stats");
  const resultEl = $("#predict-result");

  const dolgozik = $("#dolgozik");
  const dualis = $("#dualis");
  const munkaorak = $("#munkaorak_hetente");
  const munkaVesz = $("#munka_vesz_ido_tanulastol");
  const jelenlet = $("#jelenleti_arany");

  let allCharts = [];
  let activeGroup = "Összes";
  let activeFile = null;

  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    setTimeout(() => toastEl.classList.remove("show"), 2600);
  }

  function switchPanel(name) {
    $$(".nav-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.panel === name);
    });
    $$(".panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `panel-${name}`);
    });
  }

  $$(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchPanel(btn.dataset.panel));
  });

  function selectedDatasetId() {
    const checked = document.querySelector('input[name="dataset_id"]:checked');
    return checked ? checked.value : "altalanos";
  }

  function bindDatasetCards() {
    $$(".dataset-card").forEach((card) => {
      const input = card.querySelector('input[type="radio"]');
      const sync = () => {
        $$(".dataset-card").forEach((c) => c.classList.remove("active"));
        if (input.checked) card.classList.add("active");
      };
      card.addEventListener("click", () => {
        input.checked = true;
        sync();
      });
      input.addEventListener("change", sync);
      sync();
    });
  }

  bindDatasetCards();

  function syncWorkFields() {
    const working = dolgozik.checked;
    dualis.disabled = !working;
    munkaorak.disabled = !working;

    if (!working) {
      dualis.checked = false;
      munkaorak.value = "0";
      munkaVesz.checked = false;
      munkaVesz.disabled = true;
      return;
    }

    if (dualis.checked) {
      munkaVesz.checked = false;
      munkaVesz.disabled = true;
      if (Number(jelenlet.value) < 0.85) jelenlet.value = "0.93";
      if (Number(munkaorak.value) < 16) munkaorak.value = "22";
    } else {
      munkaVesz.disabled = false;
      munkaVesz.checked = true;
      if (!Number(munkaorak.value)) munkaorak.value = "18";
    }
  }

  dolgozik.addEventListener("change", syncWorkFields);
  dualis.addEventListener("change", syncWorkFields);

  function showChart(chart) {
    activeFile = chart.file;
    chartTag.textContent = chart.group || "Ábra";
    chartTitle.textContent = chart.title;
    chartBlurb.textContent = chart.explain || chart.blurb;
    chartView.innerHTML = `<img src="/results/${encodeURIComponent(chart.file)}?t=${Date.now()}" alt="${chart.title}" />`;
  }

  function filteredCharts() {
    if (activeGroup === "Összes") return allCharts;
    return allCharts.filter((c) => c.group === activeGroup);
  }

  function renderFilters() {
    const groups = ["Összes", ...new Set(allCharts.map((c) => c.group).filter(Boolean))];
    chartFilters.innerHTML = "";
    groups.forEach((group) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "filter-btn" + (group === activeGroup ? " active" : "");
      btn.textContent = group;
      btn.addEventListener("click", () => {
        activeGroup = group;
        renderFilters();
        renderChartList();
      });
      chartFilters.appendChild(btn);
    });
  }

  function renderChartList() {
    const charts = filteredCharts();
    chartList.innerHTML = "";

    if (!allCharts.length) {
      chartList.innerHTML = `<button class="chart-item" disabled><strong>Még nincsenek ábrák</strong><small>Először futtasd az elemzést.</small></button>`;
      chartTag.textContent = "Ábra";
      chartTitle.textContent = "Válassz egy ábrát";
      chartBlurb.textContent = "Az elemzés után itt jelennek meg az ábrák és a magyarázatuk.";
      chartView.innerHTML = `<div class="placeholder">Futtasd az elemzést az ábrákhoz.</div>`;
      return;
    }

    if (!charts.length) {
      chartList.innerHTML = `<button class="chart-item" disabled><strong>Üres témakör</strong><small>Válassz másik szűrőt.</small></button>`;
      return;
    }

    let lastGroup = null;
    charts.forEach((chart, idx) => {
      if (chart.group && chart.group !== lastGroup && activeGroup === "Összes") {
        const label = document.createElement("div");
        label.className = "chart-group-label";
        label.textContent = chart.group;
        chartList.appendChild(label);
        lastGroup = chart.group;
      }

      const btn = document.createElement("button");
      btn.type = "button";
      const isActive = activeFile ? chart.file === activeFile : idx === 0;
      btn.className = "chart-item" + (isActive ? " active" : "");
      btn.innerHTML = `<strong>${chart.title}</strong><small>${chart.blurb || ""}</small>`;
      btn.addEventListener("click", () => {
        $$(".chart-item").forEach((el) => el.classList.remove("active"));
        btn.classList.add("active");
        showChart(chart);
      });
      chartList.appendChild(btn);
      if (isActive) showChart(chart);
    });

    if (!activeFile || !charts.some((c) => c.file === activeFile)) {
      showChart(charts[0]);
      const first = chartList.querySelector(".chart-item");
      if (first) first.classList.add("active");
    }
  }