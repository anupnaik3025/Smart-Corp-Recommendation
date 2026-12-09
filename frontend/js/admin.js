document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const deniedCard = document.getElementById("admin-denied-card");
  const contentBox = document.getElementById("admin-content");
  const totalUsersEl = document.getElementById("admin-total-users");
  const totalRecsEl = document.getElementById("admin-total-recs");
  const topCropsList = document.getElementById("admin-top-crops-list");
  const recentBody = document.getElementById("admin-recent-body");

  let adminData = null;
  let adminChart = null;

  const user = window.SCA_API.getUser();
  if (!window.SCA_API.isAuthenticated() || !user || user.role !== "admin") {
    deniedCard.classList.remove("hidden");
    contentBox.classList.add("hidden");
    return;
  }

  deniedCard.classList.add("hidden");
  contentBox.classList.remove("hidden");

  function renderAdminView() {
    if (!adminData) {
      return;
    }

    totalUsersEl.textContent = String(adminData.total_users);
    totalRecsEl.textContent = String(adminData.total_recommendations);

    const crops = adminData.most_recommended_crops || [];
    if (!crops.length) {
      topCropsList.innerHTML = `<p class="input-hint">No recommendation records yet.</p>`;
    } else {
      topCropsList.innerHTML = crops
        .map(
          (item) => `
          <div class="top3-item">
            <div class="top3-header">
              <span>${window.SCA_NAV.escapeHtml(window.SCA_I18N.tCrop(item.crop))}</span>
              <span>${item.count} (${item.avg_confidence_percent}% avg)</span>
            </div>
          </div>
        `
        )
        .join("");
    }

    const canvas = document.getElementById("admin-crops-chart");
    if (canvas && typeof Chart !== "undefined") {
      if (adminChart) {
        adminChart.destroy();
      }
      adminChart = new Chart(canvas, {
        type: "bar",
        data: {
          labels: crops.map((c) => window.SCA_I18N.tCrop(c.crop)),
          datasets: [
            {
              label: "Recommendations",
              data: crops.map((c) => c.count),
              backgroundColor: "#2d6a4f",
              borderRadius: 6
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
        }
      });
    }

    const activity = adminData.recent_activity || [];
    recentBody.innerHTML = activity
      .map(
        (row) => `
        <tr>
          <td>${window.SCA_NAV.escapeHtml(row.user_name)}<br><span class="input-hint">${window.SCA_NAV.escapeHtml(row.user_email)}</span></td>
          <td>${window.SCA_NAV.escapeHtml(row.location || "-")}</td>
          <td><span class="badge badge-ml">${window.SCA_NAV.escapeHtml(window.SCA_I18N.tCrop(row.predicted_crop))}</span></td>
          <td>${row.confidence_percent}%</td>
          <td>${row.ph}</td>
          <td>${row.rainfall} mm</td>
          <td>${new Date(row.created_at).toLocaleString()}</td>
        </tr>
      `
      )
      .join("");
  }

  try {
    adminData = await window.SCA_API.request("/api/admin/stats");
    renderAdminView();
  } catch (err) {
    deniedCard.classList.remove("hidden");
    contentBox.classList.add("hidden");
  }

  window.addEventListener("sca:languageChanged", renderAdminView);
});
