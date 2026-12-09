document.addEventListener("DOMContentLoaded", async () => {
  await window.SCA_NAV.initLayout();

  const form = document.getElementById("contact-form");
  const alertBox = document.getElementById("contact-alert");
  const submitBtn = document.getElementById("contact-submit-btn");

  function showAlert(message, type) {
    alertBox.textContent = message;
    alertBox.className = `alert alert-${type}`;
    alertBox.classList.remove("hidden");
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    alertBox.classList.add("hidden");

    const name = document.getElementById("contact-name").value.trim();
    const email = document.getElementById("contact-email").value.trim();
    const subject = document.getElementById("contact-subject").value.trim();
    const message = document.getElementById("contact-message").value.trim();

    if (name.length < 2 || !email || subject.length < 3 || message.length < 10) {
      showAlert("Please complete all fields (message must be at least 10 characters).", "danger");
      return;
    }

    submitBtn.disabled = true;
    const prevText = submitBtn.textContent;
    submitBtn.innerHTML = `<span class="spinner"></span> ${prevText}`;

    try {
      const res = await window.SCA_API.request("/api/contact", {
        method: "POST",
        body: JSON.stringify({ name, email, subject, message })
      });
      showAlert(`${res.message} (Reference #${res.reference_id})`, "success");
      form.reset();
    } catch (err) {
      const detailText = err.details ? Object.values(err.details).join(" ") : err.message;
      showAlert(detailText, "danger");
    } finally {
      submitBtn.disabled = false;
      submitBtn.replaceChildren(
        document.createTextNode(window.SCA_I18N.t("contact_submit", prevText))
      );
    }
  });
});
