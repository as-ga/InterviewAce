document.addEventListener("DOMContentLoaded", () => {
  const themeToggle = document.getElementById("themeToggle");

  if (themeToggle) {
    const updateThemeControl = () => {
      const isDark = document.documentElement.dataset.theme === "dark";
      themeToggle.setAttribute(
        "aria-label",
        isDark ? "Switch to light mode" : "Switch to dark mode",
      );
      themeToggle.setAttribute(
        "title",
        isDark ? "Switch to light mode" : "Switch to dark mode",
      );
    };

    updateThemeControl();
    themeToggle.addEventListener("click", () => {
      const nextTheme =
        document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = nextTheme;
      localStorage.setItem("interviewace-theme", nextTheme);
      updateThemeControl();
    });
  }

  const form = document.getElementById("answerForm");

  if (!form) return;

  const submitBtn = document.getElementById("submitBtn");
  const btnText = document.getElementById("btnText");
  const spinner = document.getElementById("btnSpinner");
  const textarea = document.getElementById("answer");

  form.addEventListener("submit", () => {
    submitBtn.disabled = true;
    // Keep the field successful so its value is included in the POST body.
    // Disabled form controls are omitted from form submission.
    textarea.readOnly = true;
    btnText.textContent = "Submitting...";
    spinner.classList.remove("d-none");
  });
});
