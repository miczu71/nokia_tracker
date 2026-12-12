"""Encja „Ostatni udany import” (monitor importów HA)."""
from datetime import datetime, timezone

from nokia_tracker import import_status
from nokia_tracker.publisher import discovery_payloads, render_values

_T1 = datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc)
_T2 = datetime(2026, 1, 1, 10, 10, tzinfo=timezone.utc)


def test_success_sets_last_ok_and_clears_error(conn):
    import_status.record(conn, error=ValueError("x"), now=_T1)
    out = import_status.record(conn, now=_T2)
    assert out["last_ok"] == _T2.isoformat()
    assert out["last_ok_attrs"] == {"last_attempt": _T2.isoformat(), "last_error": None}


def test_failure_keeps_last_ok_and_reports_type_only(conn):
    import_status.record(conn, now=_T1)
    out = import_status.record(conn, error=ValueError("tajna treść"), now=_T2)
    assert out["last_ok"] == _T1.isoformat()
    assert out["last_ok_attrs"] == {"last_attempt": _T2.isoformat(), "last_error": "ValueError"}


def test_failure_before_first_success_has_no_last_ok(conn):
    out = import_status.record(conn, error=OSError(), now=_T1)
    assert out["last_ok"] is None
    assert render_values(out)["last_ok"] == "None"  # HA MQTT: stan unknown


def test_discovery_payload_last_ok():
    p = discovery_payloads("0.1.0")["homeassistant/sensor/nokia_tracker/last_ok/config"]
    assert p["name"] == "Ostatni udany import"
    assert p["device_class"] == "timestamp"
    assert p["default_entity_id"] == "sensor.nokia_tracker_last_ok"
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/last_ok/attrs"
