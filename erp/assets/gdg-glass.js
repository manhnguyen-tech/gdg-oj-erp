(() => {
  const canReflect = matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)");
  document.addEventListener("pointermove", (event) => {
    if (!canReflect.matches || event.pointerType !== "mouse") return;
    const surface = event.target.closest("[data-glass-reflection]");
    if (!surface) return;
    const bounds = surface.getBoundingClientRect();
    surface.style.setProperty("--reflection-x", `${event.clientX - bounds.left}px`);
    surface.style.setProperty("--reflection-y", `${event.clientY - bounds.top}px`);
  }, { passive: true });
})();
