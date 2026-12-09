document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const authPrompt = document.getElementById("history-auth-prompt");
  const historyCard = document.getElementById("history-card");
  const tableBody = document.getElementById("history-table-body");
  const emptyBox = document.getElementById("history-empty");
  const filterInput = document.getElementById("history-filter");
  const alertBox = document.getElementById("history-alert");
  const modal = document.getElementById("detail-modal");
  const modalBody = document.getElementById("detail-modal-body");
  const modalCloseBtn = document.getElementById("detail-modal-close");

  let historyItems = [];

  function showAlert(message, type) {
    alertBox.textContent = message;
    alertBox.className = `alert alert-${type}`;
    alertBox.classList.remove("hidden");
  }

  if (!window.SCA_API.isAuthenticated()) {
    authPrompt.classList.remove("hidden");
    historyCard.classList.add("hidden");
    return;
  }

  authPrompt.classList.add("hidden");
  historyCard.classList.remove("hidden");

  function renderTable() {
    const query = (filterInput.value || "").trim().toLowerCase();
    const rows = historyItems.filter((item) => {
      const translated = window.SCA_I18N.tCrop(item.predicted_crop).toLowerCase();
      return !query || item.predicted_crop.toLowerCase().includes(query) || translated.includes(query);
    });

    if (!rows.length) {
      tableBody.innerHTML = "";
      emptyBox.classList.remove("hidden");
      return;
    }

    emptyBox.classList.add("hidden");
    tableBody.innerHTML = rows
      .map((item) => {
        const cropName = window.SCA_I18N.tCrop(item.predicted_crop);
        const dateLabel = new Date(item.created_at).toLocaleString();
        return `
          <tr>
            <td>${window.SCA_NAV.escapeHtml(dateLabel)}</td>
            <td>
              <span class="badge badge-ml">${window.SCA_NAV.escapeHtml(cropName)}</span>
            </td>
            <td><strong>${item.confidence_percent}%</strong></td>
            <td>${item.N} / ${item.P} / ${item.K}</td>
            <td>${item.temperature}°C / ${item.humidity}% / ${item.rainfall}mm</td>
            <td>${item.ph}</td>
            <td>
              <button type="button" class="btn btn-outline btn-sm action-view" data-id="${item.id}">${window.SCA_I18N.t("view_btn")}</button>
              <button type="button" class="btn btn-secondary btn-sm action-pdf" data-id="${item.id}" data-crop="${window.SCA_NAV.escapeHtml(item.predicted_crop)}">${window.SCA_I18N.t("pdf_btn")}</button>
              <button type="button" class="btn btn-danger btn-sm action-delete" data-id="${item.id}">${window.SCA_I18N.t("delete_btn")}</button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  async function loadHistory() {
    try {
      const data = await window.SCA_API.request("/api/history?limit=100");
      historyItems = data.items || [];
      renderTable();
    } catch (err) {
      showAlert(err.message, "danger");
    }
  }

  tableBody.addEventListener("click", async (event) => {
    const viewBtn = event.target.closest(".action-view");
    const pdfBtn = event.target.closest(".action-pdf");
    const delBtn = event.target.closest(".action-delete");

    if (viewBtn) {
      const recId = viewBtn.getAttribute("data-id");
      try {
        const detail = await window.SCA_API.request(`/api/history/${recId}`);
        const rec = detail.record;
        const info = detail.crop_info;
        const topHtml = (rec.top_predictions || [])
          .map(
            (p) =>
              `<div class="top3-item"><div class="top3-header"><span>#${p.rank} ${window.SCA_NAV.escapeHtml(
                window.SCA_I18N.tCrop(p.crop)
              )}</span><span>${p.confidence_percent}%</span></div></div>`
          )
          .join("");

        modalBody.innerHTML = `
          <div style="margin-bottom: 1rem;">
            <span class="badge badge-ml">${window.SCA_I18N.t("ml_badge")}</span>
            <h2 class="result-crop-name">${window.SCA_NAV.escapeHtml(window.SCA_I18N.tCrop(rec.predicted_crop))} (${rec.confidence_percent}%)</h2>
            <p class="input-hint">${new Date(rec.created_at).toLocaleString()}</p>
          </div>
          <div class="top3-list" style="margin-bottom: 1rem;">${topHtml}</div>
          ${
            info
              ? `<div class="card card-earth" style="margin-bottom: 1rem;">
                  <span class="badge badge-advisory">${window.SCA_I18N.t("advisory_badge")}</span>
                  <p style="margin-top: 0.5rem;">${window.SCA_NAV.escapeHtml(info.description)}</p>
                  <p style="margin-top: 0.35rem;"><strong>${window.SCA_I18N.t("season_label")}:</strong> ${window.SCA_NAV.escapeHtml(info.growing_season)}</p>
                  <p><strong>${window.SCA_I18N.t("duration_label")}:</strong> ${window.SCA_NAV.escapeHtml(info.estimated_duration)}</p>
                  <p><strong>${window.SCA_I18N.t("suitability_label")}:</strong> ${window.SCA_NAV.escapeHtml(info.soil_suitability)}</p>
                </div>`
              : ""
          }
          <div class="alert alert-warning" style="margin-bottom: 0;">
            ${window.SCA_NAV.escapeHtml(detail.fertilizer_guidance.disclaimer)}
          </div>
        `;
        modal.classList.add("open");
      } catch (err) {
        showAlert(err.message, "danger");
      }
      return;
    }

    if (pdfBtn) {
      const recId = pdfBtn.getAttribute("data-id");
      const crop = pdfBtn.getAttribute("data-crop");
      pdfBtn.disabled = true;
      try {
        await window.SCA_API.downloadPdf(
          `/api/reports/pdf/${recId}`,
          { method: "GET" },
          `smart-crop-report-${recId}-${crop}.pdf`
        );
      } catch (err) {
        showAlert(err.message, "danger");
      } finally {
        pdfBtn.disabled = false;
      }
      return;
    }

    if (delBtn) {
      const recId = delBtn.getAttribute("data-id");
      try {
        await window.SCA_API.request(`/api/history/${recId}`, { method: "DELETE" });
        historyItems = historyItems.filter((item) => String(item.id) !== String(recId));
        renderTable();
      } catch (err) {
        showAlert(err.message, "danger");
      }
    }
  });

  if (modalCloseBtn) {
    modalCloseBtn.addEventListener("click", () => modal.classList.remove("open"));
  }
  if (modal) {
    modal.addEventListener("click", (event) => {
      if (event.target === modal) {
        modal.classList.remove("open");
      }
    });
  }

  filterInput.addEventListener("input", renderTable);
  window.addEventListener("sca:languageChanged", renderTable);
  loadHistory();
});
