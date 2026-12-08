"""Common Alerting Protocol (CAP) 1.2 export for one alert. stdlib ElementTree only."""
import xml.etree.ElementTree as ET
from datetime import timedelta, timezone
from typing import Any

CAP_NS = "urn:oasis:names:tc:emergency:cap:1.2"
IST = timezone(timedelta(hours=5, minutes=30))

_SEVERITY = {"Severe": "Extreme", "High": "Severe", "Moderate": "Moderate", "Low": "Minor"}
_CATEGORY = {"flood": "Met", "glof": "Met", "landslide": "Geo"}
_EVENT_TEXT = {
    "flood": "Flood warning",
    "glof": "Glacial lake outburst flood warning",
    "landslide": "Landslide warning",
}
_LANG_TAGS = (("en", "en-IN"), ("hi", "hi-IN"), ("ne", "ne-IN"))


def _sub(parent: ET.Element, tag: str, text: str) -> ET.Element:
    el = ET.SubElement(parent, f"{{{CAP_NS}}}{tag}")
    el.text = text
    return el


def alert_to_cap(alert: Any, villages: list) -> str:
    """Render one alert as a CAP 1.2 XML document.

    This is a prototype export: status is always Exercise, never Actual, and
    `sender` must be replaced with the issuing authority's real CAP sender ID
    before this feeds a live system such as NDMA's SACHET.
    """
    ET.register_namespace("", CAP_NS)
    root = ET.Element(f"{{{CAP_NS}}}alert")

    _sub(root, "identifier", f"teestaguard-{alert.id}")
    _sub(root, "sender", "teestaguard@example.invalid")  # replace with the issuing authority's CAP sender ID
    sent = alert.created_at
    if sent.tzinfo is None:
        sent = sent.replace(tzinfo=timezone.utc)
    _sub(root, "sent", sent.astimezone(IST).isoformat())
    _sub(root, "status", "Exercise")
    _sub(root, "msgType", "Alert")
    _sub(root, "scope", "Public")

    event_text = _EVENT_TEXT.get(alert.hazard, "Flood warning")
    messages = {"en": alert.message_en, "hi": alert.message_hi, "ne": alert.message_ne}

    for lang_code, lang_tag in _LANG_TAGS:
        info = ET.SubElement(root, f"{{{CAP_NS}}}info")
        _sub(info, "language", lang_tag)
        _sub(info, "category", _CATEGORY.get(alert.hazard, "Met"))
        _sub(info, "event", event_text)
        _sub(info, "urgency", "Immediate")
        _sub(info, "severity", _SEVERITY.get(alert.level, "Minor"))
        _sub(info, "certainty", "Likely")
        _sub(info, "headline", f"{event_text} — {alert.level}")
        _sub(info, "description", messages[lang_code])
        _sub(info, "instruction", messages[lang_code])
        _sub(info, "contact", "112")

        for village in villages:
            area = ET.SubElement(info, f"{{{CAP_NS}}}area")
            _sub(area, "areaDesc", f"{village.name}, {village.district}")
            _sub(area, "circle", f"{village.lat},{village.lng} 3")

    return ET.tostring(root, encoding="unicode")
