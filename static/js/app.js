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

   function renderCharts(charts) {
    allCharts = charts || [];
    if (!allCharts.some((c) => c.group === activeGroup) && activeGroup !== "Összes") {
      activeGroup = "Összes";
    }
    renderFilters();
    renderChartList();
  }

  function renderStats(summary) {
    if (!summary) {
      statsEl.hidden = true;
      return;
    }
    const bestReg = summary.best_regression || {};
    const bestClf = summary.best_classification || {};
    const work = summary.work_dual_summary || {};
    const dual = work.dualis || {};
    const nonDual = work.dolgozik_nem_dualis || {};

    statsEl.hidden = false;
    statsEl.innerHTML = `
      <div class="stat"><span class="label">Hallgatók</span><span class="value">${summary.n_students ?? "–"}</span></div>
      <div class="stat"><span class="label">Átlag-modell</span><span class="value">${bestReg.name_hu || bestReg.name || "–"}</span></div>
      <div class="stat"><span class="label">Magyarázóerő</span><span class="value">${bestReg.r2 != null ? Number(bestReg.r2).toFixed(2) : "–"}</span></div>
      <div class="stat"><span class="label">Bukás-modell F1</span><span class="value">${bestClf.f1 != null ? Number(bestClf.f1).toFixed(2) : "–"}</span></div>
      <div class="stat"><span class="label">Duális átlag</span><span class="value">${dual.atlag_mean != null ? Number(dual.atlag_mean).toFixed(2) : "–"}</span></div>
      <div class="stat"><span class="label">Nem duális dolgozó</span><span class="value">${nonDual.atlag_mean != null ? Number(nonDual.atlag_mean).toFixed(2) : "–"}</span></div>
    `;
  }

  function renderLogs(lines) {
    logIntro.textContent = "Az elemzés lefutott. Röviden, lépésről lépésre:";
    logEl.innerHTML = "";
    (lines || []).forEach((line) => {
      const li = document.createElement("li");
      li.textContent = line;
      logEl.appendChild(li);
    });
  }

  async function refreshStatus() {
    const res = await fetch("/api/status");
    const data = await res.json();
    renderCharts(data.charts || []);
    renderStats(data.summary);
  }

  $("#run-analysis").addEventListener("click", async () => {
    const btn = $("#run-analysis");
    btn.disabled = true;
    logIntro.textContent = "Az elemzés fut… ez eltarthat fél percig.";
    logEl.innerHTML = "<li>Modellek tanítása és ábrák készítése folyamatban.</li>";
    toast("Elemzés indult");

    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ dataset_id: selectedDatasetId() }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Ismeretlen hiba");

      renderLogs(data.logs || []);
      renderCharts(data.charts || []);
      renderStats(data.summary);
      toast("Elemzés kész");
      switchPanel("charts");
    } catch (err) {
      logIntro.textContent = "Valami nem sikerült.";
      logEl.innerHTML = `<li>${err.message || err}</li>`;
      toast("Hiba az elemzésben");
    } finally {
      btn.disabled = false;
    }
  });

  function setExample({ work, dual }) {
    $("#szak").value = "Informatika";
    $("#evfolyam").value = "2";
    $("#elozo_atlag").value = "3.20";
    $("#alvas_orak").value = "6.5";
    $("#extra_tevekenyseg").value = "1";
    $("#hazi_keszites_arany").value = "0.65";

    dolgozik.checked = work;
    syncWorkFields();
    dualis.checked = dual;
    syncWorkFields();

    if (work && dual) {
      $("#tanulasi_orak_hetente").value = "12";
      jelenlet.value = "0.94";
      munkaorak.value = "22";
    } else if (work) {
      $("#tanulasi_orak_hetente").value = "8";
      jelenlet.value = "0.55";
      munkaorak.value = "20";
      munkaVesz.checked = true;
    } else {
      $("#tanulasi_orak_hetente").value = "15";
      jelenlet.value = "0.75";
    }
  }

  $("#example-work").addEventListener("click", () => setExample({ work: true, dual: false }));
  $("#example-dual").addEventListener("click", () => setExample({ work: true, dual: true }));

  $("#run-predict").addEventListener("click", async () => {
    const payload = {
      szak: $("#szak").value,
      evfolyam: Number($("#evfolyam").value),
      tanulasi_orak_hetente: Number($("#tanulasi_orak_hetente").value),
      jelenleti_arany: Number($("#jelenleti_arany").value),
      elozo_atlag: Number($("#elozo_atlag").value),
      alvas_orak: Number($("#alvas_orak").value),
      extra_tevekenyseg: Number($("#extra_tevekenyseg").value),
      hazi_keszites_arany: Number($("#hazi_keszites_arany").value),
      dolgozik: dolgozik.checked ? 1 : 0,
      dualis: dualis.checked ? 1 : 0,
      munkaorak_hetente: Number(munkaorak.value || 0),
      munka_vesz_ido_tanulastol: munkaVesz.checked ? 1 : 0,
    };

     try {
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Előrejelzés sikertelen");

      const p = data.prediction;
      const riskClass = p.bukas_veszely ? "danger" : "ok";
      const uv = p.used_values || {};
      resultEl.className = "result visible";
      resultEl.innerHTML = `
        <h3>Eredmény</h3>
        <div class="result-metrics">
          <div class="metric"><span>Előrejelzett átlag</span><strong>${p.predicted_atlag}</strong></div>
          <div class="metric ${riskClass}"><span>Bukásveszély</span><strong>${p.bukas_veszely ? "IGEN" : "nem"}</strong></div>
          <div class="metric"><span>Bukás valószínűség</span><strong>${p.bukas_valoszinuseg ?? "–"}</strong></div>
          <div class="metric"><span>Becsült stressz</span><strong>${p.stressz_szint ?? "–"}/10</strong></div>
        </div>
        <p class="hint" style="margin-top:0">
          ${uv.dualis ? "Duális hallgató, kötelező előadás." : uv.dolgozik ? "Dolgozik, nem duális." : "Nem dolgozik."}
          ${uv.munka_vesz_ido_tanulastol ? " A munka elveszi a tanulási időt." : ""}
        </p>
        <ul class="notes">${(p.notes || []).map((n) => `<li>${n}</li>`).join("")}</ul>
      `;
      toast("Előrejelzés kész");
    } catch (err) {
      resultEl.className = "result visible";
      resultEl.innerHTML = `<h3>Hiba</h3><p class="hint">${err.message || err}</p>`;
      toast("Hiba az előrejelzésnél");
    }
  });

  syncWorkFields();
  refreshStatus().catch(() => {
    toast("Státusz nem elérhető");
  });
})();
