(function () {
  const tree = document.querySelector("[data-tree]");
  if (!tree) return;

  // show or hide the child list that belongs to a toggle button
  function setExpanded(button, expanded) {
    button.setAttribute("aria-expanded", String(expanded));
    button.closest(".tree-node").querySelector(":scope > .tree").hidden = !expanded;
  }

  // one listener on the whole tree (event delegation) instead of one per button
  tree.addEventListener("click", function (event) {
    const button = event.target.closest(".tree-toggle");
    if (!button) return;
    setExpanded(button, button.getAttribute("aria-expanded") !== "true");
  });

  document.querySelectorAll("[data-tree-action]").forEach(function (control) {
    control.addEventListener("click", function () {
      const expand = control.dataset.treeAction === "expand";
      tree.querySelectorAll(".tree-toggle").forEach(function (button) {
        setExpanded(button, expand);
      });
    });
  });
})();