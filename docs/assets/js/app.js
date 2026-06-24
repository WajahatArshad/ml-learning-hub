(function () {
  const PREFIX = "ml-learning-hub:";

  function getTheme() {
    const saved = localStorage.getItem(PREFIX + "theme");
    if (saved) return saved;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem(PREFIX + "theme", theme);
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      button.textContent = theme === "dark" ? "☀" : "◐";
      button.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    });
  }

  function initTheme() {
    applyTheme(getTheme());
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      button.addEventListener("click", () => {
        applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
      });
    });
  }

  function progressKey(key) {
    return PREFIX + "progress:" + key;
  }

  function isComplete(key) {
    return localStorage.getItem(progressKey(key)) === "true";
  }

  function setComplete(key, value) {
    localStorage.setItem(progressKey(key), String(value));
  }

  function updateProgressContainer(container) {
    let keys = [];
    try {
      keys = JSON.parse(container.dataset.progressKeys || "[]");
    } catch (_error) {
      keys = [];
    }

    const completed = keys.filter(isComplete).length;
    const total = keys.length;
    const percent = total ? Math.round((completed / total) * 100) : 0;

    container.querySelectorAll("[data-progress-percent]").forEach((node) => {
      node.textContent = percent + "%";
    });

    container.querySelectorAll("[data-progress-label]").forEach((node) => {
      node.textContent = completed + " / " + total + " completed";
    });

    container.querySelectorAll("[data-progress-fill]").forEach((node) => {
      node.style.width = percent + "%";
    });

    container.querySelectorAll('[role="progressbar"]').forEach((node) => {
      node.setAttribute("aria-valuenow", String(percent));
    });
  }

  function refreshProgress() {
    document.querySelectorAll("[data-playlist-progress], [data-overall-progress]").forEach(updateProgressContainer);
  }

  function initProgress() {
    document.querySelectorAll("[data-progress-key]").forEach((checkbox) => {
      const key = checkbox.dataset.progressKey;
      checkbox.checked = isComplete(key);

      checkbox.addEventListener("change", () => {
        setComplete(key, checkbox.checked);

        document.querySelectorAll("[data-progress-key]").forEach((other) => {
          if (other.dataset.progressKey === key) other.checked = checkbox.checked;
        });

        refreshProgress();
      });
    });

    refreshProgress();
  }

  function initMobileMenu() {
    const button = document.querySelector("[data-mobile-menu]");
    const nav = document.querySelector("[data-main-nav]");
    if (!button || !nav) return;

    button.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      document.body.classList.toggle("menu-open", open);
      button.setAttribute("aria-expanded", String(open));
    });
  }

  function initReadingProgress() {
    const bar = document.querySelector("[data-reading-progress]");
    if (!bar) return;

    function update() {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const percent = max > 0 ? (window.scrollY / max) * 100 : 0;
      bar.style.width = Math.max(0, Math.min(100, percent)) + "%";
    }

    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function initSearch() {
    const input = document.querySelector("[data-global-search]");
    const results = document.querySelector("[data-search-results]");
    const summary = document.querySelector("[data-search-summary]");
    const source = document.getElementById("search-index");
    if (!input || !results || !summary || !source) return;

    let items = [];
    try {
      items = JSON.parse(source.textContent);
    } catch (_error) {
      summary.textContent = "Search index could not be loaded.";
      return;
    }

    function render() {
      const query = input.value.toLowerCase().trim();

      if (!query) {
        results.innerHTML = "";
        summary.textContent = "Start typing to search " + items.length + " indexed items.";
        return;
      }

      const terms = query.split(/\s+/).filter(Boolean);
      const matches = items
        .map((item) => {
          const title = item.title.toLowerCase();
          const tags = (item.tags || []).join(" ").toLowerCase();
          const text = [item.title, item.description, item.type, tags].join(" ").toLowerCase();

          const score = terms.reduce((total, term) => {
            if (title.includes(term)) return total + 5;
            if (tags.includes(term)) return total + 3;
            if (text.includes(term)) return total + 1;
            return total;
          }, 0);

          return { item, score };
        })
        .filter(({ score }) => score > 0)
        .sort((a, b) => b.score - a.score);

      summary.textContent = matches.length + (matches.length === 1 ? " result" : " results") + ' for "' + input.value.trim() + '".';

      results.innerHTML = matches.map(({ item }) => `
        <article class="search-result panel">
          <span class="search-result-type">${escapeHtml(item.type)}</span>
          <h2><a href="${escapeHtml(item.url)}">${escapeHtml(item.title)}</a></h2>
          <p>${escapeHtml(item.description)}</p>
          <div class="tag-row">
            ${(item.tags || []).slice(0, 5).map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("")}
          </div>
        </article>
      `).join("");
    }

    input.addEventListener("input", render);

    const query = new URLSearchParams(window.location.search).get("q");
    if (query) {
      input.value = query;
      render();
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initProgress();
    initMobileMenu();
    initReadingProgress();
    initSearch();
  });
})();
