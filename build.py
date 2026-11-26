"""Сборка статического сайта-каталога «Лавка Гуси-Лебеди».

Читает data/*.json, рендерит страницы в /home/user/lavka-gusi-lebedi.
Запуск:  python3 build.py
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
TEMPLATES = ROOT / "templates"

SITE_URL = "https://lavka-gusi-lebedi.example"  # меняется при публикации


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def tg_link(username: str, text: str) -> str:
    return f"https://t.me/{username}?text={quote(text, safe='')}"


def money_note(p: dict) -> str:
    return p.get("price_note", "")


def slugify(value: str) -> str:
    value = value.lower().replace("ё", "e")
    value = re.sub(r"[^a-zа-я0-9]+", "-", value)
    return value.strip("-")


def first_image(p: dict) -> str:
    return p["images"][0]["src"] if p["images"] else ""


def build() -> None:
    site = load_json("site.json")
    cat = load_json("products.json")

    products = cat["products"]
    categories = site["categories"]
    by_cat = {c["id"]: [p for p in products if p["category"] == c["id"]] for c in categories}
    visible_categories = [c for c in categories if by_cat[c["id"]]]

    # Общие директивы безопасности (по умолчанию — запрет на всё лишнее)
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        site=site,
        tg_link=lambda text: tg_link(site["telegram_username"], text),
        price_lines=lambda price: [ln for ln in price.split("\n") if ln.strip()],
        by_cat=by_cat,
        today="26.11.2026",
    )

    file_of_page = {
        "home": "index.html", "catalog": "catalog.html", "about": "about.html",
        "order": "how-to-order.html", "contacts": "contacts.html",
    }

    pages = {
        "index.html": ("index.html", {
            "page": "home",
            "title": "Лавка Гуси-Лебеди — натуральная косметика, мыло и гидролаты с КМВ",
            "description": "Каталог мастерской Валентины Рыженковой: кремы, твёрдые шампуни, мыло, гидролаты и эфирные масла. Заказ — в Telegram.",
            "visible_categories": visible_categories,
            "featured": [p for p in products if p["id"] in (
                "krem-pion-palmaroza", "shampun-rozmarin", "mylo-moryakov", "gidrolaty", "penka-dlya-umyvaniya", "resursnye-duhi"
            )],
        }),
        "catalog.html": ("catalog.html", {
            "page": "catalog",
            "title": "Каталог — Лавка Гуси-Лебеди",
            "description": "Кремы, шампуни, мыло, гидролаты и эфирные масла мастерской «Лавка Гуси-Лебеди». Подтверждённые описания и цены из публикаций мастерской.",
            "visible_categories": visible_categories,
            "total": len(products),
        }),
        "about.html": ("about.html", {
            "page": "about",
            "title": "О мастерской — Лавка Гуси-Лебеди",
            "description": "История мастерской натуральной косметики Валентины Рыженковой: как появилась «Лавка Гуси-Лебеди» и как она делает косметику.",
        }),
        "how-to-order.html": ("how-to-order.html", {
            "page": "order",
            "title": "Как заказать — Лавка Гуси-Лебеди",
            "description": "Заказ косметики мастерской оформляется в переписке с Валентиной в Telegram: наличие, цена и доставка уточняются индивидуально.",
        }),
        "contacts.html": ("contacts.html", {
            "page": "contacts",
            "title": "Контакты — Лавка Гуси-Лебеди",
            "description": "Telegram Валентины @lavkagu и публичный канал мастерской «Лавка Гуси-Лебеди».",
        }),
    }

    for out_name, (tpl, ctx) in pages.items():
        ctx["canonical"] = file_of_page.get(ctx["page"], "index.html")
        html = env.get_template(tpl).render(**ctx)
        (ROOT / out_name).write_text(html, encoding="utf-8")
        print("built", out_name)

    # Страницы товаров
    for p in products:
        html = env.get_template("product.html").render(
            page="product",
            canonical=f"product/{p['id']}.html",
            p=p,
            category=next(c for c in categories if c["id"] == p["category"]),
            title=f"{p['title']} — Лавка Гуси-Лебеди",
            description=(p["summary"][:158] + "…") if len(p["summary"]) > 158 else p["summary"],
            related=[x for x in products if x["category"] == p["category"] and x["id"] != p["id"]][:3],
            other_categories=[c for c in visible_categories if c["id"] != p["category"]],
        )
        (ROOT / f"product/{p['id']}.html").write_text(html, encoding="utf-8")
    print("built", len(products), "product pages")

    # sitemap.xml
    urls = ["index.html", "catalog.html", "about.html", "how-to-order.html", "contacts.html"] + [
        f"product/{p['id']}.html" for p in products
    ]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{SITE_URL}/{u}</loc></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

    # robots.txt
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nDisallow:\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE_URL, encoding="utf-8")


if __name__ == "__main__":
    build()
