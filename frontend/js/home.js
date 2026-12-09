document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const accEl = document.getElementById("metric-accuracy");
  const precEl = document.getElementById("metric-precision");
  const f1El = document.getElementById("metric-f1");
  const classesEl = document.getElementById("metric-classes");

  if (!accEl) {
    return;
  }

  try {
    const metrics = await window.SCA_API.request("/api/model-metrics");
    accEl.textContent = `${(metrics.accuracy * 100).toFixed(2)}%`;
    precEl.textContent = `${(metrics.precision_weighted * 100).toFixed(2)}%`;
    f1El.textContent = `${(metrics.f1_weighted * 100).toFixed(2)}%`;
    classesEl.textContent = String(metrics.num_classes || 22);
  } catch (err) {
    accEl.textContent = "--";
    precEl.textContent = "--";
    f1El.textContent = "--";
    classesEl.textContent = "22";
  }
});
