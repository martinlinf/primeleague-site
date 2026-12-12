#!/usr/bin/env python3
"""Build data/games.json from the official manifest and store descriptions.

Edit data/games.json afterwards to change a status or add a game — the site
reads that file in the browser. Re-run this only to regenerate from the
source bundle.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path("/tmp/primeleague-assets/primeleague-redesign")
MANIFEST = json.loads((BUNDLE / "manifest.json").read_text(encoding="utf-8"))

ALTS = {
    "keyart": ("Key art", "主视觉"),
    "capsule-main": ("Key art", "主视觉"),
    "hero-wide": ("Wide key art", "宽幅主视觉"),
    "shot-1-title": ("Title screen", "标题画面"),
    "shot-2-merge": ("Merging lamps", "合成灯笼"),
    "shot-3-combo": ("A combo", "连击"),
    "shot-4-room-clear": ("Cleared room", "通关"),
    "shot-2-appraise": ("Appraising an object", "鉴定"),
    "shot-3-haggle": ("Haggling", "砍价"),
    "shot-4-customs": ("The harbour at night", "夜色港口"),
    "shot-2-chase": ("The chase", "追逐"),
    "shot-3-boss": ("Boss encounter", "首领战"),
    "shot-4-map": ("Level map", "关卡地图"),
    "shot-1-gates": ("Number gates", "数字门"),
    "shot-2-horde": ("The horde", "尸潮"),
    "shot-4-boat": ("Boat level", "船只关卡"),
    "shot-1-menu": ("Menu", "菜单"),
    "shot-2-heart-tray": ("Heart-shaped tray", "心形托盘"),
    "shot-3-terrace": ("The terrace", "露台"),
    "char-hawol-megastar": ("Hawol", "申荷月"),
    "char-shiori-megastar": ("Shiori", "春川诗织"),
}


def clean_copy(text: str) -> str:
    """Drop any contact line that is not the public studio address."""
    kept = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if "@" in line and "info@primeleague.net" not in line:
            continue
        kept.append(line.rstrip())
    out = "\n".join(kept).strip()
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out + "\n"


def shot(slug: str, rel: str, title_en: str, title_zh: str) -> dict:
    web = "/assets/games/" + rel.split("assets/", 1)[1]
    path = ROOT / web.lstrip("/")
    with Image.open(path) as im:
        width, height = im.size
    stem = Path(rel).stem
    alt_en, alt_zh = ALTS.get(stem, ("Screenshot", "截图"))
    return {
        "src": web,
        "width": width,
        "height": height,
        "alt": {
            "en": f"{title_en} — {alt_en}",
            "zh": f"{title_zh} — {alt_zh}",
        },
    }


def stores_for(game: dict) -> list[dict]:
    status = game["status"]
    if "android" in status or "ios" in status:
        out = []
        if "android" in status:
            block = status["android"]
            out.append({
                "id": "google_play",
                "state": block["state"],
                "url": block.get("url"),
                "label": block["label"],
            })
        if "ios" in status:
            block = status["ios"]
            out.append({
                "id": "app_store",
                "state": block["state"],
                "url": block.get("url"),
                "label": block["label"],
            })
        return out
    platforms = " ".join(game.get("platforms") or [])
    if "Steam" in platforms or "PC" in platforms:
        return [{
            "id": "steam",
            "state": "coming_soon",
            "url": None,
            "label": status.get("label") or {"en": "Coming soon to Steam", "zh": "Steam 即将推出"},
        }]
    return [
        {
            "id": "google_play",
            "state": "coming_soon",
            "url": None,
            "label": {"en": "Google Play — Coming Soon", "zh": "Google Play 即将上线"},
        },
        {
            "id": "app_store",
            "state": "coming_soon",
            "url": None,
            "label": {"en": "App Store — Coming Soon", "zh": "App Store 即将上线"},
        },
    ]


def category_for(game: dict) -> str:
    platforms = " ".join(game.get("platforms") or []).lower()
    mobile = "android" in platforms or "ios" in platforms
    pc = "steam" in platforms or "pc" in platforms
    if mobile and pc:
        return "both"
    return "pc" if pc else "mobile"


def main() -> None:
    games = []
    for game in MANIFEST["games"]:
        slug = game["slug"]
        title = game["title"]
        en = clean_copy((BUNDLE / game["copy"]["en"]).read_text(encoding="utf-8"))
        zh = clean_copy((BUNDLE / game["copy"]["zh"]).read_text(encoding="utf-8"))
        if slug == "calendula-sweets":
            blob = (en + "\n" + zh).lower()
            banned = ["$", "ad-free", "iap", "remove ads", "无广告", "内购", "广告", "定价", "价格"]
            hit = [word for word in banned if word.lower() in blob]
            if hit:
                raise SystemExit(f"Calendula copy contains forbidden marketing claims: {hit}")
        hero = shot(slug, game["hero"], title["en"], title["zh"])
        icon_rel = game["icon"]
        icon = "/assets/games/" + icon_rel.split("assets/", 1)[1]
        games.append({
            "slug": slug,
            "order": game["order"],
            "title": title,
            "fullTitle": game.get("fullTitle") or title,
            "subtitle": game["subtitle"],
            "tagline": game["tagline"],
            "tags": game["tags"],
            "orientation": game["orientation"],
            "category": category_for(game),
            "status": game["status"]["overall"],
            "stores": stores_for(game),
            "privacyPath": game.get("privacyPath"),
            "seriesPath": game.get("existingSitePath"),
            "pagePath": f"/games/{slug}/",
            "hero": hero["src"],
            "heroWidth": hero["width"],
            "heroHeight": hero["height"],
            "heroAlt": hero["alt"],
            "icon": icon,
            "screenshots": [
                shot(slug, rel, title["en"], title["zh"]) for rel in game["screenshots"]
            ],
            "description": {"en": en, "zh": zh},
        })

    payload = {
        "company": {
            "name": "PRIME LEAGUE LLC",
            "location": "Arcadia, California",
            "email": "info@primeleague.net",
            "domain": "primeleague.net",
            "languageDefault": "en",
        },
        "games": games,
    }
    dest = ROOT / "data" / "games.json"
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {dest} ({dest.stat().st_size} bytes, {len(games)} games)")


if __name__ == "__main__":
    main()
