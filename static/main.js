if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("/static/sw.js")
      .catch((error) => console.error("Service worker registration failed:", error));
  });
}
