(function () {
  const TOKEN_KEY = "sca_token";
  const USER_KEY = "sca_user";

  function getToken() {
    return localStorage.getItem(TOKEN_KEY) || "";
  }

  function getUser() {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) {
      return null;
    }
    try {
      return JSON.parse(raw);
    } catch (err) {
      return null;
    }
  }

  function setSession(token, user) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  }

  function setUser(user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }

  function isAuthenticated() {
    return Boolean(getToken());
  }

  async function request(path, options) {
    const opts = Object.assign({}, options || {});
    const headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
    opts.headers = headers;

    const url = `${window.SCA_CONFIG.API_BASE_URL}${path}`;
    const response = await fetch(url, opts);

    let data = null;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      data = await response.json();
    }

    if (!response.ok) {
      if (response.status === 401 && path !== "/api/auth/login") {
        clearSession();
      }
      const err = new Error((data && data.error) || `Request failed (${response.status})`);
      err.status = response.status;
      err.details = data && data.details ? data.details : null;
      throw err;
    }

    return data;
  }

  async function downloadPdf(path, options, filename) {
    const opts = Object.assign({}, options || {});
    const headers = Object.assign({}, opts.headers || {});
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
    if (opts.body && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    opts.headers = headers;

    const url = `${window.SCA_CONFIG.API_BASE_URL}${path}`;
    const response = await fetch(url, opts);
    if (!response.ok) {
      let msg = `Failed to download PDF (${response.status})`;
      try {
        const errData = await response.json();
        if (errData && errData.error) {
          msg = errData.error;
        }
      } catch (e) {
      }
      throw new Error(msg);
    }

    const blob = await response.blob();
    const blobUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = blobUrl;
    link.download = filename || "smart-crop-report.pdf";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(blobUrl), 1000);
  }

  window.SCA_API = {
    getToken,
    getUser,
    setSession,
    setUser,
    clearSession,
    isAuthenticated,
    request,
    downloadPdf
  };
})();
