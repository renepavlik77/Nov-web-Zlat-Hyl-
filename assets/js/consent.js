// Google Consent Mode v2 — banner a ukladanie voľby návštevníka.
// Predvolené hodnoty (všetko "denied") nastavuje inline skript v <head> pred
// načítaním GTM. Tento súbor len zobrazí lištu a pri voľbe zavolá gtag('consent','update', ...).
// Rovnako tu (po udelení súhlasu) načítavame aj Meta Pixel, ak je nastavený —
// Meta nemá vlastný Consent Mode ako Google, takže ho jednoducho nespúšťame
// vôbec, kým návštevník cookies neprijme.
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

  function loadMetaPixel() {
    var pixelId = window.__META_PIXEL_ID__;
    if (!pixelId || window.fbq) return;
    !(function (f, b, e, v, n, t, s) {
      if (f.fbq) return;
      n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = "2.0";
      n.queue = [];
      t = b.createElement(e);
      t.async = true;
      t.src = v;
      s = b.getElementsByTagName(e)[0];
      s.parentNode.insertBefore(t, s);
    })(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    window.fbq("init", pixelId);
    window.fbq("track", "PageView");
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
      if (stored === "granted") loadMetaPixel();
      return;
    }

    banner.hidden = false;

    var acceptBtn = document.getElementById("cookie-accept");
    var rejectBtn = document.getElementById("cookie-reject");

    if (acceptBtn) {
      acceptBtn.addEventListener("click", function () {
        storeChoice("granted");
        gtagUpdate(true);
        loadMetaPixel();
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
