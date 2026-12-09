document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const form = document.getElementById("soil-form");
  const submitBtn = document.getElementById("predict-submit-btn");
  const loadSampleBtn = document.getElementById("load-sample-btn");
  const resetBtn = document.getElementById("reset-form-btn");
  const formAlert = document.getElementById("dashboard-alert");
  const guestBanner = document.getElementById("guest-banner");
  const downloadPdfBtn = document.getElementById("download-pdf-btn");
  const weatherForm = document.getElementById("weather-form");
  const weatherCityInput = document.getElementById("weather-city");
  const applyWeatherBtn = document.getElementById("apply-weather-btn");

  const fieldNames = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"];
  let inputChartInstance = null;
  let probChartInstance = null;
  let latestRecommendation = null;
  let latestWeather = null;

  function updateGuestBanner() {
    if (guestBanner) {
      guestBanner.classList.toggle("hidden", window.SCA_API.isAuthenticated());
    }
  }

  function showAlert(message, type) {
    formAlert.textContent = message;
    formAlert.className = `alert alert-${type}`;
    formAlert.classList.remove("hidden");
  }

  function clearAlert() {
    formAlert.classList.add("hidden");
  }

  function setFieldError(name, message) {
    const inputEl = document.getElementById(`input-${name}`);
    const errEl = document.getElementById(`error-${name}`);
    if (inputEl) {
      inputEl.classList.toggle("input-invalid", Boolean(message));
    }
    if (errEl) {
      errEl.textContent = message || "";
    }
  }

  function clearAllFieldErrors() {
    fieldNames.forEach((name) => setFieldError(name, ""));
  }

  function readAndValidateInputs() {
    clearAllFieldErrors();
    const limits = window.SCA_CONFIG.PREDICTION_LIMITS;
    const values = {};
    let hasError = false;

    fieldNames.forEach((name) => {
      const inputEl = document.getElementById(`input-${name}`);
      const raw = inputEl ? inputEl.value.trim() : "";
      const rule = limits[name];

      if (raw === "") {
        setFieldError(name, `${rule.label} is required.`);
        hasError = true;
        return;
      }

      const num = Number(raw);
      if (!Number.isFinite(num)) {
        setFieldError(name, `${rule.label} must be a valid number.`);
        hasError = true;
        return;
      }

      if (num < rule.min || num > rule.max) {
        setFieldError(name, `Must be between ${rule.min} and ${rule.max} ${rule.unit}.`);
        hasError = true;
        return;
      }

      values[name] = Number(num.toFixed(2));
    });

    return hasError ? null : values;
  }

  function renderNutrientBars(inputs) {
    const nPct = Math.min(100, Math.round((inputs.N / 200) * 100));
    const pPct = Math.min(100, Math.round((inputs.P / 200) * 100));
    const kPct = Math.min(100, Math.round((inputs.K / 250) * 100));
    const phPct = Math.min(100, Math.max(0, Math.round(((inputs.ph - 3.0) / 7.0) * 100)));

    document.getElementById("bar-n-val").textContent = `${inputs.N} kg/ha`;
    document.getElementById("bar-p-val").textContent = `${inputs.P} kg/ha`;
    document.getElementById("bar-k-val").textContent = `${inputs.K} kg/ha`;
    document.getElementById("bar-ph-val").textContent = `${inputs.ph}`;

    document.getElementById("bar-n-fill").style.width = `${nPct}%`;
    document.getElementById("bar-p-fill").style.width = `${pPct}%`;
    document.getElementById("bar-k-fill").style.width = `${kPct}%`;
    document.getElementById("bar-ph-fill").style.width = `${phPct}%`;
  }

  function renderInputChart(inputs) {
    const canvas = document.getElementById("inputs-chart");
    if (!canvas || typeof Chart === "undefined") {
      return;
    }
    if (inputChartInstance) {
      inputChartInstance.destroy();
    }

    inputChartInstance = new Chart(canvas, {
      type: "bar",
      data: {
        labels: [
          window.SCA_I18N.t("nitrogen_label", "N"),
          window.SCA_I18N.t("phosphorus_label", "P"),
          window.SCA_I18N.t("potassium_label", "K"),
          window.SCA_I18N.t("temperature_label", "Temp (°C)"),
          window.SCA_I18N.t("humidity_label", "Humidity (%)"),
          window.SCA_I18N.t("ph_label", "pH"),
          window.SCA_I18N.t("rainfall_label", "Rainfall (mm)")
        ],
        datasets: [
          {
            label: "Input Value",
            data: [
              inputs.N,
              inputs.P,
              inputs.K,
              inputs.temperature,
              inputs.humidity,
              inputs.ph,
              inputs.rainfall
            ],
            backgroundColor: [
              "#2d6a4f",
              "#40916c",
              "#52b788",
              "#d97706",
              "#0284c7",
              "#7c5e3c",
              "#1d4ed8"
            ],
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true }
        }
      }
    });
  }

  function renderProbChart(topPredictions) {
    const canvas = document.getElementById("probs-chart");
    if (!canvas || typeof Chart === "undefined") {
      return;
    }
    if (probChartInstance) {
      probChartInstance.destroy();
    }

    const labels = topPredictions.map((item) => window.SCA_I18N.tCrop(item.crop));
    const values = topPredictions.map((item) => item.confidence_percent);

    probChartInstance = new Chart(canvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: ["#1b4332", "#40916c", "#95d5b2"],
            borderWidth: 2,
            borderColor: "#ffffff"
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" }
        }
      }
    });
  }

  function renderLiveResult(data) {
    latestRecommendation = data;
    const sampleNotice = document.getElementById("sample-mode-notice");
    const liveBadge = document.getElementById("result-source-badge");
    const cropNameEl = document.getElementById("result-crop-name");
    const confEl = document.getElementById("result-confidence");
    const top3List = document.getElementById("top3-list");
    const cropInfoSection = document.getElementById("crop-info-card");
    const fertSection = document.getElementById("fertilizer-card");

    if (sampleNotice) {
      sampleNotice.classList.add("hidden");
    }
    if (liveBadge) {
      liveBadge.textContent = window.SCA_I18N.t("ml_badge", "ML Prediction");
      liveBadge.className = "badge badge-ml";
    }

    cropNameEl.textContent = window.SCA_I18N.tCrop(data.prediction.recommended_crop);
    confEl.textContent = `${data.prediction.confidence_percent}%`;

    top3List.innerHTML = data.prediction.top_predictions
      .map((item) => {
        const name = window.SCA_I18N.tCrop(item.crop);
        return `
          <div class="top3-item">
            <div class="top3-header">
              <span>#${item.rank} ${window.SCA_NAV.escapeHtml(name)}</span>
              <span>${item.confidence_percent}%</span>
            </div>
            <div class="progress-track">
              <div class="progress-fill" style="width: ${Math.min(100, item.confidence_percent)}%;"></div>
            </div>
          </div>
        `;
      })
      .join("");

    renderNutrientBars(data.inputs);
    renderInputChart(data.inputs);
    renderProbChart(data.prediction.top_predictions);

    if (data.crop_info) {
      cropInfoSection.classList.remove("hidden");
      document.getElementById("advisory-crop-title").textContent = window.SCA_I18N.tCrop(data.crop_info.crop);
      document.getElementById("advisory-desc").textContent = data.crop_info.description;
      document.getElementById("advisory-season").textContent = data.crop_info.growing_season;
      document.getElementById("advisory-duration").textContent = data.crop_info.estimated_duration;
      document.getElementById("advisory-suitability").textContent = data.crop_info.soil_suitability;
    }

    if (data.fertilizer_guidance && data.fertilizer_guidance.observations) {
      fertSection.classList.remove("hidden");
      const obsContainer = document.getElementById("fertilizer-observations");
      obsContainer.innerHTML = data.fertilizer_guidance.observations
        .map((obs) => {
          const translatedStatus = window.SCA_I18N.translateStatus(obs.status);
          return `
            <div class="top3-item">
              <div class="top3-header">
                <span>${window.SCA_NAV.escapeHtml(obs.nutrient)}</span>
                <span class="badge badge-advisory">${window.SCA_NAV.escapeHtml(translatedStatus)}</span>
              </div>
              <p style="font-size: 0.9rem; color: var(--slate-700);">${window.SCA_NAV.escapeHtml(obs.guidance)}</p>
            </div>
          `;
        })
        .join("");
    }

    if (downloadPdfBtn) {
      downloadPdfBtn.classList.remove("hidden");
      downloadPdfBtn.disabled = false;
    }
  }

  function renderInitialIllustrativePreview() {
    const sample = window.SCA_CONFIG.ILLUSTRATIVE_SAMPLE;
    const cropNameEl = document.getElementById("result-crop-name");
    const top3List = document.getElementById("top3-list");
    if (cropNameEl) {
      cropNameEl.textContent = window.SCA_I18N.tCrop("rice");
    }
    if (top3List) {
      top3List.innerHTML = `
        <div class="top3-item">
          <div class="top3-header"><span>#1 ${window.SCA_NAV.escapeHtml(window.SCA_I18N.tCrop("rice"))} (${window.SCA_I18N.t("sample_badge")})</span><span>--</span></div>
        </div>
      `;
    }
    renderNutrientBars(sample);
    renderInputChart(sample);
    renderProbChart([
      { crop: "rice", confidence_percent: 85 },
      { crop: "jute", confidence_percent: 10 },
      { crop: "maize", confidence_percent: 5 }
    ]);
  }

  async function applyUrlPresetIfPresent() {
    const params = new URLSearchParams(window.location.search);
    const presetCrop = (params.get("preset") || "").trim().toLowerCase();
    if (!presetCrop) {
      return;
    }
    try {
      const cropData = await window.SCA_API.request(`/api/crops/${encodeURIComponent(presetCrop)}`);
      const ranges = cropData.dataset_ranges;
      if (!ranges) {
        return;
      }
      const presetValues = {};
      fieldNames.forEach((name) => {
        if (ranges[name] && typeof ranges[name].mean === "number") {
          const val = Number(ranges[name].mean.toFixed(2));
          presetValues[name] = val;
          const el = document.getElementById(`input-${name}`);
          if (el) {
            el.value = val;
          }
        }
      });
      if (Object.keys(presetValues).length === 7) {
        renderNutrientBars(presetValues);
        renderInputChart(presetValues);
        showAlert(`Loaded typical dataset mean values for ${window.SCA_I18N.tCrop(presetCrop)}. Click "${window.SCA_I18N.t("predict_btn")}" to run ML prediction.`, "info");
      }
    } catch (err) {
    }
  }

  async function loadWeather(city) {
    const statusEl = document.getElementById("weather-status");
    const gridEl = document.getElementById("weather-forecast-grid");
    const summaryEl = document.getElementById("weather-current-summary");

    statusEl.textContent = "Loading weather...";
    statusEl.className = "input-hint";

    try {
      const data = await window.SCA_API.request(`/api/weather?city=${encodeURIComponent(city)}`);
      latestWeather = data;
      statusEl.textContent = `${data.city}${data.country ? ", " + data.country : ""} (${data.provider})`;
      summaryEl.innerHTML = `
        <div class="metric-chip-row">
          <div class="metric-chip">
            <span class="label">${window.SCA_I18N.t("temperature_label")}</span>
            <span class="value">${data.current.temperature_c} °C</span>
          </div>
          <div class="metric-chip">
            <span class="label">${window.SCA_I18N.t("humidity_label")}</span>
            <span class="value">${data.current.humidity_percent} %</span>
          </div>
          <div class="metric-chip">
            <span class="label">${window.SCA_I18N.t("rainfall_label")}</span>
            <span class="value">${data.current.rainfall_mm} mm</span>
          </div>
        </div>
      `;

      gridEl.innerHTML = data.forecast
        .map(
          (slot) => `
          <div class="weather-slot">
            <strong>${window.SCA_NAV.escapeHtml(slot.timestamp)}</strong>
            <div>${slot.temperature_c} °C</div>
            <div>${window.SCA_NAV.escapeHtml(slot.condition)}</div>
            <div class="input-hint">${slot.rainfall_mm} mm</div>
          </div>
        `
        )
        .join("");

      if (applyWeatherBtn) {
        applyWeatherBtn.classList.remove("hidden");
      }
    } catch (err) {
      statusEl.textContent = err.message;
      statusEl.className = "field-error";
      summaryEl.innerHTML = "";
      gridEl.innerHTML = "";
    }
  }

  if (loadSampleBtn) {
    loadSampleBtn.addEventListener("click", () => {
      const sample = window.SCA_CONFIG.ILLUSTRATIVE_SAMPLE;
      fieldNames.forEach((name) => {
        const el = document.getElementById(`input-${name}`);
        if (el) {
          el.value = sample[name];
        }
      });
      clearAllFieldErrors();
      clearAlert();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      form.reset();
      clearAllFieldErrors();
      clearAlert();
    });
  }

  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearAlert();

      const values = readAndValidateInputs();
      if (!values) {
        showAlert("Please fix the highlighted soil/weather input fields.", "danger");
        return;
      }

      if (!window.SCA_API.isAuthenticated()) {
        showAlert(window.SCA_I18N.t("auth_banner_guest"), "warning");
        return;
      }

      submitBtn.disabled = true;
      const prevLabel = submitBtn.textContent;
      submitBtn.innerHTML = `<span class="spinner"></span> ${window.SCA_I18N.t("predicting_btn", "Analyzing...")}`;

      try {
        const responseData = await window.SCA_API.request("/api/predict", {
          method: "POST",
          body: JSON.stringify(values)
        });
        renderLiveResult(responseData);
        showAlert("ML crop recommendation generated and saved to your MySQL history.", "success");
      } catch (err) {
        if (err.details) {
          Object.entries(err.details).forEach(([field, msg]) => setFieldError(field, msg));
        }
        showAlert(err.message, "danger");
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = prevLabel;
      }
    });
  }

  if (downloadPdfBtn) {
    downloadPdfBtn.addEventListener("click", async () => {
      if (!latestRecommendation || !latestRecommendation.recommendation_id) {
        return;
      }
      downloadPdfBtn.disabled = true;
      try {
        const recId = latestRecommendation.recommendation_id;
        const crop = latestRecommendation.prediction.recommended_crop;
        await window.SCA_API.downloadPdf(
          `/api/reports/pdf/${recId}`,
          { method: "GET" },
          `smart-crop-report-${recId}-${crop}.pdf`
        );
      } catch (err) {
        showAlert(err.message, "danger");
      } finally {
        downloadPdfBtn.disabled = false;
      }
    });
  }

  if (weatherForm) {
    weatherForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const city = weatherCityInput.value.trim();
      if (city) {
        loadWeather(city);
      }
    });
  }

  if (applyWeatherBtn) {
    applyWeatherBtn.addEventListener("click", () => {
      if (!latestWeather || !latestWeather.current) {
        return;
      }
      document.getElementById("input-temperature").value = latestWeather.current.temperature_c;
      document.getElementById("input-humidity").value = Math.max(5, latestWeather.current.humidity_percent);
      if (latestWeather.current.rainfall_mm > 0) {
        document.getElementById("input-rainfall").value = latestWeather.current.rainfall_mm;
      }
      clearAllFieldErrors();
    });
  }

  window.addEventListener("sca:languageChanged", () => {
    if (latestRecommendation) {
      renderLiveResult(latestRecommendation);
    } else {
      renderInitialIllustrativePreview();
    }
  });

  updateGuestBanner();
  renderInitialIllustrativePreview();
  await applyUrlPresetIfPresent();

  const user = window.SCA_API.getUser();
  const defaultCity = (user && user.location) || "Bengaluru";
  if (weatherCityInput) {
    weatherCityInput.value = defaultCity;
  }
  loadWeather(defaultCity);
});
