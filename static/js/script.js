// Show a spinner while the server works, and confirm destructive actions
document.querySelectorAll("form").forEach(form => {
  form.addEventListener("submit", event => {
    if (form.dataset.confirm && !confirm(form.dataset.confirm)) return event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    button.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Working...';
  });
});
