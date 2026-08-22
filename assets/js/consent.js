// Google Consent Mode v2 — banner a ukladanie voľby návštevníka.
// Predvolené hodnoty (všetko "denied") nastavuje inline skript v <head> pred
// načítaním GTM. Tento súbor len zobrazí lištu a pri voľbe zavolá gtag('consent','update', ...).
(function () {
  var STORAGE_KEY = "zh_cookie_consent"; // "granted" | "denied"

  function gtagUpdate(granted) {
    if (typeof window.gtag !== "function") return;
    var state = granted ? "granted" : "denied";
    window.gtag("consent", "update", {
      ad_storage: state,
      ad_user_data: state,
      ad_personalization: state,
      analytics_storage: state,
    });
  }

  function getStoredChoice() {
    try {
      return window.localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  }

  function storeChoice(value) {
    try {
      window.localStorage.setItem(STORAGE_KEY, value);
    } catch (e) {
      /* localStorage nedostupné (súkromné okno a pod.) — voľba sa len uplatní na tejto návšteve */
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var banner = document.getElementById("cookie-banner");
    if (!banner) return;

    var stored = getStoredChoice();
    if (stored === "granted" || stored === "denied") {
      gtagUpdate(stored === "granted");
      return;
    }

    banner.hidden = false;

    var acceptBtn = document.getElementById("cookie-accept");
    var rejectBtn = document.getElementById("cookie-reject");

    if (acceptBtn) {
      acceptBtn.addEventListener("click", function () {
        storeChoice("granted");
        gtagUpdate(true);
        banner.hidden = true;
      });
    }
    if (rejectBtn) {
      rejectBtn.addEventListener("click", function () {
        storeChoice("denied");
        gtagUpdate(false);
        banner.hidden = true;
      });
    }
  });
})();
