(function () {
  var catalogPromise = null;

  function $(sel, root) {
    return (root || document).querySelector(sel);
  }
  function $all(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }
  function lang() {
    return document.documentElement.lang === "zh" ? "zh" : "en";
  }
  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }
  function safeUrl(url) {
    if (!url) return "";
    if (url.indexOf("/") === 0 || url.indexOf("https://") === 0) return url;
    return "";
  }
  function menuLabel(open) {
    if (lang() === "zh") return open ? "关闭菜单" : "打开菜单";
    return open ? "Close menu" : "Open menu";
  }

  function setLang(next) {
    if (next !== "zh" && next !== "en") next = "en";
    document.documentElement.lang = next;
    try { localStorage.setItem("pl-lang", next); } catch (err) { /* private mode */ }
    var url = new URL(location.href);
    url.searchParams.set("lang", next);
    history.replaceState(null, "", url);
    syncChrome();
    document.dispatchEvent(new CustomEvent("pl-lang"));
  }

  function syncChrome() {
    $all("[data-set-lang]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-set-lang") === lang() ? "true" : "false");
    });
    var toggle = $(".nav-toggle");
    if (toggle) {
      toggle.setAttribute("aria-label", menuLabel(toggle.getAttribute("aria-expanded") === "true"));
    }
    $all("img[data-alt-en]").forEach(function (img) {
      img.alt = lang() === "zh" ? (img.getAttribute("data-alt-zh") || "") : (img.getAttribute("data-alt-en") || "");
    });
    var game = document.body._plGame;
    if (game) document.title = game.title[lang()] + " — PRIME LEAGUE LLC";
  }

  function initNav() {
    var toggle = $(".nav-toggle");
    var nav = $("#site-nav");
    if (!toggle || !nav) return;
    function close() {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", menuLabel(false));
    }
    toggle.addEventListener("click", function () {
      var open = !nav.classList.contains("is-open");
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", menuLabel(open));
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) close();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("is-open") && !$("dialog[open]")) close();
    });
    document.addEventListener("click", function (event) {
      if (!nav.classList.contains("is-open")) return;
      if (event.target.closest("#site-nav") || event.target.closest(".nav-toggle")) return;
      close();
    });
  }

  function initLang() {
    $all("[data-set-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        setLang(btn.getAttribute("data-set-lang"));
      });
    });
    syncChrome();
  }

  function initYear() {
    var year = String(new Date().getFullYear());
    $all("[data-year]").forEach(function (node) { node.textContent = year; });
  }

  function loadGames() {
    if (!catalogPromise) {
      catalogPromise = fetch("/data/games.json").then(function (res) {
        if (!res.ok) throw new Error("catalog");
        return res.json();
      }).then(function (data) {
        return (data.games || []).slice().sort(function (a, b) { return a.order - b.order; });
      });
    }
    return catalogPromise;
  }

  function filtersOf(game) {
    var list = [];
    if (game.category === "mobile" || game.category === "both") list.push("mobile");
    if (game.category === "pc" || game.category === "both") list.push("pc");
    list.push(game.status === "live" ? "live" : "soon");
    return list;
  }

  function isHeading(line) {
    if (!line || line.length > 42) return false;
    if (/[.!?。！？]$/.test(line)) return false;
    if (/^[A-Z0-9][A-Z0-9 ,'/&:+\-]{2,}$/.test(line)) return true;
    if (line.length <= 14 && !/[，、]/.test(line) && /[\u4e00-\u9fff]/.test(line)) return true;
    return false;
  }

  function renderCopy(text) {
    var parts = String(text || "").trim().split(/\n{2,}/);
    return parts.map(function (part) {
      var lines = part.split("\n").map(function (line) { return line.trim(); }).filter(Boolean);
      var bullet = function (line) { return /^[•*\-]\s+/.test(line); };
      var items = lines.filter(bullet).map(function (line) { return line.replace(/^[•*\-]\s+/, ""); });
      var intro = lines.filter(function (line) { return !bullet(line); });
      if (lines.length && items.length === lines.length) {
        return "<ul>" + items.map(function (item) { return "<li>" + esc(item) + "</li>"; }).join("") + "</ul>";
      }
      if (items.length) {
        var head = "";
        if (intro.length === 1 && intro[0].length <= 42) head = "<h3>" + esc(intro[0]) + "</h3>";
        else if (intro.length) head = "<p>" + intro.map(esc).join("<br>") + "</p>";
        return head + "<ul>" + items.map(function (item) { return "<li>" + esc(item) + "</li>"; }).join("") + "</ul>";
      }
      if (lines.length === 1 && isHeading(lines[0])) return "<h3>" + esc(lines[0]) + "</h3>";
      return "<p>" + esc(lines.join("\n")).replace(/\n/g, "<br>") + "</p>";
    }).join("");
  }

  function badge(game) {
    if (game.status === "live") {
      return '<span class="badge badge-live"><span class="t-en">Live</span><span class="t-zh">已上线</span></span>';
    }
    return '<span class="badge"><span class="t-en">Coming Soon</span><span class="t-zh">即将推出</span></span>';
  }

  function platformLabel(game) {
    if (game.category === "pc") return '<span class="t-en">PC · Steam</span><span class="t-zh">PC · Steam</span>';
    return '<span class="t-en">Mobile</span><span class="t-zh">移动平台</span>';
  }

  function storeButtons(game) {
    return game.stores.map(function (store) {
      var label = '<span class="t-en">' + esc(store.label.en) + "</span><span class=\"t-zh\">" + esc(store.label.zh) + "</span>";
      var href = safeUrl(store.url);
      if (store.state === "live" && href) {
        return '<a class="btn btn-brass" href="' + esc(href) + '" target="_blank" rel="noopener noreferrer">' + label + "</a>";
      }
      return '<span class="btn btn-soon">' + label + "</span>";
    }).join("");
  }

  function tags(game) {
    return '<ul class="tag-row">' + game.tags.en.map(function (tag, index) {
      var zh = game.tags.zh[index] || tag;
      return "<li><span class=\"t-en\">" + esc(tag) + "</span><span class=\"t-zh\">" + esc(zh) + "</span></li>";
    }).join("") + "</ul>";
  }

  function isMobileGame(game) {
    return game.slug !== "royalmade-megastar" && game.category !== "pc";
  }

  function card(game, index) {
    var filters = filtersOf(game).join(" ");
    var feature = game.slug === "moonlamp-atelier" ? " is-feature" : "";
    var num = String(index + 1).padStart(2, "0");
    var href = safeUrl(game.pagePath);
    var play = "";
    game.stores.forEach(function (store) {
      if (game.slug === "moonlamp-atelier" && store.id === "google_play" && store.state === "live" && safeUrl(store.url)) {
        play = '<div class="card-actions"><a class="btn btn-brass btn-small" data-moonlamp-play href="' + esc(safeUrl(store.url)) + '" target="_blank" rel="noopener noreferrer"><span class="t-en">Get it on Google Play</span><span class="t-zh">前往 Google Play</span></a></div>';
      }
    });
    return '<article class="game-card' + feature + '" data-filters="' + esc(filters) + '" data-slug="' + esc(game.slug) + '" data-orient="' + esc(game.orientation) + '" id="' + esc(game.slug) + '">' +
      '<a class="card-media" href="' + esc(href) + '"><img src="' + esc(safeUrl(game.hero)) + '" width="' + Number(game.heroWidth) + '" height="' + Number(game.heroHeight) + '" alt="' + esc(game.heroAlt.en) + '" data-alt-en="' + esc(game.heroAlt.en) + '" data-alt-zh="' + esc(game.heroAlt.zh) + '"></a>' +
      '<div class="card-body"><div class="card-kicker"><span class="idx">' + num + "</span>" + badge(game) + '<span class="platform">' + platformLabel(game) + "</span></div>" +
      '<h3><a href="' + esc(href) + '"><span class="t-en">' + esc(game.title.en) + '</span><span class="t-zh">' + esc(game.title.zh) + "</span></a></h3>" +
      '<p class="card-sub"><span class="t-en">' + esc(game.title.zh) + '</span><span class="t-zh">' + esc(game.title.en) + "</span></p>" +
      '<p class="card-tagline"><span class="t-en">' + esc(game.tagline.en) + '</span><span class="t-zh">' + esc(game.tagline.zh) + "</span></p>" +
      tags(game) + play + "</div></article>";
  }

  function syncSpotlight(games) {
    var moon = null;
    games.forEach(function (game) { if (game.slug === "moonlamp-atelier") moon = game; });
    if (!moon) return;
    var live = null;
    moon.stores.forEach(function (store) {
      if (store.id === "google_play" && store.state === "live" && safeUrl(store.url)) live = store;
    });
    $all("[data-moonlamp-play]").forEach(function (node) {
      if (live) node.href = live.url;
      else node.hidden = true;
    });
    var pip = $("[data-moonlamp-pip]");
    if (pip && !live) {
      pip.classList.remove("pip");
      pip.innerHTML = '<span class="t-en">Coming Soon</span><span class="t-zh">即将推出</span>';
    }
  }

  function applyFilter(name) {
    $all(".filter").forEach(function (btn) {
      var on = btn.getAttribute("data-filter") === name;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
    var shown = 0;
    $all(".game-card").forEach(function (cardEl) {
      var filters = (cardEl.getAttribute("data-filters") || "").split(/\s+/);
      var ok = name === "all" || filters.indexOf(name) !== -1;
      cardEl.hidden = !ok;
      var feature = cardEl.getAttribute("data-slug") === "moonlamp-atelier" && ok && (name === "all" || name === "live");
      cardEl.classList.toggle("is-feature", feature);
      if (ok) shown += 1;
    });
    var empty = $("#catalog-empty");
    if (empty) empty.hidden = shown !== 0;
  }

  function renderCatalog(games) {
    var host = $("#catalog");
    if (!host) return;
    var mobile = games.filter(isMobileGame).sort(function (a, b) {
      if (a.slug === "moonlamp-atelier") return -1;
      if (b.slug === "moonlamp-atelier") return 1;
      return a.order - b.order;
    });
    host.innerHTML = mobile.map(card).join("");
    syncSpotlight(games);
    var counts = { all: mobile.length, live: 0, soon: 0 };
    mobile.forEach(function (game) {
      if (game.status === "live") counts.live += 1;
      else counts.soon += 1;
    });
    $all("[data-count]").forEach(function (node) {
      node.textContent = counts[node.getAttribute("data-count")] || 0;
    });
    $all(".filter").forEach(function (btn) {
      btn.addEventListener("click", function () { applyFilter(btn.getAttribute("data-filter")); });
    });
    applyFilter("all");
    syncChrome();
  }

  function slugFromPath() {
    var parts = location.pathname.split("/").filter(Boolean);
    var index = parts.indexOf("games");
    return index >= 0 ? decodeURIComponent(parts[index + 1] || "") : "";
  }

  function ensureLightbox() {
    var dialog = $("#lightbox");
    if (dialog) return dialog;
    dialog = document.createElement("dialog");
    dialog.id = "lightbox";
    dialog.innerHTML = '<div class="lb-figure"><div class="lb-bar"><span class="lb-count"></span><button type="button" class="icon-btn lb-close"><span class="t-en">Close</span><span class="t-zh">关闭</span></button></div><img alt=""><div class="lb-tools"><button type="button" class="icon-btn lb-prev" aria-label="Previous"><span class="t-en">Prev</span><span class="t-zh">上一张</span></button><button type="button" class="icon-btn lb-next" aria-label="Next"><span class="t-en">Next</span><span class="t-zh">下一张</span></button></div><figcaption></figcaption></div>';
    document.body.appendChild(dialog);
    dialog.querySelector(".lb-close").addEventListener("click", function () { dialog.close(); });
    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", function () {
      if (dialog._returnFocus) dialog._returnFocus.focus();
    });
    return dialog;
  }

  function openShot(dialog, shots, index, opener) {
    dialog._shots = shots;
    dialog._index = index;
    dialog._returnFocus = opener;
    var shot = shots[index];
    var img = dialog.querySelector("img");
    img.src = shot.src;
    img.width = shot.width;
    img.height = shot.height;
    img.setAttribute("data-alt-en", shot.alt.en);
    img.setAttribute("data-alt-zh", shot.alt.zh);
    img.alt = lang() === "zh" ? shot.alt.zh : shot.alt.en;
    dialog.querySelector("figcaption").innerHTML = '<span class="t-en">' + esc(shot.alt.en) + '</span><span class="t-zh">' + esc(shot.alt.zh) + "</span>";
    dialog.querySelector(".lb-count").textContent = (index + 1) + " / " + shots.length;
    var single = shots.length < 2;
    dialog.querySelector(".lb-prev").hidden = single;
    dialog.querySelector(".lb-next").hidden = single;
    if (!dialog.open) dialog.showModal();
  }

  function bindGallery(root, shots) {
    var dialog = null;
    function box() {
      if (dialog) return dialog;
      dialog = ensureLightbox();
      dialog.querySelector(".lb-prev").onclick = function () {
        openShot(dialog, dialog._shots, (dialog._index + dialog._shots.length - 1) % dialog._shots.length, dialog._returnFocus);
      };
      dialog.querySelector(".lb-next").onclick = function () {
        openShot(dialog, dialog._shots, (dialog._index + 1) % dialog._shots.length, dialog._returnFocus);
      };
      dialog.addEventListener("keydown", function (event) {
        if (!dialog.open || !dialog._shots || dialog._shots.length < 2) return;
        if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
          event.preventDefault();
          dialog.querySelector(event.key === "ArrowRight" ? ".lb-next" : ".lb-prev").click();
        }
      });
      return dialog;
    }
    root.addEventListener("click", function (event) {
      var button = event.target.closest(".shot");
      if (!button) return;
      openShot(box(), shots, Number(button.getAttribute("data-index")), button);
    });
  }

  function renderGame(games) {
    var root = $("#game-root");
    if (!root) return;
    var slug = slugFromPath();
    var game = games.filter(function (item) { return item.slug === slug; })[0];
    if (!game) {
      root.innerHTML = '<div class="miss"><h1><span class="t-en">This game is not in the catalog.</span><span class="t-zh">目录中没有这款游戏。</span></h1><p><a href="/#games"><span class="t-en">Back to games</span><span class="t-zh">返回作品</span></a></p></div>';
      return;
    }
    document.body._plGame = game;
    document.title = game.title[lang()] + " — PRIME LEAGUE LLC";
    var backHref = game.slug === "royalmade-megastar" ? "/#royalmade" : "/#mobile";
    var backEn = game.slug === "royalmade-megastar" ? "Royalmade" : "Mobile games";
    var backZh = game.slug === "royalmade-megastar" ? "顶流制造" : "移动游戏";
    var theme = game.slug === "royalmade-megastar"
      ? '<p class="royalmade-theme"><span class="t-en">Build the Next Internet Megastar</span><span class="t-zh">打造网络明星</span></p>'
      : "";
    var privacy = safeUrl(game.privacyPath) || "/privacy";
    var series = safeUrl(game.seriesPath);
    var shots = game.screenshots.map(function (shot, index) {
      return '<button type="button" class="shot" data-index="' + index + '"><img src="' + esc(safeUrl(shot.src)) + '" width="' + Number(shot.width) + '" height="' + Number(shot.height) + '" alt="' + esc(shot.alt.en) + '" data-alt-en="' + esc(shot.alt.en) + '" data-alt-zh="' + esc(shot.alt.zh) + '"></button>';
    }).join("");
    root.innerHTML =
      '<p class="back"><a href="' + backHref + '"><span class="t-en">' + backEn + '</span><span class="t-zh">' + backZh + '</span></a></p>' +
      '<div class="detail ' + esc(game.orientation) + '"><div class="detail-copy">' +
      '<img class="detail-icon" src="' + esc(safeUrl(game.icon)) + '" width="72" height="72" alt="">' +
      theme +
      '<p class="eyebrow">' + badge(game) + " " + platformLabel(game) + "</p>" +
      "<h1><span class=\"t-en\">" + esc(game.fullTitle.en) + "</span><span class=\"t-zh\">" + esc(game.fullTitle.zh) + "</span></h1>" +
      '<p class="alt-name"><span class="t-en">' + esc(game.fullTitle.zh) + '</span><span class="t-zh">' + esc(game.fullTitle.en) + "</span></p>" +
      '<p class="lede"><span class="t-en">' + esc(game.subtitle.en) + '</span><span class="t-zh">' + esc(game.subtitle.zh) + "</span></p>" +
      tags(game) +
      '<div class="store-row">' + storeButtons(game) + "</div>" +
      '<p class="detail-links"><a href="' + esc(privacy) + '"><span class="t-en">Privacy policy</span><span class="t-zh">隐私政策</span></a><a href="/support/"><span class="t-en">Support</span><span class="t-zh">支持</span></a>' +
      (series ? '<a href="' + esc(series) + '"><span class="t-en">Series page</span><span class="t-zh">系列页面</span></a>' : "") +
      "</p></div><figure class=\"detail-hero\"><img src=\"" + esc(safeUrl(game.hero)) + '" width="' + Number(game.heroWidth) + '" height="' + Number(game.heroHeight) + '" alt="' + esc(game.heroAlt.en) + '" data-alt-en="' + esc(game.heroAlt.en) + '" data-alt-zh="' + esc(game.heroAlt.zh) + '"></figure></div>' +
      '<div class="detail-body"><div class="t-en synopsis">' + renderCopy(game.description.en) + '</div><div class="t-zh synopsis">' + renderCopy(game.description.zh) + "</div></div>" +
      '<h2 class="gallery-title"><span class="t-en">Screenshots</span><span class="t-zh">画面</span></h2><div class="gallery">' + shots + "</div>";
    bindGallery(root, game.screenshots);
    syncChrome();
  }

  function showCatalogError() {
    var host = $("#catalog");
    if (host) {
      host.innerHTML = '<p class="catalog-empty"><span class="t-en">The catalog could not be loaded.</span><span class="t-zh">作品目录暂时无法载入。</span></p>';
    }
    var root = $("#game-root");
    if (root && document.body.getAttribute("data-page") === "game") {
      root.innerHTML = '<p><span class="t-en">The catalog could not be loaded.</span><span class="t-zh">作品目录暂时无法载入。</span></p>';
    }
  }

  initNav();
  initLang();
  initYear();

  if ($("#catalog") || document.body.getAttribute("data-page") === "game") {
    loadGames().then(function (games) {
      renderCatalog(games);
      if (document.body.getAttribute("data-page") === "game") renderGame(games);
    }).catch(function () {
      showCatalogError();
    });
  }
})();
