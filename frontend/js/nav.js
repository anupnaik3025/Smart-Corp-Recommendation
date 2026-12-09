(function () {
  function getCurrentPage() {
    const file = window.location.pathname.split("/").pop();
    return file || "index.html";
  }

  function renderNavbar() {
    const container = document.getElementById("app-navbar");
    if (!container) {
      return;
    }

    const currentPage = getCurrentPage();
    const user = window.SCA_API.getUser();
    const isAdmin = user && user.role === "admin";
    const isAuthed = window.SCA_API.isAuthenticated() && user;

    const navItems = [
      { href: "index.html", key: "nav_home" },
      { href: "dashboard.html", key: "nav_dashboard" },
      { href: "recommend.html", key: "nav_recommend" },
      { href: "history.html", key: "nav_history" },
      { href: "about.html", key: "nav_about" },
      { href: "contact.html", key: "nav_contact" }
    ];

    if (isAdmin) {
      navItems.splice(4, 0, { href: "admin.html", key: "nav_admin" });
    }

    const linksHtml = navItems
      .map((item) => {
        const activeClass = currentPage === item.href ? "active" : "";
        return `<a class="nav-link ${activeClass}" href="${item.href}" data-i18n="${item.key}"></a>`;
      })
      .join("");

    const authActionHtml = isAuthed
      ? `<span class="user-pill">${escapeHtml(user.full_name)}</span>
         <button type="button" class="btn btn-outline btn-sm" id="logout-btn" data-i18n="nav_logout"></button>`
      : `<a class="btn btn-primary btn-sm" href="login.html" data-i18n="nav_login"></a>`;

    container.className = "navbar";
    container.innerHTML = `
      <div class="container navbar-inner">
        <a class="brand" href="index.html">
          <span class="brand-icon" aria-hidden="true">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path>
              <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path>
            </svg>
          </span>
          <span data-i18n="brand_name">Smart Crop Advisor</span>
        </a>
        <button type="button" class="nav-toggle" id="nav-toggle-btn" aria-label="Toggle Menu">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
        </button>
        <nav class="nav-links" id="nav-links-menu">${linksHtml}</nav>
        <div class="nav-actions">
          <div class="lang-toggle" role="group" aria-label="Language Switcher">
            <button type="button" class="lang-btn" data-lang="en">EN</button>
            <button type="button" class="lang-btn" data-lang="kn">ಕನ್ನಡ</button>
          </div>
          ${authActionHtml}
        </div>
      </div>
    `;

    const toggleBtn = document.getElementById("nav-toggle-btn");
    const menuEl = document.getElementById("nav-links-menu");
    if (toggleBtn && menuEl) {
      toggleBtn.addEventListener("click", () => {
        menuEl.classList.toggle("open");
      });
    }

    container.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        window.SCA_I18N.setLanguage(btn.getAttribute("data-lang"), true);
      });
    });

    const logoutBtn = document.getElementById("logout-btn");
    if (logoutBtn) {
      logoutBtn.addEventListener("click", () => {
        window.SCA_API.clearSession();
        window.location.href = "login.html";
      });
    }
  }

  function renderFooter() {
    const footer = document.getElementById("app-footer");
    if (!footer) {
      return;
    }
    footer.className = "footer";
    footer.innerHTML = `
      <div class="container footer-inner">
        <div>
          <strong data-i18n="brand_name">Smart Crop Advisor</strong> — <span data-i18n="footer_tagline"></span>
        </div>
        <div data-i18n="footer_disclaimer"></div>
      </div>
    `;
  }

  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  async function initLayout() {
    renderNavbar();
    renderFooter();
    await window.SCA_I18N.init();
  }

  window.SCA_NAV = {
    initLayout,
    renderNavbar,
    escapeHtml
  };
})();
