const THEME_KEY = "theme";

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("/static/sw.js")
      .catch((error) => console.error("Service worker registration failed:", error));
  });
}

function effectiveIsDark() {
  const t = document.documentElement.getAttribute("data-theme");
  if (t === "dark") return true;
  if (t === "light") return false;
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

function setMetaThemeColor(isDark) {
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) {
    meta.setAttribute("content", isDark ? "#0f172a" : "#2563eb");
  }
}

function syncThemeToggle() {
  const btn = document.getElementById("theme-toggle");
  if (!btn) return;
  const dark = effectiveIsDark();
  btn.setAttribute("aria-pressed", dark ? "true" : "false");
  btn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
  btn.textContent = dark ? "☀️" : "🌙";
  setMetaThemeColor(dark);
}

document.addEventListener("DOMContentLoaded", () => {
  syncThemeToggle();

  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const next = effectiveIsDark() ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch (_) {
      /* ignore */
    }
    syncThemeToggle();
  });

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    const stored = localStorage.getItem(THEME_KEY);
    if (stored !== "dark" && stored !== "light") {
      syncThemeToggle();
    }
  });
});
