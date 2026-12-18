#!/usr/bin/env python3
# Actualizador mensual de precios para ComparaHN.
# Lee catalog.json existente y actualiza cada oferta usando el URL de la tienda.
import json, re, time, os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
HISTORY = ROOT / "data" / "price-history.json"
TIMEOUT = 25
PAUSE = 1.2
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ComparaHNPriceBot/1.0; +https://henrrydrl.github.io/comparahn/)",
    "Accept-Language": "es-HN,es;q=0.9,en;q=0.8",
}

def read_json(path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def money(value):
    if value is None:
        return None
    s = str(value).strip().replace("\xa0", " ")
    s = re.sub(r"[^\d,\.]", "", s)
    if not s:
        return None
    # Precios hondureños suelen venir como 1,299.00 o 1299.00.
    if "," in s and "." in s:
        s = s.replace(",", "")
    elif "," in s:
        tail = s.rsplit(",", 1)[-1]
        s = s.replace(",", "." if len(tail) in (1, 2) else "")
    try:
        n = float(s)
        return round(n, 2) if n > 0 else None
    except ValueError:
        return None

def walk_jsonld(obj):
    if isinstance(obj, list):
        for x in obj:
            yield from walk_jsonld(x)
    elif isinstance(obj, dict):
        yield obj
        graph = obj.get("@graph")
        if graph:
            yield from walk_jsonld(graph)
        for key in ("offers", "mainEntity", "itemListElement"):
            if key in obj:
                yield from walk_jsonld(obj[key])

def extract_price(html):
    soup = BeautifulSoup(html, "html.parser")
    # Primero datos estructurados Product/Offer.
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or tag.get_text())
        except Exception:
            continue
        for node in walk_jsonld(data):
            typ = node.get("@type", [])
            if isinstance(typ, str):
                typ = [typ]
            if "Offer" in typ or "AggregateOffer" in typ or "price" in node:
                p = money(node.get("price") or node.get("lowPrice"))
                if p:
                    currency = (node.get("priceCurrency") or "HNL").upper()
                    if currency in ("HNL", "L", "LEMPIRA", "LEMPIRAS"):
                        return p, "JSON-LD"
    # Metadatos habituales de tiendas en línea.
    selectors = [
        ("meta[property='product:price:amount']", "content"),
        ("meta[property='og:price:amount']", "content"),
        ("meta[itemprop='price']", "content"),
        ("meta[name='twitter:data1']", "content"),
    ]
    for selector, attr in selectors:
        el = soup.select_one(selector)
        if el:
            p = money(el.get(attr))
            if p:
                return p, "metadatos"
    # Shopify / Magento / algunos comercios imprimen el precio en atributos.
    patterns = [
        r'"price"\s*:\s*"?([0-9][0-9,.]*)',
        r'"final_price"\s*:\s*"?([0-9][0-9,.]*)',
        r'data-price-amount=["\']([0-9][0-9,.]*)',
    ]
    for pattern in patterns:
        m = re.search(pattern, html, re.I)
        if m:
            p = money(m.group(1))
            if p:
                return p, "HTML"
    return None, None

def get_price(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None, "URL inválida"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        if "text/html" not in response.headers.get("Content-Type", "").lower():
            return None, "La página no devolvió HTML"
        price, method = extract_price(response.text)
        if price is None:
            return None, "No se encontró un precio público reconocible"
        return price, method
    except requests.RequestException as exc:
        return None, f"Error de acceso: {type(exc).__name__}"

def main():
    if not CATALOG.exists():
        raise SystemExit("No existe catalog.json en la raíz del repositorio.")
    catalog = read_json(CATALOG, {})
    products = catalog.get("products", []) if isinstance(catalog, dict) else catalog
    if not isinstance(products, list):
        raise SystemExit("Formato de catálogo no reconocido: se esperaba products[].")

    now = datetime.now(timezone.utc)
    day = now.date().isoformat()
    month = now.strftime("%Y-%m")
    history = read_json(HISTORY, {"months": {}})
    history.setdefault("months", {})
    month_rows = history["months"].setdefault(month, {})
    updated = 0
    failed = 0
    checked = 0

    for product in products:
        pid = str(product.get("id") or product.get("model") or product.get("name") or "producto")
        for offer in product.get("offers", []):
            url = offer.get("url")
            if not url:
                continue
            checked += 1
            new_price, method_or_error = get_price(url)
            key = f"{pid}|{offer.get('store','')}|{url}"
            if new_price is None:
                failed += 1
                offer["priceCheckStatus"] = "sin_verificar"
                offer["priceCheckNote"] = method_or_error
                offer["lastAttemptAt"] = day
                # Se conserva el último precio publicado, pero se marca como desactualizado.
                offer["priceIsStale"] = True
            else:
                old_price = money(offer.get("price"))
                if old_price is not None and round(old_price, 2) != round(new_price, 2):
                    offer["previousPrice"] = old_price
                    offer["previousPriceDate"] = offer.get("checkedAt") or offer.get("lastVerifiedAt") or ""
                elif old_price is None:
                    offer.setdefault("previousPrice", None)
                offer["price"] = new_price
                offer["checkedAt"] = day
                offer["lastVerifiedAt"] = day
                offer["priceCheckStatus"] = "verificado"
                offer["priceCheckNote"] = method_or_error
                offer["priceIsStale"] = False
                offer.pop("lastAttemptAt", None)
                offer.pop("priceCheckError", None)
                updated += 1
                # Una sola captura por producto/tienda/URL en cada mes.
                month_rows[key] = {
                    "productId": pid,
                    "productName": product.get("name", ""),
                    "model": product.get("model", ""),
                    "store": offer.get("store", ""),
                    "url": url,
                    "price": new_price,
                    "checkedAt": day,
                    "method": method_or_error,
                }
            time.sleep(PAUSE)

    if isinstance(catalog, dict):
        catalog["updatedAt"] = day
        catalog["priceUpdate"] = {
            "checkedAt": day,
            "month": month,
            "offersChecked": checked,
            "pricesUpdated": updated,
            "notVerified": failed,
        }
    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    HISTORY.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ComparaHN: {checked} ofertas revisadas; {updated} precios actualizados; {failed} sin verificar.")

if __name__ == "__main__":
    main()
