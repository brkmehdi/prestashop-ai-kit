import requests
from src.config import Config
from src.auth import token_manager

SCOPE_MAP = {
    "products": "product_read",
    "hooks": "hook_read",
    "categories": "category_read",
    "suppliers": "supplier_read",
    "contacts": "contact_read",
    "zones": "zone_read",
    "titles": "title_read",
    "stores": "store_read",
    "features": "feature_read",
    "webservice-keys": "webservice_key_read",
    "customers/groups": "customer_group_read",
    "tax-rules-groups": "tax_rules_group_read",
}


def admin_api_get(resource: str, resource_id: int) -> dict:
    scope = SCOPE_MAP.get(resource)
    if not scope:
        raise ValueError(f"Unknown Admin API resource: {resource}")

    token = token_manager.get_token(scope)
    resp = requests.get(
        f"{Config.STORE_URL}/admin-api/{resource}/{resource_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()
