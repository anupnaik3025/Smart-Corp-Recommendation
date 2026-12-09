document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  if (window.SCA_API.isAuthenticated()) {
    const existingUser = window.SCA_API.getUser();
    window.location.href = existingUser && existingUser.role === "admin" ? "admin.html" : "dashboard.html";
    return;
  }

  const loginTab = document.getElementById("tab-login");
  const registerTab = document.getElementById("tab-register");
  const loginForm = document.getElementById("login-form");
  const registerForm = document.getElementById("register-form");
  const alertBox = document.getElementById("auth-alert");

  function showAlert(message, type) {
    alertBox.textContent = message;
    alertBox.className = `alert alert-${type}`;
    alertBox.classList.remove("hidden");
  }

  function clearAlert() {
    alertBox.classList.add("hidden");
  }

  function switchTab(mode) {
    clearAlert();
    const isLogin = mode === "login";
    loginTab.classList.toggle("active", isLogin);
    registerTab.classList.toggle("active", !isLogin);
    loginForm.classList.toggle("hidden", !isLogin);
    registerForm.classList.toggle("hidden", isLogin);
  }

  loginTab.addEventListener("click", () => switchTab("login"));
  registerTab.addEventListener("click", () => switchTab("register"));

  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearAlert();

    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;
    const submitBtn = document.getElementById("login-submit-btn");

    if (!email || !password) {
      showAlert("Please enter both email and password.", "danger");
      return;
    }

    submitBtn.disabled = true;
    const originalText = submitBtn.textContent;
    submitBtn.innerHTML = `<span class="spinner"></span> ${originalText}`;

    try {
      const data = await window.SCA_API.request("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password })
      });
      window.SCA_API.setSession(data.token, data.user);
      if (data.user.preferred_language) {
        await window.SCA_I18N.setLanguage(data.user.preferred_language, false);
      }
      window.location.href = data.user.role === "admin" ? "admin.html" : "dashboard.html";
    } catch (err) {
      showAlert(err.message, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  });

  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearAlert();

    const full_name = document.getElementById("reg-name").value.trim();
    const email = document.getElementById("reg-email").value.trim();
    const password = document.getElementById("reg-password").value;
    const location = document.getElementById("reg-location").value.trim();
    const preferred_language = document.getElementById("reg-language").value;
    const submitBtn = document.getElementById("register-submit-btn");

    if (full_name.length < 2) {
      showAlert("Full name must be at least 2 characters.", "danger");
      return;
    }
    if (password.length < 6) {
      showAlert("Password must be at least 6 characters.", "danger");
      return;
    }

    submitBtn.disabled = true;
    const originalText = submitBtn.textContent;
    submitBtn.innerHTML = `<span class="spinner"></span> ${originalText}`;

    try {
      const data = await window.SCA_API.request("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name,
          email,
          password,
          location,
          preferred_language
        })
      });
      window.SCA_API.setSession(data.token, data.user);
      await window.SCA_I18N.setLanguage(preferred_language, false);
      window.location.href = "dashboard.html";
    } catch (err) {
      const detailMsg = err.details ? Object.values(err.details).join(" ") : err.message;
      showAlert(detailMsg, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  });
});
