from src.webservice_api import ws_get, ws_post, ws_put


def list_cms_pages(limit: int = 50, offset: int = 0) -> dict:
    """List all CMS pages."""
    params = {
        "display": "[id,meta_title,active,id_cms_category]",
    }
    if limit:
        params["limit"] = f"{offset},{limit}"
    return ws_get("content_management_system", params=params)


def get_cms_page(cms_id: int) -> dict:
    """Get CMS page content."""
    return ws_get("content_management_system", cms_id)


def update_cms_page(cms_id: int, fields: dict) -> str:
    """Update CMS page content.

    fields: dict like {"meta_title": "New Title", "content": "<p>New content</p>"}
    """
    current = ws_get("content_management_system", cms_id)
    page = current.get("content_management_system", current)

    xml_parts = ["<?xml version='1.0' encoding='UTF-8'?>", "<prestashop>", "<content>"]
    xml_parts.append(f"  <id>{cms_id}</id>")

    lang_fields = {"meta_title", "meta_description", "meta_keywords", "content", "link_rewrite"}
    for key, val in page.items():
        if key == "id":
            continue
        new_val = fields.get(key, val)
        if key in lang_fields and isinstance(val, dict) and "language" in val:
            langs = val["language"]
            if isinstance(langs, list):
                xml_parts.append(f"  <{key}>")
                for lang in langs:
                    lid = lang.get("attrs", lang).get("id", lang.get("id", "1"))
                    text = fields.get(key, lang.get("value", ""))
                    xml_parts.append(f'    <language id="{lid}"><![CDATA[{text}]]></language>')
                xml_parts.append(f"  </{key}>")
                continue
        xml_parts.append(f"  <{key}><![CDATA[{new_val}]]></{key}>")

    xml_parts.extend(["</content>", "</prestashop>"])
    resp = ws_put("content_management_system", cms_id, "\n".join(xml_parts))
    return f"CMS page {cms_id} updated (HTTP {resp.status_code})"


def create_cms_page(
    title: str,
    content: str,
    cms_category_id: int = 1,
    active: bool = True,
) -> str:
    """Create a new CMS page."""
    link_rewrite = title.lower().replace(" ", "-")
    xml = f"""<?xml version='1.0' encoding='UTF-8'?>
<prestashop>
<content>
  <id_cms_category>{cms_category_id}</id_cms_category>
  <active>{'1' if active else '0'}</active>
  <meta_title><language id="1"><![CDATA[{title}]]></language></meta_title>
  <content><language id="1"><![CDATA[{content}]]></language></content>
  <link_rewrite><language id="1"><![CDATA[{link_rewrite}]]></language></link_rewrite>
</content>
</prestashop>"""
    resp = ws_post("content_management_system", xml)
    return f"CMS page created (HTTP {resp.status_code})"
