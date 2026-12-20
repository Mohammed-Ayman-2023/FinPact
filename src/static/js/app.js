/* FinPact interface behaviour (progressive enhancement: every page still works without JavaScript).
   Owner: Mohammed Ayman
   - light / dark theme toggle, remembered in this browser
   - flash messages float as toasts and success messages fade out
   - numbers on the dashboard count up
   - live password-strength meter and inline "required" hints before submit
   - instant filter for tables marked data-filter-target
   - Bootstrap confirm dialog for forms marked data-confirm
   - submit buttons show a spinner and cannot be double-clicked (no duplicate records, NFR-04) */
(function () {
  "use strict";

  // ---------------------------------------------------------------- theme
  var THEME_KEY = "finpact-theme";
  function storedTheme() { try { return localStorage.getItem(THEME_KEY); } catch (e) { return null; } }
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    document.querySelectorAll("[data-theme-icon]").forEach(function (i) {
      i.className = theme === "dark" ? "bi bi-sun" : "bi bi-moon-stars";
    });
    document.dispatchEvent(new CustomEvent("finpact:theme", { detail: theme }));
  }
  var initial = storedTheme() || (window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  applyTheme(initial);

  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(document.documentElement.getAttribute("data-bs-theme") || "light");
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = document.documentElement.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
        try { localStorage.setItem(THEME_KEY, next); } catch (e) { /* private mode: not remembered */ }
        applyTheme(next);
      });
    });

    // ---------------------------------------------------------------- flash toasts
    document.querySelectorAll(".flash-stack .alert-success, .flash-stack .alert-info").forEach(function (el) {
      setTimeout(function () {
        if (window.bootstrap && document.body.contains(el)) { bootstrap.Alert.getOrCreateInstance(el).close(); }
      }, 5000);
    });

    // ---------------------------------------------------------------- count-up numbers
    var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    document.querySelectorAll("[data-countup]").forEach(function (el) {
      var target = parseFloat(el.getAttribute("data-countup"));
      if (isNaN(target) || reduce) { return; }
      var final = el.textContent, suffix = el.getAttribute("data-suffix") || " EGP";
      var start = null, duration = 700;
      function step(ts) {
        if (!start) { start = ts; }
        var p = Math.min((ts - start) / duration, 1), eased = 1 - Math.pow(1 - p, 3);
        el.textContent = (target * eased).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + suffix;
        if (p < 1) { requestAnimationFrame(step); } else { el.textContent = final; }
      }
      requestAnimationFrame(step);
    });

    // ---------------------------------------------------------------- password strength
    document.querySelectorAll("input[type=password][data-strength]").forEach(function (input) {
      var bar = document.createElement("div");
      bar.className = "strength"; bar.innerHTML = "<span></span>";
      var label = document.createElement("div");
      label.className = "form-text"; label.setAttribute("aria-live", "polite");
      input.insertAdjacentElement("afterend", label);
      input.insertAdjacentElement("afterend", bar);
      input.addEventListener("input", function () {
        var v = input.value, score = 0;
        if (v.length >= 8) { score++; }
        if (/[A-Za-z]/.test(v) && /\d/.test(v)) { score++; }
        if (/[A-Z]/.test(v) && /[a-z]/.test(v)) { score++; }
        if (/[^A-Za-z0-9]/.test(v) || v.length >= 12) { score++; }
        var colours = ["#dc3545", "#f59e0b", "#0ea5e9", "#198754"];
        var words = ["Too weak", "Fair", "Good", "Strong"];
        bar.firstChild.style.width = v ? (25 * Math.max(score, 1)) + "%" : "0";
        bar.firstChild.style.background = colours[Math.max(score, 1) - 1];
        label.textContent = v ? words[Math.max(score, 1) - 1] + (v.length < 8 || !(/[A-Za-z]/.test(v) && /\d/.test(v)) ? " - use 8+ characters with a letter and a digit" : "") : "";
      });
    });

    // ---------------------------------------------------------------- inline required hints
    document.querySelectorAll("form[novalidate]").forEach(function (form) {
      form.querySelectorAll("input[required], select[required], textarea[required]").forEach(function (f) {
        f.addEventListener("blur", function () {
          if (!f.value.trim()) { f.classList.add("is-invalid"); } else { f.classList.remove("is-invalid"); }
        });
      });
    });

    // ---------------------------------------------------------------- instant table filter
    document.querySelectorAll("[data-filter-target]").forEach(function (input) {
      var table = document.querySelector(input.getAttribute("data-filter-target"));
      if (!table) { return; }
      var empty = document.createElement("tr");
      empty.innerHTML = '<td colspan="99" class="text-center text-muted py-3">No rows match your filter.</td>';
      input.addEventListener("input", function () {
        var q = input.value.trim().toLowerCase(), shown = 0;
        table.querySelectorAll("tbody tr").forEach(function (row) {
          if (row === empty) { return; }
          var match = row.textContent.toLowerCase().indexOf(q) !== -1;
          row.style.display = match ? "" : "none";
          if (match) { shown++; }
        });
        var body = table.querySelector("tbody");
        if (!shown && !empty.parentNode) { body.appendChild(empty); }
        if (shown && empty.parentNode) { empty.remove(); }
      });
    });

    // ---------------------------------------------------------------- confirm dialog
    var modalEl = document.getElementById("confirmModal"), pendingForm = null;
    document.addEventListener("submit", function (ev) {
      var form = ev.target;
      if (!form.matches("form[data-confirm]") || form.dataset.confirmed === "1") { return; }
      if (!modalEl || !window.bootstrap) { if (!confirm(form.getAttribute("data-confirm"))) { ev.preventDefault(); } return; }
      ev.preventDefault();
      pendingForm = form;
      modalEl.querySelector("[data-confirm-text]").textContent = form.getAttribute("data-confirm");
      bootstrap.Modal.getOrCreateInstance(modalEl).show();
    }, true);
    if (modalEl) {
      modalEl.querySelector("[data-confirm-ok]").addEventListener("click", function () {
        if (!pendingForm) { return; }
        pendingForm.dataset.confirmed = "1";
        bootstrap.Modal.getOrCreateInstance(modalEl).hide();
        if (pendingForm.requestSubmit) { pendingForm.requestSubmit(); } else { pendingForm.submit(); }
      });
    }

    // ---------------------------------------------------------------- busy submit buttons
    document.addEventListener("submit", function (ev) {
      var form = ev.target;
      if (ev.defaultPrevented || form.method.toLowerCase() !== "post") { return; }
      var btn = form.querySelector("button[type=submit], input[type=submit]");
      if (!btn) { return; }
      setTimeout(function () {
        btn.disabled = true;
        if (btn.tagName === "BUTTON") {
          btn.insertAdjacentHTML("afterbegin", '<span class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>');
        }
      }, 0);
    });

    // ---------------------------------------------------------------- charts follow the theme
    function restyleCharts() {
      if (!window.Chart || !Chart.instances) { return; }
      Object.values(Chart.instances).forEach(function (c) { FinPactChart.style(c); });
    }
    restyleCharts();
    document.addEventListener("finpact:theme", restyleCharts);

    // ---------------------------------------------------------------- tooltips
    if (window.bootstrap) {
      document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) { new bootstrap.Tooltip(el); });
    }
  });

  // Chart colours that follow the theme (used by dashboard, analytics and trends pages).
  window.FinPactChart = {
    palette: ["#2f6fab", "#14b8a6", "#f59e0b", "#ef4444", "#8b5cf6", "#22c55e", "#ec4899", "#0ea5e9", "#a3a3a3"],
    textColor: function () { return document.documentElement.getAttribute("data-bs-theme") === "dark" ? "#cbd5e1" : "#334155"; },
    gridColor: function () { return document.documentElement.getAttribute("data-bs-theme") === "dark" ? "rgba(148,163,184,.15)" : "rgba(15,23,42,.08)"; },
    style: function (chart) {
      if (!window.Chart) { return; }
      Chart.defaults.color = FinPactChart.textColor();
      Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
      if (chart) {
        Object.values(chart.options.scales || {}).forEach(function (s) {
          if (s.grid) { s.grid.color = FinPactChart.gridColor(); }
          if (s.ticks) { s.ticks.color = FinPactChart.textColor(); }
        });
        if (chart.options.plugins && chart.options.plugins.legend) { chart.options.plugins.legend.labels.color = FinPactChart.textColor(); }
        chart.update();
      }
    }
  };
})();
