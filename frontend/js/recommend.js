document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const cropsGrid = document.getElementById("crops-directory-grid");
  const searchInput = document.getElementById("crop-search");
  const categorySelect = document.getElementById("crop-category-filter");
  const statusAlert = document.getElementById("crops-alert");

  let allCrops = [];

  function renderCrops() {
    const query = (searchInput.value || "").trim().toLowerCase();
    const category = categorySelect.value;

    const filtered = allCrops.filter((crop) => {
      const translatedName = window.SCA_I18N.tCrop(crop.crop).toLowerCase();
      const matchesCategory = category === "all" || crop.category === category;
      const matchesQuery =
        !query ||
        crop.crop.toLowerCase().includes(query) ||
        crop.display_name.toLowerCase().includes(query) ||
        translatedName.includes(query) ||
        crop.growing_season.toLowerCase().includes(query) ||
        crop.description.toLowerCase().includes(query);
      return matchesCategory && matchesQuery;
    });

    if (!filtered.length) {
      cropsGrid.innerHTML = `<div class="card"><p>No crops match your filter.</p></div>`;
      return;
    }

    cropsGrid.innerHTML = filtered
      .map((crop) => {
        const displayName = window.SCA_I18N.tCrop(crop.crop);
        const ranges = crop.dataset_ranges || {};
        const rangeSummary = ranges.ph
          ? `N: ${ranges.N.min}-${ranges.N.max}, P: ${ranges.P.min}-${ranges.P.max}, K: ${ranges.K.min}-${ranges.K.max}, pH: ${ranges.ph.min}-${ranges.ph.max}`
          : "";
        return `
          <article class="card">
            <div class="card-header">
              <h3 class="card-title">${window.SCA_NAV.escapeHtml(displayName)}</h3>
              <span class="badge badge-advisory">${window.SCA_NAV.escapeHtml(crop.category)}</span>
            </div>
            <p style="font-size: 0.92rem; color: var(--slate-700); margin-bottom: 0.75rem;">
              ${window.SCA_NAV.escapeHtml(crop.description)}
            </p>
            <div style="font-size: 0.88rem; display: flex; flex-direction: column; gap: 0.4rem;">
              <div><strong>${window.SCA_I18N.t("season_label")}:</strong> ${window.SCA_NAV.escapeHtml(crop.growing_season)}</div>
              <div><strong>${window.SCA_I18N.t("duration_label")}:</strong> ${window.SCA_NAV.escapeHtml(crop.estimated_duration)}</div>
              <div><strong>${window.SCA_I18N.t("suitability_label")}:</strong> ${window.SCA_NAV.escapeHtml(crop.soil_suitability)}</div>
              ${rangeSummary ? `<div class="input-hint" style="margin-top: 0.35rem;">${window.SCA_I18N.t("dataset_range_label", "Dataset range")}: ${window.SCA_NAV.escapeHtml(rangeSummary)}</div>` : ""}
            </div>
            <div style="margin-top: 1rem;">
              <a class="btn btn-outline btn-sm" href="dashboard.html?preset=${encodeURIComponent(crop.crop)}">${window.SCA_I18N.t("simulate_btn")}</a>
            </div>
          </article>
        `;
      })
      .join("");
  }

  try {
    const data = await window.SCA_API.request("/api/crops");
    allCrops = data.crops || [];
    const categories = Array.from(new Set(allCrops.map((c) => c.category))).sort();
    categories.forEach((cat) => {
      const opt = document.createElement("option");
      opt.value = cat;
      opt.textContent = cat;
      categorySelect.appendChild(opt);
    });
    renderCrops();
  } catch (err) {
    statusAlert.textContent = err.message;
    statusAlert.classList.remove("hidden");
  }

  searchInput.addEventListener("input", renderCrops);
  categorySelect.addEventListener("change", renderCrops);
  window.addEventListener("sca:languageChanged", renderCrops);
});
