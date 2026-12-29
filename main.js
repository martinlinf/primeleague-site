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
    $all("iframe[data-title-en]").forEach(function (frame) {
      frame.title = lang() === "zh" ? (frame.getAttribute("data-title-zh") || "") : (frame.getAttribute("data-title-en") || "");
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

  function appleSoon(game) {
    return (game.stores || []).some(function (store) {
      return store.id === "app_store" && store.state === "coming_soon";
    });
  }

  function filtersOf(game) {
    var list = [];
    if (game.category === "mobile" || game.category === "both") list.push("mobile");
    if (game.category === "pc" || game.category === "both") list.push("pc");
    if (game.status === "live") list.push("live");
    if (game.status !== "live" || appleSoon(game)) list.push("soon");
    return list;
  }

  function isHeading(line) {
    if (!line || line.length > 42) return false;
    if (/[.!?。！？]$/.test(line)) return false;
    if (/^[A-Z0-9][A-Z0-9 ,'/&:+\-]{2,}$/.test(line)) return true;
    if (line.length <= 14 && !/[，、]/.test(line) && /[\u4e00-\u9fff]/.test(line)) return true;
    return false;
  }

  function joinGlue(prev, next) {
    if (/[\u4e00-\u9fff]$/.test(prev) || /^[\u4e00-\u9fff]/.test(next)) return "";
    return " ";
  }

  function isSoftWrap(prev, next) {
    if (!prev || !next || isHeading(next)) return false;
    if (/[,，、;；:：—\-]$/.test(prev)) return true;
    return !/[.!?。！？]$/.test(prev) && /^[a-z0-9“"（(]/.test(next);
  }

  function proseHtml(lines) {
    var html = [];
    var buf = "";
    function flush() {
      if (!buf) return;
      html.push("<p>" + esc(buf) + "</p>");
      buf = "";
    }
    lines.forEach(function (line) {
      if (!buf && isHeading(line)) {
        html.push("<h3>" + esc(line) + "</h3>");
        return;
      }
      if (!buf) {
        buf = line;
        return;
      }
      if (isSoftWrap(buf, line)) buf += joinGlue(buf, line) + line;
      else {
        flush();
        if (isHeading(line)) html.push("<h3>" + esc(line) + "</h3>");
        else buf = line;
      }
    });
    flush();
    return html.join("");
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
        var head = intro.length === 1 && intro[0].length <= 42
          ? "<h3>" + esc(intro[0]) + "</h3>"
          : proseHtml(intro);
        return head + "<ul>" + items.map(function (item) { return "<li>" + esc(item) + "</li>"; }).join("") + "</ul>";
      }
      if (lines.length > 1 && lines[0].length <= 42 && !/[.!?。！？]$/.test(lines[0]) && !isSoftWrap(lines[0], lines[1])) {
        return "<h3>" + esc(lines[0]) + "</h3>" + proseHtml(lines.slice(1));
      }
      return proseHtml(lines);
    }).join("");
  }

  function liveStoreUrl(game, id) {
    var href = "";
    (game.stores || []).forEach(function (store) {
      if (store.id === id && store.state === "live" && safeUrl(store.url)) href = store.url;
    });
    return href;
  }

  function livePlayUrl(game) {
    return liveStoreUrl(game, "google_play");
  }

  function liveAppStoreUrl(game) {
    return liveStoreUrl(game, "app_store");
  }

  function playOnlyLive(game) {
    var play = false;
    var otherLive = false;
    (game.stores || []).forEach(function (store) {
      if (store.state !== "live") return;
      if (store.id === "google_play") play = true;
      else otherLive = true;
    });
    return play && !otherLive;
  }

  function badge(game) {
    if (game.status === "live") {
      if (playOnlyLive(game)) {
        return '<span class="badge badge-live"><span class="t-en">Live on Google Play</span><span class="t-zh">已在 Google Play 上线</span></span>';
      }
      return '<span class="badge badge-live"><span class="t-en">Live</span><span class="t-zh">已上线</span></span>';
    }
    return '<span class="badge"><span class="t-en">Coming Soon</span><span class="t-zh">即将推出</span></span>';
  }

  function platformLabel(game) {
    if (game.category === "both") return '<span class="t-en">PC · Steam · Mobile</span><span class="t-zh">PC · Steam · 移动平台</span>';
    if (game.category === "pc") return '<span class="t-en">PC · Steam</span><span class="t-zh">PC · Steam</span>';
    return '<span class="t-en">Mobile</span><span class="t-zh">移动平台</span>';
  }

  function trailerId(game) {
    var id = game && game.trailer && game.trailer.id ? String(game.trailer.id) : "";
    return /^[A-Za-z0-9_-]{11}$/.test(id) ? id : "";
  }

  function trailerBlock(game, variant) {
    var id = trailerId(game);
    if (!id) return "";
    var trailer = game.trailer;
    var labelEn = (trailer.label && trailer.label.en) || "Official Trailer";
    var labelZh = (trailer.label && trailer.label.zh) || "官方预告片";
    var titleEn = (trailer.title && trailer.title.en) || (game.title.en + " — " + labelEn);
    var titleZh = (trailer.title && trailer.title.zh) || (game.title.zh + " — " + labelZh);
    var watch = "https://youtu.be/" + id;
    var poster = "/assets/trailers/" + id + ".jpg";
    var heading = variant === "lead" ? "h2" : "p";
    var watchLink = variant === "lead"
      ? '<p class="trailer-watch"><a href="' + esc(watch) + '" target="_blank" rel="noopener noreferrer"><span class="t-en">Watch on YouTube</span><span class="t-zh">在 YouTube 上观看</span></a></p>'
      : "";
    return '<section class="trailer trailer-' + (variant === "lead" ? "lead" : "compact") + '">' +
      "<" + heading + ' class="trailer-label"><span class="t-en">' + esc(labelEn) + "</span><span class=\"t-zh\">" + esc(labelZh) + "</span></" + heading + ">" +
      '<div class="trailer-frame"><a class="trailer-poster" href="' + esc(watch) + '" data-trailer-id="' + esc(id) + '" target="_blank" rel="noopener noreferrer">' +
      '<img src="' + esc(poster) + '" width="1280" height="720" alt="' + esc(titleEn) + '" data-alt-en="' + esc(titleEn) + '" data-alt-zh="' + esc(titleZh) + '">' +
      '<span class="trailer-play" aria-hidden="true"></span></a></div>' +
      watchLink +
      "</section>";
  }

  function mountTrailer(poster) {
    var id = poster.getAttribute("data-trailer-id") || "";
    if (!/^[A-Za-z0-9_-]{11}$/.test(id)) return;
    var frame = poster.closest(".trailer-frame");
    if (!frame || frame.querySelector("iframe")) return;
    var img = poster.querySelector("img");
    var iframe = document.createElement("iframe");
    iframe.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1";
    iframe.title = img ? img.alt : "Official Trailer";
    iframe.setAttribute("allow", "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share");
    iframe.setAttribute("allowfullscreen", "");
    iframe.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    if (img) {
      iframe.setAttribute("data-title-en", img.getAttribute("data-alt-en") || "");
      iframe.setAttribute("data-title-zh", img.getAttribute("data-alt-zh") || "");
    }
    frame.replaceChildren(iframe);
  }

  function initTrailers() {
    document.addEventListener("click", function (event) {
      var poster = event.target.closest("a.trailer-poster");
      if (!poster) return;
      event.preventDefault();
      mountTrailer(poster);
    });
  }

  function note(en, zh) {
    return '<span class="store-note"><span class="t-en">' + esc(en) + "</span><span class=\"t-zh\">" + esc(zh) + "</span></span>";
  }

  function appStoreSoon(game) {
    var found = null;
    if (!isMobileGame(game)) return null;
    (game.stores || []).forEach(function (store) {
      if (store.id === "app_store" && store.state === "coming_soon" && !safeUrl(store.url)) found = store;
    });
    return found;
  }

  function combinedPlayNote(game) {
    if (!isMobileGame(game)) return "";
    var play = null;
    (game.stores || []).forEach(function (store) {
      if (store.id === "google_play" && store.state !== "live" && !safeUrl(store.url)) play = store;
    });
    if (!play || !play.label || String(play.label.en || "").indexOf("App Store") === -1) return "";
    return note(play.label.en, play.label.zh || play.label.en);
  }

  function appStoreNote(game) {
    var combined = combinedPlayNote(game);
    if (combined) return combined;
    var store = appStoreSoon(game);
    if (!store) return "";
    var en = (store.label && store.label.en) || "App Store Coming Soon";
    var zh = (store.label && store.label.zh) || "App Store 即将上线";
    return note(en, zh);
  }

  function priceNote(game) {
    var price = game && game.price;
    if (!price || !price.en) return "";
    return note(price.en, price.zh || price.en);
  }

  function storeButtons(game) {
    var combined = combinedPlayNote(game);
    return game.stores.map(function (store) {
      if (combined && (store.id === "google_play" || store.id === "app_store")) {
        return store.id === "google_play" ? combined : "";
      }
      if (store.id === "app_store" && store.state === "coming_soon" && !safeUrl(store.url)) {
        return appStoreNote(game);
      }
      var label = '<span class="t-en">' + esc(store.label.en) + "</span><span class=\"t-zh\">" + esc(store.label.zh) + "</span>";
      var href = safeUrl(store.url);
      if (store.state === "live" && href) {
        return '<a class="btn btn-brass" href="' + esc(href) + '" target="_blank" rel="noopener noreferrer">' + label + "</a>";
      }
      return '<span class="btn btn-soon">' + label + "</span>";
    }).join("") + priceNote(game);
  }

  function tags(game) {
    return '<ul class="tag-row">' + game.tags.en.map(function (tag, index) {
      var zh = game.tags.zh[index] || tag;
      return "<li><span class=\"t-en\">" + esc(tag) + "</span><span class=\"t-zh\">" + esc(zh) + "</span></li>";
    }).join("") + "</ul>";
  }

  function isMobileGame(game) {
    return game.category === "mobile" || game.category === "both";
  }

  function storeActionLinks(game, small) {
    var cls = small ? " btn-small" : "";
    var html = "";
    var playHref = livePlayUrl(game);
    var appleHref = liveAppStoreUrl(game);
    if (playHref) {
      var moon = game.slug === "moonlamp-atelier" ? " data-moonlamp-play" : "";
      html += '<a class="btn btn-brass' + cls + '"' + moon + ' href="' + esc(playHref) + '" target="_blank" rel="noopener noreferrer"><span class="t-en">Google Play</span><span class="t-zh">Google Play</span></a>';
    }
    if (appleHref) {
      html += '<a class="btn btn-ghost' + cls + '" href="' + esc(appleHref) + '" target="_blank" rel="noopener noreferrer"><span class="t-en">App Store</span><span class="t-zh">App Store</span></a>';
    }
    html += appStoreNote(game);
    return html;
  }

  function card(game, index) {
    var filters = filtersOf(game).join(" ");
    var feature = game.slug === "calendula-sweets" ? " is-feature" : "";
    var num = String(index + 1).padStart(2, "0");
    var href = safeUrl(game.pagePath);
    var actionsHtml = storeActionLinks(game, true);
    var actions = actionsHtml ? '<div class="card-actions">' + actionsHtml + "</div>" : "";
    return '<article class="game-card' + feature + '" data-filters="' + esc(filters) + '" data-slug="' + esc(game.slug) + '" data-orient="' + esc(game.orientation) + '" id="' + esc(game.slug) + '">' +
      '<a class="card-media" href="' + esc(href) + '"><img src="' + esc(safeUrl(game.hero)) + '" width="' + Number(game.heroWidth) + '" height="' + Number(game.heroHeight) + '" alt="' + esc(game.heroAlt.en) + '" data-alt-en="' + esc(game.heroAlt.en) + '" data-alt-zh="' + esc(game.heroAlt.zh) + '"></a>' +
      '<div class="card-body"><div class="card-kicker"><span class="idx">' + num + "</span>" + badge(game) + '<span class="platform">' + platformLabel(game) + "</span></div>" +
      '<h3><a href="' + esc(href) + '"><span class="t-en">' + esc(game.title.en) + '</span><span class="t-zh">' + esc(game.title.zh) + "</span></a></h3>" +
      '<p class="card-sub"><span class="t-en">' + esc(game.title.zh) + '</span><span class="t-zh">' + esc(game.title.en) + "</span></p>" +
      '<p class="card-tagline"><span class="t-en">' + esc(game.tagline.en) + '</span><span class="t-zh">' + esc(game.tagline.zh) + "</span></p>" +
      tags(game) + actions + "</div></article>";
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
      var feature = cardEl.getAttribute("data-slug") === "calendula-sweets" && ok && (name === "all" || name === "live");
      cardEl.classList.toggle("is-feature", feature);
      if (ok) shown += 1;
    });
    var empty = $("#catalog-empty");
    if (empty) empty.hidden = shown !== 0;
    syncListingTrailers();
  }

  function renderListingTrailers(games) {
    var host = document.getElementById("listing-trailers");
    if (!host) return;
    var blocks = games.filter(function (game) {
      return trailerId(game);
    }).map(function (game) {
      return '<article class="listing-trailer" data-slug="' + esc(game.slug) + '">' +
        '<p class="listing-trailer-game"><a href="' + esc(safeUrl(game.pagePath)) + '"><span class="t-en">' + esc(game.fullTitle.en) + '</span><span class="t-zh">' + esc(game.fullTitle.zh) + "</span></a></p>" +
        trailerBlock(game, "compact") +
        "</article>";
    }).join("");
    host.innerHTML = blocks;
    host.hidden = !blocks;
  }

  function syncListingTrailers() {
    var host = document.getElementById("listing-trailers");
    if (!host) return;
    var any = false;
    var active = document.querySelector(".filter.is-active");
    var filter = active ? active.getAttribute("data-filter") : "all";
    $all(".listing-trailer", host).forEach(function (spot) {
      var slug = spot.getAttribute("data-slug") || "";
      var hide;
      var cardEl = document.querySelector('.game-card[data-slug="' + slug + '"]');
      hide = !cardEl || cardEl.hidden;
      spot.hidden = hide;
      if (!hide) any = true;
    });
    host.hidden = !any;
  }

  function renderCatalog(games) {
    var host = $("#catalog");
    if (!host) return;
    var mobile = games.filter(isMobileGame).sort(function (a, b) {
      return a.order - b.order;
    });
    host.innerHTML = mobile.map(card).join("");
    var trailers = mobile.slice();
    games.forEach(function (game) {
      if (!isMobileGame(game) && trailerId(game)) trailers.push(game);
    });
    renderListingTrailers(trailers);
    syncSpotlight(games);
    var counts = { all: mobile.length, live: 0, soon: 0 };
    mobile.forEach(function (game) {
      var filters = filtersOf(game);
      if (filters.indexOf("live") !== -1) counts.live += 1;
      if (filters.indexOf("soon") !== -1) counts.soon += 1;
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
    var terms = safeUrl(game.termsPath);
    var series = safeUrl(game.seriesPath);
    var shots = game.screenshots.map(function (shot, index) {
      return '<button type="button" class="shot" data-index="' + index + '"><img src="' + esc(safeUrl(shot.src)) + '" width="' + Number(shot.width) + '" height="' + Number(shot.height) + '" alt="' + esc(shot.alt.en) + '" data-alt-en="' + esc(shot.alt.en) + '" data-alt-zh="' + esc(shot.alt.zh) + '"></button>';
    }).join("");
    var heroFigure = '<figure class="detail-hero"><img src="' + esc(safeUrl(game.hero)) + '" width="' + Number(game.heroWidth) + '" height="' + Number(game.heroHeight) + '" alt="' + esc(game.heroAlt.en) + '" data-alt-en="' + esc(game.heroAlt.en) + '" data-alt-zh="' + esc(game.heroAlt.zh) + '"></figure>';
    var leadTrailer = trailerBlock(game, "lead");
    var media = leadTrailer ? '<div class="detail-media">' + leadTrailer + "</div>" : heroFigure;
    var detailClass = esc(game.orientation) + (leadTrailer ? " has-trailer" : "");
    root.innerHTML =
      '<p class="back"><a href="' + backHref + '"><span class="t-en">' + backEn + '</span><span class="t-zh">' + backZh + '</span></a></p>' +
      '<div class="detail ' + detailClass + '"><div class="detail-copy">' +
      '<img class="detail-icon" src="' + esc(safeUrl(game.icon)) + '" width="72" height="72" alt="">' +
      theme +
      '<p class="eyebrow">' + badge(game) + " " + platformLabel(game) + "</p>" +
      "<h1><span class=\"t-en\">" + esc(game.fullTitle.en) + "</span><span class=\"t-zh\">" + esc(game.fullTitle.zh) + "</span></h1>" +
      '<p class="alt-name"><span class="t-en">' + esc(game.fullTitle.zh) + '</span><span class="t-zh">' + esc(game.fullTitle.en) + "</span></p>" +
      '<p class="lede"><span class="t-en">' + esc(game.subtitle.en) + '</span><span class="t-zh">' + esc(game.subtitle.zh) + "</span></p>" +
      tags(game) +
      '<div class="store-row">' + storeButtons(game) + "</div>" +
      '<p class="detail-links"><a href="' + esc(privacy) + '"><span class="t-en">Privacy policy</span><span class="t-zh">隐私政策</span></a>' +
      (terms ? '<a href="' + esc(terms) + '"><span class="t-en">Terms of use</span><span class="t-zh">使用条款</span></a>' : "") +
      '<a href="/support/"><span class="t-en">Support</span><span class="t-zh">支持</span></a>' +
      (series ? '<a href="' + esc(series) + '"><span class="t-en">Series page</span><span class="t-zh">系列页面</span></a>' : "") +
      "</p></div>" + media + "</div>" +
      '<div class="detail-body"><div class="t-en synopsis">' + renderCopy(game.description.en) + '</div><div class="t-zh synopsis">' + renderCopy(game.description.zh) + "</div></div>" +
      '<h2 class="gallery-title"><span class="t-en">Screenshots</span><span class="t-zh">画面</span></h2><div class="gallery">' + shots + "</div>";
    bindGallery(root, game.screenshots);
    syncGameJsonLd(game);
    syncChrome();
  }

  function syncGameJsonLd(game) {
    var play = livePlayUrl(game);
    var apple = liveAppStoreUrl(game);
    var videoId = trailerId(game);
    var node = document.getElementById("game-jsonld");
    if (!play && !apple && !videoId && !node) return;
    var desc = String((game.tagline && game.tagline.en) || "").trim();
    if (play && desc.indexOf("Google Play") === -1) desc += " Available now on Google Play.";
    if (apple && desc.indexOf("App Store") === -1) desc += " Available now on the App Store.";
    var data = {
      "@context": "https://schema.org",
      "@type": "MobileApplication",
      "name": game.title.en,
      "alternateName": game.title.zh,
      "description": desc,
      "url": "https://primeleague.net" + game.pagePath,
      "image": "https://primeleague.net" + game.hero,
      "applicationCategory": "GameApplication",
      "operatingSystem": apple ? "Android, iOS" : "Android",
      "author": {
        "@type": "Organization",
        "name": "PRIME LEAGUE LLC",
        "email": "info@primeleague.net",
        "address": {
          "@type": "PostalAddress",
          "addressLocality": "Arcadia",
          "addressRegion": "CA",
          "addressCountry": "US"
        }
      }
    };
    if (play) {
      data.installUrl = play;
      data.downloadUrl = play;
      data.sameAs = apple ? [play, apple] : play;
    } else if (apple) {
      data.installUrl = apple;
      data.downloadUrl = apple;
      data.sameAs = apple;
    }
    if (videoId) {
      var videoTitle = (game.trailer.title && game.trailer.title.en) || (game.title.en + " — Official Trailer");
      data.trailer = {
        "@type": "VideoObject",
        "name": videoTitle,
        "embedUrl": "https://www.youtube-nocookie.com/embed/" + videoId,
        "url": "https://youtu.be/" + videoId
      };
    }
    if (!node) {
      node = document.createElement("script");
      node.id = "game-jsonld";
      node.type = "application/ld+json";
      document.head.appendChild(node);
    }
    node.textContent = JSON.stringify(data, null, 2);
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

  function prefersReduced() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  function initHeaderScroll() {
    var header = document.querySelector(".site-header");
    if (!header) return;
    function onScroll() { header.classList.toggle("is-scrolled", window.scrollY > 12); }
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  function initReveals() {
    var nodes = $all("[data-reveal]");
    if (!nodes.length) return;
    if (prefersReduced() || !("IntersectionObserver" in window)) {
      nodes.forEach(function (node) { node.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });
    nodes.forEach(function (node, index) {
      node.style.transitionDelay = (index * 70) + "ms";
      io.observe(node);
    });
  }

  function initAmbient() {
    var canvas = document.getElementById("ambient");
    if (!canvas) {
      canvas = document.createElement("canvas");
      canvas.id = "ambient";
      canvas.setAttribute("aria-hidden", "true");
      document.body.prepend(canvas);
    }
    var ctx = canvas.getContext("2d");
    if (!ctx) return;
    var pointer = { x: 0.5, y: 0.4 };
    var dots = [];
    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(window.innerWidth * dpr);
      canvas.height = Math.floor(window.innerHeight * dpr);
      canvas.style.width = window.innerWidth + "px";
      canvas.style.height = window.innerHeight + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function seed() {
      dots = [];
      var count = 70;
      for (var i = 0; i < count; i++) {
        dots.push({
          x: Math.random(),
          y: Math.random(),
          r: 0.6 + Math.random() * 1.6,
          v: 0.00008 + Math.random() * 0.00025,
          a: 0.15 + Math.random() * 0.35
        });
      }
    }
    function frame() {
      var w = window.innerWidth;
      var h = window.innerHeight;
      var depth = Math.min(1, window.scrollY / Math.max(1, document.body.scrollHeight - h));
      var light = document.documentElement.getAttribute("data-theme") === "light";
      ctx.clearRect(0, 0, w, h);
      if (light) {
        var wash = ctx.createRadialGradient(pointer.x * w, pointer.y * h * 0.6, 40, pointer.x * w, pointer.y * h, Math.max(w, h) * 0.55);
        wash.addColorStop(0, "rgba(99, 112, 196, 0.07)");
        wash.addColorStop(0.45, "rgba(212, 175, 110, 0.05)");
        wash.addColorStop(1, "rgba(255,255,255,0)");
        ctx.fillStyle = wash;
        ctx.fillRect(0, 0, w, h);
      }
      ctx.strokeStyle = light
        ? "rgba(15,23,42," + (0.045 + depth * 0.02) + ")"
        : "rgba(244,239,230," + (0.035 + depth * 0.02) + ")";
      ctx.lineWidth = 1;
      var gap = 88;
      var ox = (pointer.x - 0.5) * 18;
      var oy = (pointer.y - 0.5) * 12;
      for (var x = -gap; x < w + gap; x += gap) {
        ctx.beginPath();
        ctx.moveTo(x + ox, 0);
        ctx.lineTo(x + ox, h);
        ctx.stroke();
      }
      for (var y = -gap; y < h + gap; y += gap) {
        ctx.beginPath();
        ctx.moveTo(0, y + oy);
        ctx.lineTo(w, y + oy);
        ctx.stroke();
      }
      dots.forEach(function (dot, i) {
        if (!prefersReduced()) dot.y -= dot.v;
        if (dot.y < 0) dot.y += 1;
        var px = dot.x * w + (pointer.x - 0.5) * 24;
        var py = dot.y * h + (pointer.y - 0.5) * 16;
        ctx.beginPath();
        if (light) {
          var hue = i % 3 === 0 ? "79, 92, 184" : (i % 3 === 1 ? "168, 124, 48" : "71, 85, 105");
          ctx.fillStyle = "rgba(" + hue + "," + Math.min(0.55, dot.a + 0.12) + ")";
        } else {
          ctx.fillStyle = "rgba(224,178,106," + dot.a + ")";
        }
        ctx.arc(px, py, dot.r, 0, Math.PI * 2);
        ctx.fill();
      });
    }
    resize();
    seed();
    frame();
    window.addEventListener("resize", function () { resize(); frame(); });
    window.addEventListener("pointermove", function (event) {
      pointer.x = event.clientX / window.innerWidth;
      pointer.y = event.clientY / window.innerHeight;
    }, { passive: true });
    if (!prefersReduced()) {
      (function loop() {
        frame();
        window.requestAnimationFrame(loop);
      })();
    }
  }

  function initHeroSpot() {
    var hero = document.querySelector(".scene-hero");
    if (!hero) return;
    function setSpot(name) {
      hero.setAttribute("data-spot", name);
      $all("[data-spot-panel]", hero).forEach(function (panel) {
        panel.classList.toggle("is-on", panel.getAttribute("data-spot-panel") === name);
      });
      $all("[data-set-spot]", hero).forEach(function (btn) {
        var on = btn.getAttribute("data-set-spot") === name;
        btn.classList.toggle("is-on", on);
        btn.setAttribute("aria-selected", on ? "true" : "false");
      });
    }
    hero.addEventListener("click", function (event) {
      var btn = event.target.closest("[data-set-spot]");
      if (!btn) return;
      setSpot(btn.getAttribute("data-set-spot"));
    });
  }

  var PILLARS = {
    scout: {
      en: "Find the next voice before the timeline does. Royalmade is a talent agency where scouting is the opening move.",
      zh: "在热搜之前找到下一个名字。《顶流制造》里，发掘创作者是开局的第一步。"
    },
    hype: {
      en: "Headlines, viral moments, and the story the internet repeats. Steer the hype instead of chasing it.",
      zh: "热搜、风潮，以及全网反复转发的那条故事。操盘热度，而不是追着热度跑。"
    },
    crown: {
      en: "Take rising talent and put them at the center of the culture. That is how a creator becomes a megastar.",
      zh: "把正在上升的人才推到文化舞台正中。创作者就是这样成为网络顶流的。"
    }
  };

  function initRoyalmadeLab() {
    var lab = document.querySelector(".rm-lab");
    if (!lab) return;
    var stage = lab.querySelector(".rm-stage");
    function setFig(name) {
      stage.setAttribute("data-fig", name);
      $all(".rm-figure", lab).forEach(function (img) {
        img.classList.toggle("is-on", img.getAttribute("data-fig") === name);
      });
      $all("[data-set-fig]", lab).forEach(function (btn) {
        btn.classList.toggle("is-on", btn.getAttribute("data-set-fig") === name);
      });
    }
    function setPillar(name) {
      var copy = PILLARS[name] || PILLARS.scout;
      var blurb = document.getElementById("rm-blurb");
      if (blurb) {
        blurb.innerHTML = '<span class="t-en">' + esc(copy.en) + '</span><span class="t-zh">' + esc(copy.zh) + "</span>";
      }
      $all("[data-pillar]", lab).forEach(function (btn) {
        btn.classList.toggle("is-on", btn.getAttribute("data-pillar") === name);
      });
    }
    lab.addEventListener("click", function (event) {
      var fig = event.target.closest("[data-set-fig]");
      if (fig) setFig(fig.getAttribute("data-set-fig"));
      var pillar = event.target.closest("[data-pillar]");
      if (pillar) setPillar(pillar.getAttribute("data-pillar"));
    });
    stage.addEventListener("pointermove", function (event) {
      if (prefersReduced()) return;
      var rect = stage.getBoundingClientRect();
      var x = (event.clientX - rect.left) / rect.width - 0.5;
      var y = (event.clientY - rect.top) / rect.height - 0.5;
      var on = stage.querySelector(".rm-figure.is-on");
      if (on) on.style.transform = "translate3d(" + (x * 16) + "px," + (y * 10) + "px,0)";
    });
    stage.addEventListener("pointerleave", function () {
      var on = stage.querySelector(".rm-figure.is-on");
      if (on) on.style.transform = "";
    });
    setFig("hawol");
    setPillar("scout");
  }

  var RAIL_GLOW = {
    "calendula-sweets": "rgba(220, 140, 160, 0.4)",
    "funny-farm-heist": "rgba(90, 180, 90, 0.35)",
    "dawn-market": "rgba(230, 170, 90, 0.4)",
    "lantern-loop": "rgba(120, 90, 210, 0.4)",
    "quilt-blocks": "rgba(220, 110, 90, 0.38)",
    "tea-garden-tiles": "rgba(90, 160, 120, 0.38)",
    "lighthouse-keep": "rgba(80, 120, 190, 0.4)",
    "tide-pawn": "rgba(80, 140, 160, 0.4)",
    "moonlamp-atelier": "rgba(224, 160, 70, 0.45)",
    "squad-z": "rgba(80, 200, 140, 0.35)",
    "royalmade-megastar": "rgba(224, 178, 106, 0.4)"
  };

  function initMobileRail(games) {
    var viewport = document.getElementById("mobile-rail");
    var dock = document.getElementById("mobile-dock");
    if (!viewport || !dock) return;
    var mobile = games.filter(isMobileGame);
    var index = 0;
    function playLink(game) {
      return storeActionLinks(game, true);
    }
    function render() {
      var game = mobile[index];
      viewport.innerHTML = '<article class="rail-card" style="--glow:' + (RAIL_GLOW[game.slug] || "rgba(224,178,106,0.2)") + '">' +
        '<img class="rail-art" data-orient="' + esc(game.orientation) + '" width="' + Number(game.heroWidth) + '" height="' + Number(game.heroHeight) + '" src="' + esc(safeUrl(game.hero)) + '" alt="' + esc(game.heroAlt.en) + '" data-alt-en="' + esc(game.heroAlt.en) + '" data-alt-zh="' + esc(game.heroAlt.zh) + '">' +
        '<div class="rail-copy"><div class="card-kicker">' + badge(game) + '<span class="platform">' + platformLabel(game) + '</span></div>' +
        '<h3><span class="t-en">' + esc(game.title.en) + '</span><span class="t-zh">' + esc(game.title.zh) + '</span></h3>' +
        '<p class="card-sub"><span class="t-en">' + esc(game.title.zh) + '</span><span class="t-zh">' + esc(game.title.en) + '</span></p>' +
        '<p class="card-tagline"><span class="t-en">' + esc(game.tagline.en) + '</span><span class="t-zh">' + esc(game.tagline.zh) + '</span></p>' +
        '<div class="hero-actions">' + playLink(game) +
        '<a class="btn btn-ghost btn-small" href="' + esc(safeUrl(game.pagePath)) + '"><span class="t-en">Details</span><span class="t-zh">详情</span></a></div></div></article>';
      dock.innerHTML = mobile.map(function (item, i) {
        return '<button type="button" class="dock-pill' + (i === index ? " is-on" : "") + '" data-dock="' + i + '"><img src="' + esc(safeUrl(item.icon)) + '" alt=""><span class="t-en">' + esc(item.title.en) + '</span><span class="t-zh">' + esc(item.title.zh) + "</span></button>";
      }).join("");
      syncChrome();
      var card = viewport.querySelector(".rail-card");
      if (!card || prefersReduced()) return;
      card.addEventListener("pointermove", function (event) {
        var rect = card.getBoundingClientRect();
        var x = (event.clientX - rect.left) / rect.width;
        var y = (event.clientY - rect.top) / rect.height;
        card.style.setProperty("--mx", (x * 100) + "%");
        card.style.setProperty("--my", (y * 100) + "%");
        card.style.transform = "perspective(1000px) rotateY(" + ((x - 0.5) * 8) + "deg) rotateX(" + ((0.5 - y) * 6) + "deg)";
      });
      card.addEventListener("pointerleave", function () { card.style.transform = ""; });
    }
    function step(delta) {
      index = (index + delta + mobile.length) % mobile.length;
      render();
    }
    document.querySelectorAll("[data-rail]").forEach(function (btn) {
      btn.addEventListener("click", function () { step(btn.getAttribute("data-rail") === "next" ? 1 : -1); });
    });
    dock.addEventListener("click", function (event) {
      var pill = event.target.closest("[data-dock]");
      if (!pill) return;
      index = Number(pill.getAttribute("data-dock"));
      render();
    });
    var drag = null;
    viewport.addEventListener("pointerdown", function (event) { drag = event.clientX; });
    viewport.addEventListener("pointerup", function (event) {
      if (drag == null) return;
      var dx = event.clientX - drag;
      if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
      drag = null;
    });
    render();
  }

  function initTiltCards(root) {
    if (prefersReduced()) return;
    (root || document).querySelectorAll(".game-card").forEach(function (card) {
      card.addEventListener("pointermove", function (event) {
        var rect = card.getBoundingClientRect();
        var x = (event.clientX - rect.left) / rect.width - 0.5;
        var y = (event.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = "perspective(900px) rotateY(" + (x * 7) + "deg) rotateX(" + (-y * 6) + "deg)";
      });
      card.addEventListener("pointerleave", function () { card.style.transform = ""; });
    });
  }

  initAmbient();
  initHeaderScroll();
  initReveals();
  initHeroSpot();
  initRoyalmadeLab();

  initTrailers();
  initNav();
  initLang();
  initYear();

  if ($("#catalog") || $("#mobile-rail") || document.body.getAttribute("data-page") === "game") {
    loadGames().then(function (games) {
      renderCatalog(games);
      if ($("#mobile-rail")) initMobileRail(games);
      if (document.body.getAttribute("data-page") === "game") renderGame(games);
      initTiltCards(document);
    }).catch(function () {
      showCatalogError();
    });
  }
})();
