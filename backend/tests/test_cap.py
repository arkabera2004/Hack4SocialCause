"""CAP 1.2 export: XML structure, namespace, languages, areas and status."""
import xml.etree.ElementTree as ET

from app.services.cap import CAP_NS, alert_to_cap


class _FakeVillage:
    def __init__(self, name, district, lat, lng):
        self.name = name
        self.district = district
        self.lat = lat
        self.lng = lng


class _FakeAlert:
    def __init__(self):
        self.id = 42
        self.hazard = "flood"
        self.level = "Severe"
        self.message_en = "TeestaGuard ALERT: move to higher ground now."
        self.message_hi = "TeestaGuard चेतावनी: तुरंत ऊँचे स्थान पर जाएँ।"
        self.message_ne = "TeestaGuard चेतावनी: तुरुन्तै अग्लो ठाउँमा जानुहोस्।"
        from datetime import datetime, timezone
        self.created_at = datetime(2023, 10, 4, 1, 0, tzinfo=timezone.utc)


def _villages():
    return [
        _FakeVillage("Chungthang", "Mangan", 27.603, 88.646),
        _FakeVillage("Singtam", "Gangtok", 27.234, 88.497),
    ]


def test_cap_xml_parses_with_correct_namespace():
    xml = alert_to_cap(_FakeAlert(), _villages())
    root = ET.fromstring(xml)
    assert root.tag == f"{{{CAP_NS}}}alert"


def test_cap_has_three_info_blocks_with_expected_languages():
    xml = alert_to_cap(_FakeAlert(), _villages())
    root = ET.fromstring(xml)
    infos = root.findall(f"{{{CAP_NS}}}info")
    assert len(infos) == 3
    languages = {info.find(f"{{{CAP_NS}}}language").text for info in infos}
    assert languages == {"en-IN", "hi-IN", "ne-IN"}


def test_cap_has_one_area_per_village_in_each_info_block():
    xml = alert_to_cap(_FakeAlert(), _villages())
    root = ET.fromstring(xml)
    for info in root.findall(f"{{{CAP_NS}}}info"):
        areas = info.findall(f"{{{CAP_NS}}}area")
        assert len(areas) == 2
        descs = {a.find(f"{{{CAP_NS}}}areaDesc").text for a in areas}
        assert descs == {"Chungthang, Mangan", "Singtam, Gangtok"}


def test_cap_status_is_always_exercise():
    xml = alert_to_cap(_FakeAlert(), _villages())
    root = ET.fromstring(xml)
    assert root.find(f"{{{CAP_NS}}}status").text == "Exercise"


def test_cap_hindi_and_nepali_text_round_trips_through_utf8():
    xml = alert_to_cap(_FakeAlert(), _villages())
    encoded = xml.encode("utf-8")
    decoded = encoded.decode("utf-8")
    root = ET.fromstring(decoded)
    infos = {info.find(f"{{{CAP_NS}}}language").text: info for info in root.findall(f"{{{CAP_NS}}}info")}
    assert infos["hi-IN"].find(f"{{{CAP_NS}}}description").text == "TeestaGuard चेतावनी: तुरंत ऊँचे स्थान पर जाएँ।"
    assert infos["ne-IN"].find(f"{{{CAP_NS}}}description").text == "TeestaGuard चेतावनी: तुरुन्तै अग्लो ठाउँमा जानुहोस्।"
