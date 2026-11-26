/* Лавка Гуси-Лебеди — небольшие улучшения интерфейса.
   Никакой аналитики и сбора данных: только фильтр каталога и галерея. */
(function () {
  "use strict";

  /* ---------- Фильтр категорий в каталоге ---------- */
  var filters = document.querySelector("[data-filters]");
  if (filters) {
    var chips = filters.querySelectorAll("[data-filter]");
    var sections = document.querySelectorAll("[data-category]");

    function apply(name) {
      sections.forEach(function (section) {
        var id = section.getAttribute("data-category");
        var show = name === "all" || id === name;
        section.hidden = !show;
      });
      chips.forEach(function (chip) {
        chip.classList.toggle("is-active", chip.getAttribute("data-filter") === name);
      });

      // Синхронизируем адрес, чтобы фильтр можно было сохранить ссылкой
      if (window.history && window.history.replaceState) {
        var base = window.location.pathname + window.location.search;
        window.history.replaceState(null, "", name === "all" ? base : base + "#" + name);
      }
    }

    filters.addEventListener("click", function (event) {
      var btn = event.target.closest("[data-filter]");
      if (!btn) return;
      apply(btn.getAttribute("data-filter"));
    });

    function hashFilter() {
      var hash = window.location.hash.replace("#", "");
      var known = Array.prototype.some.call(chips, function (c) {
        return c.getAttribute("data-filter") === hash;
      });
      apply(known ? hash : "all");
    }

    // Учитываем hash (#kremy и т. п.) при открытии страницы и при переходах
    hashFilter();
    window.addEventListener("hashchange", hashFilter);
  }

  /* ---------- Галерея на странице товара ---------- */
  var gallery = document.querySelector("[data-gallery]");
  if (gallery) {
    var main = gallery.querySelector("#gallery-img");
    gallery.addEventListener("click", function (event) {
      var thumb = event.target.closest("[data-src]");
      if (!thumb || !main) return;
      main.src = thumb.getAttribute("data-src");
      main.alt = thumb.getAttribute("data-alt") || main.alt;
      gallery.querySelectorAll("[data-src]").forEach(function (t) {
        t.classList.toggle("is-active", t === thumb);
      });
    });
  }

  /* ---------- Закрытие мобильного меню после перехода ---------- */
  var toggle = document.getElementById("nav-toggle");
  var nav = document.querySelector(".main-nav");
  if (toggle && nav) {
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) toggle.checked = false;
    });
  }
})();
