const navToggle = document.querySelector(".nav-toggle");
const sidebar = document.querySelector("#sidebar-content");
const mobileLayout = window.matchMedia("(max-width: 760px)");

function setMenuOpen(open) {
  sidebar.hidden = !open;
  navToggle.setAttribute("aria-expanded", String(open));
}

function updateNavigation() {
  navToggle.hidden = !mobileLayout.matches;
  setMenuOpen(!mobileLayout.matches);
}

navToggle.addEventListener("click", () => setMenuOpen(sidebar.hidden));
sidebar.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && mobileLayout.matches && !sidebar.hidden) {
    setMenuOpen(false);
    navToggle.focus();
  }
});
mobileLayout.addEventListener("change", updateNavigation);
updateNavigation();

const runPicker = document.querySelector("[data-run-picker]");
if (runPicker) {
  const status = runPicker.querySelector("[data-selection-count]");
  const checkboxes = [...runPicker.querySelectorAll("input[type=checkbox]")];
  const selectedCount = () => checkboxes.filter((input) => input.checked).length;
  const updateCount = () => { status.textContent = `${selectedCount()} selected`; };

  runPicker.addEventListener("change", (event) => {
    if (event.target.type === "checkbox" && selectedCount() > 4) {
      event.target.checked = false;
      status.textContent = "Up to 4 runs can be compared.";
      return;
    }
    updateCount();
  });
  updateCount();
}
