(function () {
  const STORAGE_KEY = "sca_lang";
  const cache = {};
  let currentLang = localStorage.getItem(STORAGE_KEY) || "en";
  if (currentLang !== "en" && currentLang !== "kn") {
    currentLang = "en";
  }

  async function loadLanguage(lang) {
    if (cache[lang]) {
      return cache[lang];
    }
    const response = await fetch(`translations/${lang}.json`);
    if (!response.ok) {
      throw new Error(`Failed to load translation file for ${lang}`);
    }
    const data = await response.json();
    cache[lang] = data;
    return data;
  }

  function getNested(obj, path) {
    return path.split(".").reduce((acc, part) => (acc && acc[part] !== undefined ? acc[part] : undefined), obj);
  }

  function t(key, fallback) {
    const dict = cache[currentLang] || cache.en || {};
    const val = getNested(dict, key);
    if (val !== undefined) {
      return val;
    }
    const enVal = getNested(cache.en || {}, key);
    if (enVal !== undefined) {
      return enVal;
    }
    return fallback !== undefined ? fallback : key;
  }

  function tCrop(cropKey) {
    if (!cropKey) {
      return "";
    }
    const normalized = String(cropKey).trim().toLowerCase();
    const translated = t(`crops.${normalized}`, "");
    if (translated) {
      return translated;
    }
    return normalized.charAt(0).toUpperCase() + normalized.slice(1);
  }

  function translateStatus(statusText) {
    const map = {
      "Low": "status_low",
      "High": "status_high",
      "Moderate / Adequate": "status_moderate",
      "Acidic": "status_acidic",
      "Alkaline": "status_alkaline",
      "Neutral / Optimal": "status_neutral"
    };
    const key = map[statusText];
    return key ? t(key, statusText) : statusText;
  }

  function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      const text = t(key);
      if (text && text !== key) {
        el.textContent = text;
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      const text = t(key);
      if (text && text !== key) {
        el.setAttribute("placeholder", text);
      }
    });

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-lang") === currentLang);
    });

    document.documentElement.setAttribute("lang", currentLang);
  }

  async function setLanguage(lang, syncServer) {
    const nextLang = lang === "kn" ? "kn" : "en";
    currentLang = nextLang;
    localStorage.setItem(STORAGE_KEY, nextLang);
    await loadLanguage("en");
    await loadLanguage(nextLang);
    applyTranslations();

    if (syncServer && window.SCA_API && window.SCA_API.isAuthenticated()) {
      try {
        const res = await window.SCA_API.request("/api/auth/language", {
          method: "PATCH",
          body: JSON.stringify({ preferred_language: nextLang })
        });
        if (res && res.user) {
          window.SCA_API.setUser(res.user);
        }
      } catch (err) {
      }
    }

    window.dispatchEvent(new CustomEvent("sca:languageChanged", { detail: { lang: nextLang } }));
  }

  async function init() {
    await loadLanguage("en");
    if (currentLang !== "en") {
      await loadLanguage(currentLang);
    }
    applyTranslations();
  }

  window.SCA_I18N = {
    init,
    setLanguage,
    getLanguage: () => currentLang,
    t,
    tCrop,
    translateStatus,
    applyTranslations
  };
})();
