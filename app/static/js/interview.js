document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("answerForm");

  if (!form) return;

  const submitBtn = document.getElementById("submitBtn");
  const btnText = document.getElementById("btnText");
  const spinner = document.getElementById("btnSpinner");
  const textarea = document.getElementById("answer");

  form.addEventListener("submit", () => {
    submitBtn.disabled = true;
    textarea.disabled = true;
    btnText.textContent = "Submitting...";
    spinner.classList.remove("d-none");
  });
});
