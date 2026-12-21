document.addEventListener("keydown", (event) => {
  const modal = document.getElementById("ui-editor-modal");
  if (modal.style.display !== "none") {
    if (event.key === "Escape") {
      event.preventDefault();
      closeSourceEditor();
      return;
    }
    if (event.key === "Tab") {
      const controls = [
        ...modal.querySelectorAll(
          "button:not([disabled]), textarea, select, input",
        ),
      ].filter((e) => e.getClientRects().length);
      const first = controls[0],
        last = controls.at(-1);
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
    return;
  }
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "e") {
    event.preventDefault();
    openEditor();
  }
  if (event.key === "Escape" && isEditing) {
    event.preventDefault();
    cancelEdits();
  }
});
document.getElementById("page-tools").onclick = () => {
  const button = document.getElementById("page-tools"),
    toolbar = document.getElementById("ui-toolbar"),
    expanded = button.getAttribute("aria-expanded") !== "true";
  button.setAttribute("aria-expanded", String(expanded));
  toolbar.dataset.collapsed = String(!expanded);
};
