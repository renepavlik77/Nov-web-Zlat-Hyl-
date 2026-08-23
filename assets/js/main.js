// BIO Resort Zlatý Hýľ — mobilné/plnoobrazovkové menu + drobné UI správanie
document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.querySelector(".main-nav");
  var closeBtn = document.querySelector(".nav-close");

  function openNav() {
    nav.classList.add("open");
    toggle.setAttribute("aria-expanded", "true");
    document.body.style.overflow = "hidden";
  }

  function closeNav() {
    nav.classList.remove("open");
    toggle.setAttribute("aria-expanded", "false");
    document.body.style.overflow = "";
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      if (nav.classList.contains("open")) {
        closeNav();
      } else {
        openNav();
      }
    });

    if (closeBtn) {
      closeBtn.addEventListener("click", closeNav);
    }

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeNav);
    });
  }

  function trackEvent(name, params) {
    if (typeof window.gtag === "function") {
      window.gtag("event", name, params || {});
    }
  }

  // GA4 udalosti: kliknutie na "Rezervovať"/"Book now" a na telefónne číslo.
  // Element si len označí data-track="<názov_udalosti>" (voliteľne aj
  // data-track-location a data-track-value) a sleduje sa to samo.
  document.querySelectorAll("[data-track]").forEach(function (el) {
    el.addEventListener("click", function () {
      var params = {};
      if (el.dataset.trackLocation) params.location = el.dataset.trackLocation;
      if (el.dataset.trackValue) params.value = el.dataset.trackValue;
      trackEvent(el.dataset.track, params);
    });
  });

  var form = document.querySelector(".contact-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var interestField = form.querySelector("#property");
      trackEvent("generate_lead", {
        form_interest: interestField ? interestField.value : undefined,
      });
      var note = form.querySelector(".form-success");
      if (note) {
        note.style.display = "block";
      }
      form.reset();
    });
  }

  var year = document.querySelector(".current-year");
  if (year) {
    year.textContent = new Date().getFullYear();
  }
});
