// App shell: loads content, wires tabs and navigation, registers the offline service worker.
import { loadContent } from "./content.js";
import { mountFeed, feedHidden, setFocus } from "./feed.js";
import { renderCodeTab, openProblem, openSolution } from "./code.js";
import { renderPatternsTab, openPattern } from "./patterns.js";
import { renderMeTab, maybeShowInstallTip } from "./me.js";
import { nav } from "./nav.js";
import { store } from "./store.js";
import { h, toast, setHaptics, closeAllPages } from "./ui.js";

const main = document.getElementById("main");
let tab = null;

function switchTab(t) {
  if (tab === "feed" && t !== "feed") feedHidden();
  tab = t;
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("on", b.dataset.tab === t));
  [...main.children].forEach((c) => c.remove());
  if (t === "feed") mountFeed(main);
  else if (t === "code") renderCodeTab(main);
  else if (t === "patterns") renderPatternsTab(main);
  else renderMeTab(main);
}

nav.switchTab = switchTab;
nav.openProblem = openProblem;
nav.openPattern = openPattern;
nav.openSolution = openSolution;
nav.focusPattern = (pat) => { closeAllPages(); switchTab("feed"); setFocus(pat); };

document.querySelectorAll(".tab").forEach((b) => b.addEventListener("click", () => {
  if (b.dataset.tab === tab && tab !== "feed") { main.firstChild && (main.firstChild.scrollTop = 0); return; }
  closeAllPages();
  switchTab(b.dataset.tab);
}));

async function boot() {
  setHaptics(store.s.settings.haptics);
  try {
    await loadContent();
  } catch (e) {
    main.append(h("div", { class: "view" }, h("h1", null, "Couldn't load"), h("p", { class: "muted" }, "Open the app once while online so it can save itself for offline use.")));
    return;
  }
  switchTab("feed");
  nav.afterAnswers = (n) => { if (n === 4) maybeShowInstallTip(); };
}

// Service worker: precaches everything (including Python) for airplane mode.
if ("serviceWorker" in navigator) {
  window.addEventListener("load", async () => {
    try {
      const reg = await navigator.serviceWorker.register("sw.js");
      const hadController = !!navigator.serviceWorker.controller;
      reg.addEventListener("updatefound", () => {
        const w = reg.installing;
        w && w.addEventListener("statechange", () => {
          if (w.state === "installed" && hadController) {
            toast("Update ready", { ms: 15000, action: { label: "Reload", fn: () => w.postMessage("skipWaiting") } });
          } else if (w.state === "activated" && !hadController) {
            toast("Saved for offline use ✓");
          }
        });
      });
      let reloading = false;
      navigator.serviceWorker.addEventListener("controllerchange", () => {
        if (hadController && !reloading) { reloading = true; store.flush(); location.reload(); }
      });
    } catch (e) {
      console.warn("SW registration failed", e);
    }
  });
}

fetch("version.json").then((r) => r.json()).then((v) => (window.__VERSION__ = v.version)).catch(() => {});

boot();
