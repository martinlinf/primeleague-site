#!/usr/bin/env python3
"""Stamp shared chrome onto the secondary pages and restyle legal pages.

Legal articles are copied from the pre-redesign snapshot. The only textual
edit on the general policy is making game-policy links root-absolute so
/privacy and /privacy/ both resolve.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = Path("/tmp/legal-snapshot")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
HEADER = re.search(r"<!--HEADER-->\n([\s\S]*?)<!--/HEADER-->", INDEX).group(1)
FOOTER = re.search(r"<!--FOOTER-->\n([\s\S]*?)<!--/FOOTER-->", INDEX).group(1)
GAMES = json.loads((ROOT / "data" / "games.json").read_text(encoding="utf-8"))["games"]

LANG = """<script>
    (function () {
      try {
        var q = new URLSearchParams(location.search).get("lang");
        var stored = localStorage.getItem("pl-lang");
        var lang = q === "zh" || q === "en" ? q : (stored === "zh" ? "zh" : "en");
        if (q === "zh" || q === "en") localStorage.setItem("pl-lang", q);
        document.documentElement.lang = lang;
        var tq = new URLSearchParams(location.search).get("theme");
        var tstored = localStorage.getItem("pl-theme");
        var theme = tq === "light" || tq === "dark" ? tq : (tstored === "light" ? "light" : "dark");
        if (tq === "light" || tq === "dark") localStorage.setItem("pl-theme", tq);
        document.documentElement.setAttribute("data-theme", theme);
      } catch (err) {
        document.documentElement.lang = "en";
        document.documentElement.setAttribute("data-theme", "dark");
      }
    })();
  </script>"""


def header(active: str | None) -> str:
    block = HEADER
    if active:
        block = block.replace(
            f'<a data-nav="{active}" href="',
            f'<a data-nav="{active}" aria-current="page" href="',
            1,
        )
    return block


def page(title: str, description: str, canonical: str, body: str, active: str | None, og_image: str = "https://primeleague.net/og-image.png") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#0e0d0b">
  <link rel="canonical" href="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_US">
  <meta property="og:locale:alternate" content="zh_CN">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/styles.css">
  {LANG}
</head>
<body>
  <a class="skip" href="#main"><span class="t-en">Skip to content</span><span class="t-zh">跳到正文</span></a>
  {header(active)}
  <main id="main">
{body}
  </main>
  {FOOTER}
  <script src="/config.js"></script>
  <script src="/main.js"></script>
</body>
</html>
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


CONTACT = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Support &amp; partnerships</span><span class="t-zh">玩家支持与商务合作</span></p>
        <h1><span class="t-en">Player support, press, and partnerships.</span><span class="t-zh">玩家支持、媒体与全球合作。</span></h1>
        <p class="lede"><span class="t-en">For player support, press inquiries, and global publishing partnerships, write to info@primeleague.net. We aim to reply within a few business days.</span><span class="t-zh">玩家支持、媒体问询，以及全球发行合作，请发送至 info@primeleague.net。我们会尽量在几个工作日内回复。</span></p>
      </div>
    </header>
    <section class="section" style="padding-top:28px">
      <div class="wrap">
        <div class="visit">
          <div>
            <a class="mail" href="mailto:info@primeleague.net" data-email>info@primeleague.net</a>
            <p><span class="t-en">Include the game’s name, your device, and what you expected to happen.</span><span class="t-zh">请写上游戏名称、设备，以及你预期会发生的情况。</span></p>
          </div>
          <a class="btn btn-ghost" href="/support/"><span class="t-en">Read the FAQ</span><span class="t-zh">查看常见问题</span></a>
        </div>
        <ul class="fact-row" style="margin-top:36px">
          <li><span><span class="t-en">Company</span><span class="t-zh">公司</span></span>PRIME LEAGUE LLC</li>
          <li><span><span class="t-en">Home</span><span class="t-zh">所在地</span></span><span class="t-en">Arcadia, California</span><span class="t-zh">加利福尼亚州阿卡迪亚</span></li>
          <li><span><span class="t-en">Web</span><span class="t-zh">网站</span></span><a href="https://primeleague.net">primeleague.net</a></li>
          <li><span><span class="t-en">Email</span><span class="t-zh">邮箱</span></span><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a></li>
        </ul>
      </div>
    </section>
"""

SUPPORT = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Support &amp; partnerships</span><span class="t-zh">玩家支持与商务合作</span></p>
        <h1><span class="t-en">Player support, press, and partnerships.</span><span class="t-zh">玩家支持、媒体与全球合作。</span></h1>
        <p class="lede"><span class="t-en">For player support, press inquiries, and global publishing partnerships: info@primeleague.net.</span><span class="t-zh">玩家支持、媒体问询，以及全球发行合作：info@primeleague.net。</span></p>
      </div>
    </header>
    <section class="section" style="padding-top:12px">
      <div class="wrap faq">
        <details open>
          <summary><span class="t-en">How do I reach PRIME LEAGUE?</span><span class="t-zh">如何联系 PRIME LEAGUE？</span></summary>
          <p class="t-en">Email <a href="mailto:info@primeleague.net">info@primeleague.net</a> for player support, press, and global publishing partnerships.</p>
          <p class="t-zh">玩家支持、媒体与全球发行合作，请发送邮件至 <a href="mailto:info@primeleague.net">info@primeleague.net</a>。</p>
        </details>
        <details>
          <summary><span class="t-en">A game is misbehaving. What should I include?</span><span class="t-zh">游戏出现问题，邮件里要写什么？</span></summary>
          <p class="t-en">The game’s name, your device model, the operating system version, and a short description of what happened. A screenshot helps when the screen itself is the problem.</p>
          <p class="t-zh">请写上游戏名称、设备型号、系统版本，以及发生了什么。如果问题出在画面上，附一张截图会很有帮助。</p>
        </details>
        <details>
          <summary><span class="t-en">Where are the privacy policies?</span><span class="t-zh">隐私政策在哪里？</span></summary>
          <p class="t-en">The company policy is at <a href="/privacy">primeleague.net/privacy</a>. Each mobile game also has its own page, linked from that game and from the policy itself.</p>
          <p class="t-zh">公司总政策在 <a href="/privacy">primeleague.net/privacy</a>。每款移动游戏另有单独页面，可从该游戏页面和总政策进入。</p>
        </details>
        <details>
          <summary><span class="t-en">Who handles a purchase made inside a game?</span><span class="t-zh">游戏内的购买由谁处理？</span></summary>
          <p class="t-en">Google Play, the App Store, or Steam processes the payment. The game’s privacy policy explains what PRIME LEAGUE LLC does and does not receive. For a charge you do not recognize, start with that store’s purchase history, then write to us if you still need a hand.</p>
          <p class="t-zh">付款由 Google Play、App Store 或 Steam 处理。该游戏的隐私政策说明了 PRIME LEAGUE LLC 会收到什么、不会收到什么。如果有一笔你不认识的扣款，请先查看对应商店的购买记录；仍然需要协助时，再写信给我们。</p>
        </details>
        <details>
          <summary><span class="t-en">When do Coming Soon games launch?</span><span class="t-zh">“即将推出”的游戏什么时候上线？</span></summary>
          <p class="t-en">This site updates when a store page goes live. Royalmade: Megastar is the flagship PC title, coming to Steam, and is live on Google Play. Seven mobile games are live on Google Play and the App Store. Tide Pawn, Moonlamp Atelier, Squad Z: Zombie Squad, and Royalmade: Megastar are live on Google Play, with the App Store Coming Soon.</p>
          <p class="t-zh">商店页面上线时，本站会同步更新。《顶流制造》是面向 Steam 的 PC 旗舰大作，并已在 Google Play 上线。七款移动游戏已在 Google Play 与 App Store 上线。《涨潮当铺》《月灯工坊》《Squad Z: Zombie Squad》与《顶流制造》已在 Google Play 上线，App Store 即将上线。</p>
        </details>
        <details>
          <summary><span class="t-en">Can I read the site in Chinese?</span><span class="t-zh">网站可以切换成中文吗？</span></summary>
          <p class="t-en">Yes. Use the EN / 中文 switch in the header. Your choice is remembered in this browser. You can also open any page with <span lang="en">?lang=zh</span> or <span lang="en">?lang=en</span>. Game privacy policies stay in English, matching the text filed with the stores.</p>
          <p class="t-zh">可以。使用页眉的 EN / 中文 开关，选择会保存在这台浏览器里。也可以在任意页面地址后加上 ?lang=zh 或 ?lang=en。游戏隐私政策保持英文，与提交给商店的文本一致。</p>
        </details>
      </div>
    </section>
"""

TERMS = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Terms</span><span class="t-zh">条款</span></p>
        <h1><span class="t-en">Terms of use.</span><span class="t-zh">使用条款。</span></h1>
        <p class="date">December 12, 2026</p>
        <p class="legal-note"><span class="t-en">These terms cover primeleague.net and the way we describe our games here.</span><span class="t-zh">这些条款适用于 primeleague.net，以及我们在此介绍游戏的方式。</span></p>
      </div>
    </header>
    <section class="section" style="padding-top:8px">
      <div class="wrap">
        <article class="prose t-en">
          <h2>1. Who we are</h2>
          <p>This website is operated by <strong>PRIME LEAGUE LLC</strong>, based in Arcadia, California, United States. You can reach us at <a href="mailto:info@primeleague.net">info@primeleague.net</a>.</p>
          <h2>2. The site</h2>
          <p>The site presents PRIME LEAGUE games. Store buttons leave this site for Google Play, the App Store, or Steam. A “Coming Soon” label means that store listing is not available yet. Availability can change, and this site is updated when a listing goes live.</p>
          <h2>3. Games and purchases</h2>
          <p>Games are licensed, not sold, under the terms of the store that distributes them. Payments, refunds, and subscriptions — if a game offers any — are handled by that store. This website does not take payment.</p>
          <h2>4. Intellectual property</h2>
          <p>The PRIME LEAGUE name, the studio monogram, and the game names, artwork, and text on this site are owned by PRIME LEAGUE LLC or used with permission. You may share links to our pages. Please don’t copy the artwork or present our games as your own.</p>
          <h2>5. Acceptable use</h2>
          <p>Don’t misuse the site: no attempts to disrupt it, scrape it in a way that degrades service for others, or use it to send unlawful or misleading communications.</p>
          <h2>6. Disclaimer</h2>
          <p>The site and its contents are provided as available. We work to keep the catalog accurate, and we don’t promise that a Coming Soon game will launch on a particular day or in a particular region. To the extent the law allows, PRIME LEAGUE LLC is not liable for indirect or consequential losses arising from use of the site.</p>
          <h2>7. Privacy</h2>
          <p>Our <a href="/privacy">Privacy Policy</a> explains how we handle information. Game-specific policies are linked from each mobile game.</p>
          <h2>8. Changes</h2>
          <p>We may update these terms by posting a new version on this page with a new date.</p>
          <h2>9. Contact</h2>
          <p class="card">PRIME LEAGUE LLC<br>Arcadia, California<br>United States<br>Email: <a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a></p>
        </article>
        <article class="prose t-zh" lang="zh">
          <h2>1. 我们是谁</h2>
          <p>本网站由 <strong>PRIME LEAGUE LLC</strong> 运营，位于美国加利福尼亚州阿卡迪亚。联系邮箱：<a href="mailto:info@primeleague.net">info@primeleague.net</a>。</p>
          <h2>2. 关于本网站</h2>
          <p>本站介绍 PRIME LEAGUE 的游戏。商店按钮会离开本站，前往 Google Play、App Store 或 Steam。“即将推出”表示该商店页面尚未开放。上线范围可能变化；商店页面开放后，本站会同步更新。</p>
          <h2>3. 游戏与购买</h2>
          <p>游戏依据其发行商店的条款授权使用。付款、退款以及游戏若提供的任何订阅，均由该商店处理。本网站不收款。</p>
          <h2>4. 知识产权</h2>
          <p>PRIME LEAGUE 名称、工作室标志，以及本站上的游戏名称、美术和文字，归 PRIME LEAGUE LLC 所有或已获授权使用。欢迎分享本站链接。请不要复制美术资源，或把我们的游戏说成你的作品。</p>
          <h2>5. 合理使用</h2>
          <p>请不要滥用本站：不要试图中断网站、以影响他人访问的方式抓取内容，或利用本站发送违法或误导性的信息。</p>
          <h2>6. 声明</h2>
          <p>本站及其内容按现况提供。我们努力让目录保持准确，但不承诺“即将推出”的游戏会在某一天或某一地区上线。在法律允许的范围内，对于因使用本站而产生的间接或后果性损失，PRIME LEAGUE LLC 不承担责任。</p>
          <h2>7. 隐私</h2>
          <p>我们的<a href="/privacy">隐私政策</a>说明了我们如何处理信息。各款手游另有单独政策，可从游戏页面进入。</p>
          <h2>8. 变更</h2>
          <p>我们可能更新这些条款，并在本页公布新版本和新的日期。</p>
          <h2>9. 联系</h2>
          <p class="card">PRIME LEAGUE LLC<br>加利福尼亚州阿卡迪亚<br>美国<br>邮箱：<a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a></p>
        </article>
      </div>
    </section>
"""

CATALOG = """
    <header class="page-hero">
      <div class="wrap-wide">
        <p class="eyebrow"><span class="t-en">Games</span><span class="t-zh">游戏库</span></p>
        <h1><span class="t-en">Two lines. One catalog.</span><span class="t-zh">两条产品线，同一游戏库。</span></h1>
        <p class="lede"><span class="t-en">The PC flagship stands apart from the mobile portfolio.</span><span class="t-zh">PC 旗舰与移动作品分开展示。</span></p>
      </div>
    </header>
    <section class="section" style="padding-top:12px">
      <div class="wrap flagship-banner">
        <p class="eyebrow"><span class="t-en">PC / Steam flagship</span><span class="t-zh">PC / Steam 旗舰</span></p>
        <h2><span class="t-en">Royalmade: Megastar</span><span class="t-zh">顶流制造</span></h2>
        <p class="lede"><span class="t-en">Build the Next Internet Megastar. Coming to Steam.</span><span class="t-zh">打造网络明星。即将登陆 Steam。</span></p>
        <a class="btn btn-brass" href="/games/royalmade-megastar/"><span class="t-en">Open the flagship</span><span class="t-zh">打开旗舰页</span></a>
      </div>
    </section>
    <section class="section" id="mobile" style="padding-top:10px">
      <div class="wrap-wide">
        <div class="filters" role="toolbar" aria-label="Filter mobile games">
          <button class="filter is-active" type="button" data-filter="all" aria-pressed="true"><span class="t-en">All</span><span class="t-zh">全部</span> <span class="count" data-count="all"></span></button>
          <button class="filter" type="button" data-filter="live" aria-pressed="false"><span class="t-en">Live Now</span><span class="t-zh">现已上线</span> <span class="count" data-count="live"></span></button>
          <button class="filter" type="button" data-filter="soon" aria-pressed="false"><span class="t-en">Coming Soon</span><span class="t-zh">即将推出</span> <span class="count" data-count="soon"></span></button>
        </div>
        <div id="catalog" class="catalog" aria-live="polite"></div>
        <p id="catalog-empty" class="catalog-empty" hidden><span class="t-en">Nothing in this filter yet.</span><span class="t-zh">这个筛选下暂时没有作品。</span></p>
      </div>
    </section>
"""

MISSING = """
    <header class="page-hero">
      <div class="wrap miss">
        <p class="eyebrow">404</p>
        <h1><span class="t-en">This page isn’t on the shelf.</span><span class="t-zh">这一页不在架上。</span></h1>
        <p class="lede"><span class="t-en">The link may have changed. The catalog is still here.</span><span class="t-zh">链接可能已经变更。作品目录还在。</span></p>
        <div class="hero-actions">
          <a class="btn btn-brass" href="/"><span class="t-en">Back home</span><span class="t-zh">回到首页</span></a>
          <a class="btn btn-ghost" href="/#royalmade"><span class="t-en">Royalmade</span><span class="t-zh">顶流制造</span></a>
        </div>
      </div>
    </header>
"""


def legal_bits(path: Path) -> tuple[str, str, str, str]:
    text = path.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", text).group(1)
    description = re.search(r'<meta name="description" content="(.*?)">', text).group(1)
    h1 = re.search(r"<h1>(.*?)</h1>", text).group(1)
    date = re.search(r"<p>(Last updated: [^<]+)</p>", text).group(1)
    toc = re.search(r'<nav class="toc"[\s\S]*?</nav>', text).group(0)
    article = re.search(r'<article class="prose">[\s\S]*?</article>', text).group(0)
    return title, description, h1, date, toc, article


def legal_body(h1: str, date: str, toc: str, article: str) -> str:
    note_en = "This policy is provided in English, matching the text filed with the stores."
    note_zh = "本政策以英文提供，与提交给应用商店的文本一致。"
    return f"""
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Legal</span><span class="t-zh">法律信息</span></p>
        <h1>{h1}</h1>
        <p class="date">{date}</p>
        <p class="legal-note"><span class="t-en">{note_en}</span><span class="t-zh">{note_zh}</span></p>
      </div>
    </header>
    <div class="wrap legal-layout">
      {toc}
      {article}
    </div>
"""


STUDIO = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Studio &amp; technology</span><span class="t-zh">工作室与技术</span></p>
        <h1><span class="t-en">Multi-platform engineering for a global audience.</span><span class="t-zh">面向全球的多平台研发。</span></h1>
        <p class="lede"><span class="t-en">PRIME LEAGUE LLC develops and publishes original 2D and 3D games for PC, Steam, iOS, and Android from Arcadia, California.</span><span class="t-zh">PRIME LEAGUE LLC 在加利福尼亚州阿卡迪亚研发并发行原创 2D 与 3D 游戏，覆盖 PC、Steam、iOS 与 Android。</span></p>
      </div>
    </header>
    <section class="section" style="padding-top:10px">
      <div class="wrap cap-grid">
        <article>
          <span>01</span>
          <h3><span class="t-en">Multi-platform pipeline</span><span class="t-zh">多平台管线</span></h3>
          <p><span class="t-en">One studio pipeline feeds PC, iOS, and Android builds, then ships through Steam, Google Play, and the App Store.</span><span class="t-zh">同一条研发管线产出 PC、iOS 与 Android 版本，再经 Steam、Google Play 与 App Store 发行。</span></p>
        </article>
        <article>
          <span>02</span>
          <h3><span class="t-en">Original 2D and 3D</span><span class="t-zh">原创 2D 与 3D</span></h3>
          <p><span class="t-en">From lantern physics to talent-agency simulation, the worlds, systems, and presentation are built in-house.</span><span class="t-zh">从灯笼物理到艺人经纪模拟，世界观、系统与表现都由团队自主完成。</span></p>
        </article>
        <article>
          <span>03</span>
          <h3><span class="t-en">Global localization</span><span class="t-zh">全球本地化</span></h3>
          <p><span class="t-en">Releases are prepared for players in multiple languages, including English and Simplified Chinese.</span><span class="t-zh">作品面向多语言玩家准备发行，包括英文与简体中文。</span></p>
        </article>
        <article>
          <span>04</span>
          <h3><span class="t-en">Live operations</span><span class="t-zh">上线与支持</span></h3>
          <p><span class="t-en">Store launches, player support, and press all route through info@primeleague.net.</span><span class="t-zh">商店上线、玩家支持与媒体合作，统一通过 info@primeleague.net。</span></p>
        </article>
      </div>
      <div class="wrap" style="margin-top:36px">
        <ul class="fact-row">
          <li><span><span class="t-en">Company</span><span class="t-zh">公司</span></span>PRIME LEAGUE LLC</li>
          <li><span><span class="t-en">Headquarters</span><span class="t-zh">所在地</span></span><span class="t-en">Arcadia, California</span><span class="t-zh">加利福尼亚州阿卡迪亚</span></li>
          <li><span><span class="t-en">Platforms</span><span class="t-zh">平台</span></span>PC / Steam · iOS · Android</li>
          <li><span><span class="t-en">Email</span><span class="t-zh">邮箱</span></span><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a></li>
        </ul>
      </div>
    </section>
"""

def google_play_url(game: dict) -> str | None:
    for store in game.get("stores") or []:
        if store.get("id") == "google_play" and store.get("state") == "live" and store.get("url"):
            return store["url"]
    return None


def game_json_ld(game: dict, description: str, play: str) -> str:
    payload = {
        "@context": "https://schema.org",
        "@type": "MobileApplication",
        "name": game["title"]["en"],
        "alternateName": game["title"]["zh"],
        "description": description,
        "url": f"https://primeleague.net/games/{game['slug']}/",
        "image": "https://primeleague.net" + game["hero"],
        "applicationCategory": "GameApplication",
        "operatingSystem": "Android",
        "installUrl": play,
        "downloadUrl": play,
        "sameAs": play,
        "author": {
            "@type": "Organization",
            "name": "PRIME LEAGUE LLC",
            "email": "info@primeleague.net",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Arcadia",
                "addressRegion": "CA",
                "addressCountry": "US",
            },
        },
    }
    blob = json.dumps(payload, ensure_ascii=False, indent=2)
    indented = "\n".join("  " + line for line in blob.splitlines())
    return f'  <script type="application/ld+json" id="game-jsonld">\n{indented}\n  </script>\n'


LANTERN_PRIVACY = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Legal</span><span class="t-zh">法律信息</span></p>
        <h1><span class="t-en">Lantern Loop — Privacy Policy</span><span class="t-zh">萤灯环 隐私政策</span></h1>
        <p class="date"><span class="t-en">Last updated: December 13, 2026</span><span class="t-zh">最近更新：2026年12月13日</span></p>
        <p class="legal-note"><span class="t-en">English is followed by a Simplified Chinese section. <a href="/lanternloop/terms">Terms of Use</a>.</span><span class="t-zh">以下为简体中文。<a href="/lanternloop/terms">使用条款</a>。</span></p>
      </div>
    </header>
    <div class="wrap legal-layout">
      <nav class="toc" aria-label="On this page"><span class="mono"><span class="t-en">On this page</span><span class="t-zh">本页目录</span></span><a class="t-en" href="#stores">What the game stores</a><a class="t-en" href="#advertising">Advertising (Google AdMob)</a><a class="t-en" href="#purchases">Purchases</a><a class="t-en" href="#children">Children</a><a class="t-en" href="#deletion">Deleting your data</a><a href="#zh">萤灯环 隐私政策</a><a class="t-en" href="#contact">Contact</a></nav>
      <article class="prose">
        <div class="t-en">
          <p>Prime League LLC (“we”) makes <strong>Lantern Loop</strong> (萤灯环). This policy explains what happens to information when you play.</p>

          <h2 id="stores">What the game itself stores</h2>
          <p>Your progress, coins, settings and purchases are saved only on your device. We do not run servers for the game, and we do not ask for your name, email or any account.</p>

          <h2 id="advertising">Advertising (Google AdMob)</h2>
          <p>The game shows ads through Google AdMob. To show and measure ads, Google may collect your device’s advertising identifier, an approximate location based on your IP address, information about how you interact with ads, and crash and performance data. On iPhone, we ask for permission before using the advertising identifier for tracking; if you say no, you still get every part of the game and see non-personalized ads. In the EEA, UK and Switzerland, we ask for your consent through Google’s consent tool, and you can change your choice any time in Settings › Privacy choices.</p>
          <p>Link to Google’s policy: <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">https://policies.google.com/technologies/partner-sites</a>.</p>

          <h2 id="purchases">Purchases</h2>
          <p>In-app purchases are handled by the Apple App Store or Google Play. We never see your payment details.</p>

          <h2 id="children">Children</h2>
          <p>Lantern Loop is a general-audience game and is not directed at children under 13. We do not knowingly collect personal information from children.</p>

          <h2 id="deletion">Deleting your data</h2>
          <p>Deleting the app removes all game data from your device. For data held by Google for advertising, see Google’s controls at <a href="https://myadcenter.google.com" rel="noopener">https://myadcenter.google.com</a>.</p>

          <h2 id="contact">Contact</h2>
          <p class="card"><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a> · PRIME LEAGUE LLC, Arcadia, California</p>
        </div>

          <div class="zh-copy" id="zh" lang="zh">
            <h2 class="t-en">萤灯环 隐私政策</h2>
            <p>游戏进度、金币、设置只保存在你的设备上，我们不运营服务器，不要求姓名、邮箱或账号。</p>
            <p>游戏通过 Google AdMob 展示广告，Google 可能收集广告标识符、基于 IP 的大致位置、广告互动和崩溃数据。iPhone 上会先征求追踪许可，拒绝不影响任何游戏内容；欧洲经济区、英国和瑞士用户会看到同意弹窗，并可在 设置 › 隐私选项 随时修改。</p>
            <p>Google 的政策：<a href="https://policies.google.com/technologies/partner-sites" rel="noopener">https://policies.google.com/technologies/partner-sites</a>。</p>
            <p>内购由 App Store 或 Google Play 处理，我们看不到支付信息。本游戏面向一般大众，不面向 13 岁以下儿童。删除 App 即删除全部游戏数据。广告相关数据可在 <a href="https://myadcenter.google.com" rel="noopener">https://myadcenter.google.com</a> 管理。联系：<a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a>（PRIME LEAGUE LLC, Arcadia, California）。</p>
          </div>
        </article>
    </div>
"""

LANTERN_TERMS = """
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Terms</span><span class="t-zh">条款</span></p>
        <h1><span class="t-en">Lantern Loop — Terms of Use</span><span class="t-zh">萤灯环 使用条款</span></h1>
        <p class="date"><span class="t-en">Last updated: December 13, 2026</span><span class="t-zh">最近更新：2026年12月13日</span></p>
        <p class="legal-note"><span class="t-en">These terms are in English and cover the game Lantern Loop. <a href="/lanternloop/privacy">Privacy Policy</a>.</span><span class="t-zh">本条款以英文提供，适用于游戏《萤灯环》。<a href="/lanternloop/privacy">隐私政策</a>。</span></p>
      </div>
    </header>
    <div class="wrap legal-layout">
      <nav class="toc" aria-label="On this page"><span class="mono"><span class="t-en">On this page</span><span class="t-zh">本页目录</span></span><a href="#agreement">1. The game</a><a href="#coins">2. Coins and boosters</a><a href="#purchases">3. Purchases</a><a href="#acceptable-use">4. Acceptable use</a><a href="#disclaimer">5. Disclaimer</a><a href="#changes">6. Changes</a><a href="#contact">7. Contact</a></nav>
      <article class="prose">
          <h2 id="agreement">1. The game</h2>
          <p>Lantern Loop is provided by PRIME LEAGUE LLC. By playing, you agree to these terms. On iPhone, <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/" rel="noopener">Apple’s Standard EULA</a> also applies.</p>

          <h2 id="coins">2. Coins and boosters</h2>
          <p>Coins and boosters are a limited licence to use inside the game. They have no cash value, cannot be exchanged or transferred, and are not refundable except where the law or the store’s refund policy requires.</p>

          <h2 id="purchases">3. Purchases</h2>
          <p>Purchases are processed by Apple or Google under their terms. “Remove Ads” removes interstitial ads; optional reward videos stay available.</p>

          <h2 id="acceptable-use">4. Acceptable use</h2>
          <p>Do not reverse-engineer, cheat or redistribute the game.</p>

          <h2 id="disclaimer">5. Disclaimer</h2>
          <p>The game is provided “as is”. To the extent the law allows, we are not liable for indirect losses.</p>

          <h2 id="changes">6. Changes</h2>
          <p>We may update the game and these terms; continued play means you accept the new version.</p>

          <h2 id="contact">7. Contact</h2>
          <p class="card"><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a> · PRIME LEAGUE LLC, Arcadia, California</p>
        </article>
    </div>
"""


def write_pair(directory: Path, html: str) -> None:
    """Publish both directory/index.html and directory.html.

    GitHub Pages returns 200 for /path and /path/ only when both files exist.
    A directory alone redirects the no-slash URL; an HTML file alone 404s the slash URL.
    """
    write(Path(str(directory) + ".html"), html)
    write(directory / "index.html", html)


def write_lantern_pages() -> None:
    privacy = page(
        "Lantern Loop — Privacy Policy — PRIME LEAGUE LLC",
        "Privacy Policy for the mobile game Lantern Loop (萤灯环) by PRIME LEAGUE LLC.",
        "https://primeleague.net/lanternloop/privacy",
        LANTERN_PRIVACY,
        "privacy",
    )
    terms = page(
        "Lantern Loop — Terms of Use — PRIME LEAGUE LLC",
        "Terms of Use for the mobile game Lantern Loop (萤灯环) by PRIME LEAGUE LLC.",
        "https://primeleague.net/lanternloop/terms",
        LANTERN_TERMS,
        None,
    )
    write_pair(ROOT / "lanternloop" / "privacy", privacy)
    write_pair(ROOT / "lanternloop" / "terms", terms)
    for label, html, phrases in (
        ("privacy", privacy, (
            "Last updated: December 13, 2026",
            "Prime League LLC",
            "Your progress, coins, settings and purchases are saved only on your device.",
            "https://policies.google.com/technologies/partner-sites",
            "https://myadcenter.google.com",
            "萤灯环 隐私政策",
            "游戏进度、金币、设置只保存在你的设备上，我们不运营服务器，不要求姓名、邮箱或账号。",
            "设置 › 隐私选项",
            "info@primeleague.net",
            "PRIME LEAGUE LLC, Arcadia, California",
        )),
        ("terms", terms, (
            "Last updated: December 13, 2026",
            "Apple’s Standard EULA",
            "limited licence",
            "“Remove Ads”",
            "“as is”",
            "indirect losses",
            "info@primeleague.net",
            "PRIME LEAGUE LLC, Arcadia, California",
        )),
    ):
        missing = [phrase for phrase in phrases if phrase not in html]
        if missing:
            raise SystemExit(f"lantern {label} missing: {missing}")
        if re.search(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b|\bstreet\b|\bavenue\b|\bphone\b", html, re.I):
            raise SystemExit(f"lantern {label} contains a street address or phone number")
    privacy_html = (ROOT / "lanternloop" / "privacy.html").read_text(encoding="utf-8")
    privacy_index = (ROOT / "lanternloop" / "privacy" / "index.html").read_text(encoding="utf-8")
    terms_html = (ROOT / "lanternloop" / "terms.html").read_text(encoding="utf-8")
    terms_index = (ROOT / "lanternloop" / "terms" / "index.html").read_text(encoding="utf-8")
    if privacy_html != privacy_index or terms_html != terms_index:
        raise SystemExit("lantern slash and no-slash copies diverged")
    print("lantern loop pages verified")


APP_LEGAL_GAMES = (
    ("quiltblocks", "Quilt Blocks", "拼布方块"),
    ("teagardentiles", "Tea Garden Tiles", "茶亭对对"),
    ("dawnmarket", "Dawn Market", "晨光小铺"),
    ("lighthousekeep", "Lighthouse Keep", "灯塔守夜"),
)


def app_privacy_body(slug: str, en: str, zh: str) -> str:
    return f"""
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Legal</span><span class="t-zh">法律信息</span></p>
        <h1><span class="t-en">{en} — Privacy Policy</span><span class="t-zh">{zh} 隐私政策</span></h1>
        <p class="date"><span class="t-en">Effective date: December 14, 2026</span><span class="t-zh">生效日期：2026年12月14日</span></p>
        <p class="legal-note"><span class="t-en">English is followed by a Simplified Chinese section. <a href="/{slug}/terms">Terms of Use</a>.</span><span class="t-zh">以下为简体中文。<a href="/{slug}/terms">使用条款</a>。</span></p>
      </div>
    </header>
    <div class="wrap legal-layout">
      <nav class="toc" aria-label="On this page"><span class="mono"><span class="t-en">On this page</span><span class="t-zh">本页目录</span></span><a class="t-en" href="#stores">What the game stores</a><a class="t-en" href="#advertising">Advertising (Google AdMob)</a><a class="t-en" href="#purchases">Purchases</a><a class="t-en" href="#children">Children</a><a class="t-en" href="#deletion">Deleting your data</a><a href="#zh">{zh} 隐私政策</a><a class="t-en" href="#contact">Contact</a></nav>
      <article class="prose">
        <div class="t-en">
          <p>PRIME LEAGUE LLC (“we”) makes <strong>{en}</strong> ({zh}), an offline single-player game for iOS and Android. This policy explains what happens to information when you play.</p>

          <h2 id="stores">What the game itself stores</h2>
          <p>Your progress and settings are saved only on your device. We do not run servers for the game, and we do not ask for your name, email, or any account.</p>

          <h2 id="advertising">Advertising (Google AdMob)</h2>
          <p>The game shows ads through Google AdMob. To show and measure ads, Google may collect your device’s advertising identifier, an approximate location based on your IP address, information about how you interact with ads, and crash and performance data. On iPhone, we ask for permission before using the advertising identifier for tracking; if you say no, you still get every part of the game and see non-personalized ads. In the EEA, the UK, and Switzerland, we ask for your consent with Google’s UMP consent form, and you can change your choice any time in Settings › Privacy choices.</p>
          <p>Link to Google’s policy: <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">https://policies.google.com/technologies/partner-sites</a>.</p>

          <h2 id="purchases">Purchases</h2>
          <p>If the game offers optional in-app purchases, they are processed by the Apple App Store or Google Play. We do not receive your payment details.</p>

          <h2 id="children">Children</h2>
          <p>{en} is a general-audience game and is not directed at children under 13. We do not knowingly collect personal information from children.</p>

          <h2 id="deletion">Deleting your data</h2>
          <p>Deleting the app removes all game data from your device. For data held by Google for advertising, see Google’s controls at <a href="https://myadcenter.google.com" rel="noopener">https://myadcenter.google.com</a>.</p>

          <h2 id="contact">Contact</h2>
          <p class="card"><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a> · PRIME LEAGUE LLC, Arcadia, California</p>
        </div>

          <div class="zh-copy" id="zh" lang="zh">
            <h2 class="t-en">{zh} 隐私政策</h2>
            <p>《{zh}》是一款可离线游玩的单人移动游戏，适用于 iOS 与 Android。游戏进度和设置只保存在你的设备上。我们不运营服务器，不要求姓名、邮箱或账号。</p>
            <p>游戏通过 Google AdMob 展示广告。Google 可能收集广告标识符、基于 IP 的大致位置、广告互动和崩溃数据。iPhone 上会先征求追踪许可，拒绝不影响任何游戏内容。欧洲经济区、英国和瑞士的用户会看到 Google 的 UMP 同意表单，并可在「设置 › 隐私选项」中随时修改。</p>
            <p>Google 的政策：<a href="https://policies.google.com/technologies/partner-sites" rel="noopener">https://policies.google.com/technologies/partner-sites</a>。</p>
            <p>如果游戏提供可选的应用内购买，付款由 Apple App Store 或 Google Play 处理，我们不会收到你的支付信息。本游戏面向一般大众，不面向 13 岁以下儿童。删除 App 即删除全部游戏数据。广告相关数据可在 <a href="https://myadcenter.google.com" rel="noopener">https://myadcenter.google.com</a> 管理。联系：<a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a>（PRIME LEAGUE LLC, Arcadia, California）。</p>
          </div>
        </article>
    </div>
"""


def app_terms_body(slug: str, en: str, zh: str) -> str:
    return f"""
    <header class="page-hero">
      <div class="wrap">
        <p class="eyebrow"><span class="t-en">Terms</span><span class="t-zh">条款</span></p>
        <h1><span class="t-en">{en} — Terms of Use</span><span class="t-zh">{zh} 使用条款</span></h1>
        <p class="date"><span class="t-en">Effective date: December 14, 2026</span><span class="t-zh">生效日期：2026年12月14日</span></p>
        <p class="legal-note"><span class="t-en">These terms are in English and cover the game {en}. <a href="/{slug}/privacy">Privacy Policy</a>.</span><span class="t-zh">本条款以英文提供，适用于游戏《{zh}》。<a href="/{slug}/privacy">隐私政策</a>。</span></p>
      </div>
    </header>
    <div class="wrap legal-layout">
      <nav class="toc" aria-label="On this page"><span class="mono"><span class="t-en">On this page</span><span class="t-zh">本页目录</span></span><a href="#agreement">1. The game</a><a href="#items">2. In-game items</a><a href="#purchases">3. Purchases</a><a href="#acceptable-use">4. Acceptable use</a><a href="#disclaimer">5. Disclaimer</a><a href="#changes">6. Changes</a><a href="#contact">7. Contact</a></nav>
      <article class="prose">
          <h2 id="agreement">1. The game</h2>
          <p>{en} ({zh}) is an offline single-player mobile game for iOS and Android, provided by PRIME LEAGUE LLC. By playing, you agree to these terms. On iPhone, <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/" rel="noopener">Apple’s Standard EULA</a> also applies.</p>

          <h2 id="items">2. In-game items</h2>
          <p>If the game includes coins, boosters, or other in-game items, they are a limited licence to use inside the game. They have no cash value, cannot be exchanged or transferred, and are not refundable except where the law or the store’s refund policy requires.</p>

          <h2 id="purchases">3. Purchases</h2>
          <p>If the game offers optional in-app purchases, they are processed by the Apple App Store or Google Play. We do not receive your payment details.</p>

          <h2 id="acceptable-use">4. Acceptable use</h2>
          <p>Do not reverse-engineer, cheat, or redistribute the game.</p>

          <h2 id="disclaimer">5. Disclaimer</h2>
          <p>The game is provided “as is”. To the extent the law allows, we are not liable for indirect losses.</p>

          <h2 id="changes">6. Changes</h2>
          <p>We may update the game and these terms; continued play means you accept the new version.</p>

          <h2 id="contact">7. Contact</h2>
          <p class="card"><a href="mailto:info@primeleague.net" data-email>info@primeleague.net</a> · PRIME LEAGUE LLC, Arcadia, California</p>
        </article>
    </div>
"""


def write_app_legal_pages() -> None:
    for slug, en, zh in APP_LEGAL_GAMES:
        privacy = page(
            f"{en} — Privacy Policy — PRIME LEAGUE LLC",
            f"Privacy Policy for the offline mobile game {en} ({zh}) by PRIME LEAGUE LLC.",
            f"https://primeleague.net/{slug}/privacy",
            app_privacy_body(slug, en, zh),
            None,
        )
        terms = page(
            f"{en} — Terms of Use — PRIME LEAGUE LLC",
            f"Terms of Use for the offline mobile game {en} ({zh}) by PRIME LEAGUE LLC.",
            f"https://primeleague.net/{slug}/terms",
            app_terms_body(slug, en, zh),
            None,
        )
        write_pair(ROOT / slug / "privacy", privacy)
        write_pair(ROOT / slug / "terms", terms)
        for label, html in (("privacy", privacy), ("terms", terms)):
            for phrase in (
                "Effective date: December 14, 2026",
                "PRIME LEAGUE LLC",
                "info@primeleague.net",
                "Arcadia, California",
                en,
                zh,
            ):
                if phrase not in html:
                    raise SystemExit(f"{slug} {label} missing: {phrase}")
            if "Prime League LLC" in html:
                raise SystemExit(f"{slug} {label} uses the wrong company casing")
            if re.search(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b|\bstreet\b|\bavenue\b|\bphone\b", html, re.I):
                raise SystemExit(f"{slug} {label} contains a street address or phone number")
            if "If the game offers optional in-app purchases" not in html:
                raise SystemExit(f"{slug} {label} is missing conditional purchase language")
        privacy_html = (ROOT / slug / "privacy.html").read_text(encoding="utf-8")
        privacy_index = (ROOT / slug / "privacy" / "index.html").read_text(encoding="utf-8")
        terms_html = (ROOT / slug / "terms.html").read_text(encoding="utf-8")
        terms_index = (ROOT / slug / "terms" / "index.html").read_text(encoding="utf-8")
        if privacy_html != privacy_index or terms_html != terms_index:
            raise SystemExit(f"{slug} slash and no-slash copies diverged")
    print("app legal pages verified")


def link_app_policies_from_company_policy() -> None:
    links = '<a href="/lanternloop/privacy">Lantern Loop</a>'
    for slug, en, _zh in APP_LEGAL_GAMES:
        links += f', <a href="/{slug}/privacy">{en}</a>'
    needle = '<a href="/lanternloop/privacy">Lantern Loop</a>.'
    replacement = links + "."
    for path in (ROOT / "privacy.html", ROOT / "privacy" / "index.html"):
        text = path.read_text(encoding="utf-8")
        if 'href="/quiltblocks/privacy"' in text:
            continue
        if needle not in text:
            raise SystemExit(f"company privacy policy has no Lantern Loop link to extend: {path}")
        path.write_text(text.replace(needle, replacement, 1), encoding="utf-8")
        print("linked", path.relative_to(ROOT))


def link_lantern_from_company_policy() -> None:
    needle = '<a href="/privacy/squad-z/">Squad Z: Zombie Squad</a>.'
    replacement = '<a href="/privacy/squad-z/">Squad Z: Zombie Squad</a>, <a href="/lanternloop/privacy">Lantern Loop</a>.'
    for path in (ROOT / "privacy.html", ROOT / "privacy" / "index.html"):
        text = path.read_text(encoding="utf-8")
        if 'href="/lanternloop/privacy"' in text:
            continue
        if needle not in text:
            raise SystemExit(f"company privacy policy has no Squad Z: Zombie Squad link to extend: {path}")
        path.write_text(text.replace(needle, replacement, 1), encoding="utf-8")
        print("linked", path.relative_to(ROOT))


def main() -> None:
    write_lantern_pages()
    write_app_legal_pages()
    write(ROOT / "contact.html", page(
        "Contact — PRIME LEAGUE LLC",
        "Player support, press, and partnerships for PRIME LEAGUE LLC. Email info@primeleague.net.",
        "https://primeleague.net/contact",
        CONTACT,
        None,
    ))
    write(ROOT / "support" / "index.html", page(
        "Support — PRIME LEAGUE LLC",
        "Player support, press, and global publishing partnerships. Email info@primeleague.net.",
        "https://primeleague.net/support/",
        SUPPORT,
        "support",
    ))
    write(ROOT / "terms" / "index.html", page(
        "Terms — PRIME LEAGUE LLC",
        "Terms of use for the PRIME LEAGUE LLC website.",
        "https://primeleague.net/terms/",
        TERMS,
        None,
    ))
    write(ROOT / "studio" / "index.html", page(
        "Studio — PRIME LEAGUE LLC",
        "PRIME LEAGUE LLC develops and publishes original games for PC, iOS, and Android from Arcadia, California.",
        "https://primeleague.net/studio/",
        STUDIO,
        "studio",
    ))
    write(ROOT / "games" / "index.html", page(
        "Games — PRIME LEAGUE LLC",
        "Original mobile games from PRIME LEAGUE LLC. Royalmade: Megastar is the flagship PC title.",
        "https://primeleague.net/games/",
        CATALOG,
        "mobile",
    ))
    write(ROOT / "404.html", page(
        "Page not found — PRIME LEAGUE LLC",
        "This page is not on primeleague.net.",
        "https://primeleague.net/",
        MISSING,
        None,
    ))

    for game in GAMES:
        desc = re.sub(r"\s+", " ", game["tagline"]["en"]).strip()
        play = google_play_url(game)
        if play and "Google Play" not in desc:
            desc = desc.rstrip() + " Available now on Google Play."
        noscript = ""
        if play:
            noscript = (
                "\n      <noscript>\n"
                '        <p class="store-row"><a class="btn btn-brass" href="'
                + play
                + '" target="_blank" rel="noopener noreferrer"><span class="t-en">Get it on Google Play</span><span class="t-zh">前往 Google Play</span></a></p>\n'
                "      </noscript>"
            )
        body = f"""
    <div class="wrap" style="padding:28px 0 72px">
      <article id="game-root">
        <p class="catalog-loading"><span class="t-en">Loading…</span><span class="t-zh">载入中…</span></p>
      </article>{noscript}
    </div>
"""
        html = page(
            f"{game['title']['en']} — PRIME LEAGUE LLC",
            desc,
            f"https://primeleague.net/games/{game['slug']}/",
            body,
            "royalmade" if game["slug"] == "royalmade-megastar" else "mobile",
            og_image="https://primeleague.net" + game["hero"],
        )
        html = html.replace("<body>", '<body data-page="game">', 1)
        if play:
            html = html.replace("</head>", game_json_ld(game, desc, play) + "</head>", 1)
        write(ROOT / "games" / game["slug"] / "index.html", html)

    general_title, general_desc, h1, date, toc, article = legal_bits(SNAPSHOT / "privacy.html")
    article = article.replace('href="privacy/', 'href="/privacy/')
    general = page(
        general_title,
        general_desc,
        "https://primeleague.net/privacy",
        legal_body(h1, date, toc, article),
        "privacy",
    )
    write(ROOT / "privacy.html", general)
    write(ROOT / "privacy" / "index.html", general)

    for folder in sorted((SNAPSHOT / "privacy").iterdir()):
        if not folder.is_dir():
            continue
        src = folder / "index.html"
        title, description, h1, date, toc, article = legal_bits(src)
        canonical = f"https://primeleague.net/privacy/{folder.name}/"
        html = page(title, description, canonical, legal_body(h1, date, toc, article), "privacy")
        # Preserve the canonical the stores already use.
        html = html.replace(
            f'<link rel="canonical" href="{canonical}">',
            f'<link rel="canonical" href="{canonical}">',
        )
        write(ROOT / "privacy" / folder.name / "index.html", html)

    # Prove game policies were not rewritten.
    for folder in sorted((SNAPSHOT / "privacy").iterdir()):
        if not folder.is_dir():
            continue
        old = re.search(r'<article class="prose">[\s\S]*?</article>', (folder / "index.html").read_text(encoding="utf-8")).group(0)
        new = re.search(r'<article class="prose">[\s\S]*?</article>', (ROOT / "privacy" / folder.name / "index.html").read_text(encoding="utf-8")).group(0)
        if old != new:
            raise SystemExit(f"legal article changed: {folder.name}")
    old_general = re.search(r'<article class="prose">[\s\S]*?</article>', (SNAPSHOT / "privacy.html").read_text(encoding="utf-8")).group(0)
    new_general = re.search(r'<article class="prose">[\s\S]*?</article>', (ROOT / "privacy.html").read_text(encoding="utf-8")).group(0)
    expected = old_general.replace('href="privacy/', 'href="/privacy/')
    if new_general != expected:
        raise SystemExit("general privacy article drifted")
    print("legal articles verified")
    link_lantern_from_company_policy()
    link_app_policies_from_company_policy()


if __name__ == "__main__":
    main()
