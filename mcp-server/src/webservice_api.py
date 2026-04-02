import requests
from src.config import Config


def ws_get(resource: str, resource_id: int | None = None, params: dict | None = None) -> dict:
    url = f"{Config.STORE_URL}/api/{resource}"
    if resource_id is not None:
        url += f"/{resource_id}"

    default_params = {"output_format": "JSON"}
    if params:
        default_params.update(params)

    resp = requests.get(url, auth=(Config.WS_KEY, ""), params=default_params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def ws_get_schema(resource: str) -> str:
    url = f"{Config.STORE_URL}/api/{resource}"
    resp = requests.get(
        url,
        auth=(Config.WS_KEY, ""),
        params={"schema": "blank"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.text


def ws_post(resource: str, xml_body: str) -> requests.Response:
    url = f"{Config.STORE_URL}/api/{resource}"
    resp = requests.post(
        url,
        auth=(Config.WS_KEY, ""),
        data=xml_body.encode("utf-8"),
        headers={"Content-Type": "application/xml"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp


def ws_put(resource: str, resource_id: int, xml_body: str) -> requests.Response:
    url = f"{Config.STORE_URL}/api/{resource}/{resource_id}"
    resp = requests.put(
        url,
        auth=(Config.WS_KEY, ""),
        data=xml_body.encode("utf-8"),
        headers={"Content-Type": "application/xml"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp
