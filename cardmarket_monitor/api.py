import logging
import time

import requests
from requests_oauthlib import OAuth1

from .config import (
    MKM_APP_TOKEN, MKM_APP_SECRET, MKM_ACCESS_TOKEN, MKM_ACCESS_SECRET,
    MKM_BASE_URL, CONDITION_MAP, CONDITION_RANK, LANGUAGE_MAP,
)

logger = logging.getLogger("cardmarket_monitor")

MAX_RETRIES = 3
RETRY_BACKOFF = 2  # seconds, doubles each retry


def _get_auth():
    return OAuth1(
        MKM_APP_TOKEN,
        client_secret=MKM_APP_SECRET,
        resource_owner_key=MKM_ACCESS_TOKEN,
        resource_owner_secret=MKM_ACCESS_SECRET,
        realm=MKM_BASE_URL,
    )


def _request(method, path, params=None):
    """Make an authenticated request to the MKM API with retry/backoff."""
    url = f"{MKM_BASE_URL}{path}"
    auth = _get_auth()
    headers = {"Accept": "application/json"}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.request(
                method, url, auth=auth, headers=headers, params=params, timeout=30
            )

            # Rate-limited
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", RETRY_BACKOFF * attempt))
                logger.warning("Rate limited, retrying in %ds (attempt %d/%d)",
                               retry_after, attempt, MAX_RETRIES)
                time.sleep(retry_after)
                continue

            resp.raise_for_status()
            return resp.json()

        except requests.exceptions.RequestException as exc:
            wait = RETRY_BACKOFF * (2 ** (attempt - 1))
            logger.warning("Request failed (%s), retrying in %ds (attempt %d/%d)",
                           exc, wait, attempt, MAX_RETRIES)
            if attempt == MAX_RETRIES:
                logger.error("Request to %s failed after %d attempts: %s",
                             path, MAX_RETRIES, exc)
                raise
            time.sleep(wait)

    return None


def search_product(name, set_name=None):
    """Search for a product by name. Returns list of matching products."""
    params = {"search": name, "exact": "false", "idGame": 1, "idLanguage": 1}
    data = _request("GET", "/products/find", params=params)
    if not data or "product" not in data:
        return []

    products = data["product"]
    if not isinstance(products, list):
        products = [products]

    if set_name:
        filtered = [
            p for p in products
            if set_name.lower() in (p.get("expansion", {}).get("enName") or "").lower()
               or set_name.lower() in (p.get("expansion", {}).get("abbreviation") or "").lower()
        ]
        if filtered:
            products = filtered

    return products


def get_articles(product_id, min_condition=None, language=None, max_results=10):
    """Fetch listing articles for a product with optional filters."""
    params = {"start": 0, "maxResults": max_results}

    if min_condition:
        condition_code = CONDITION_MAP.get(min_condition, min_condition)
        min_rank = CONDITION_RANK.get(condition_code, 7)
        # MKM minCondition filter
        params["minCondition"] = condition_code

    if language:
        lang_id = LANGUAGE_MAP.get(language)
        if lang_id:
            params["idLanguage"] = lang_id

    data = _request("GET", f"/articles/{product_id}", params=params)
    if not data or "article" not in data:
        return []

    articles = data["article"]
    if not isinstance(articles, list):
        articles = [articles]

    # Sort by price ascending
    articles.sort(key=lambda a: a.get("price", float("inf")))

    # Post-filter by condition rank if needed
    if min_condition:
        condition_code = CONDITION_MAP.get(min_condition, min_condition)
        min_rank = CONDITION_RANK.get(condition_code, 7)
        articles = [
            a for a in articles
            if CONDITION_RANK.get(a.get("condition", "PO"), 7) <= min_rank
        ]

    return articles[:max_results]


def resolve_product_id(name, set_name=None):
    """Search by name and return the best-matching product ID."""
    products = search_product(name, set_name)
    if not products:
        return None, None
    best = products[0]
    return best.get("idProduct"), best.get("enName", name)
