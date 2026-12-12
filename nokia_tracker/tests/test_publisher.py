"""Testy czystych funkcji publishera — bez żywego brokera MQTT
(BLUEPRINT §5: zero żywego I/O w testach)."""
from nokia_tracker.publisher import (_ENTITIES, MQTTPublisher, discovery_payloads,
                                     render_attrs, render_values)


def test_discovery_payloads_has_topic_per_entity():
    payloads = discovery_payloads("0.1.0")
    assert len(payloads) == len(_ENTITIES)


def test_discovery_payload_sensor_shape():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/price_eur/config"]
    assert p["name"] == "Price EUR"
    assert p["unique_id"] == "nokia_tracker_price_eur"
    assert p["state_topic"] == "nokia_tracker/sensors/price_eur/state"
    assert p["availability_topic"] == "nokia_tracker/availability"
    assert p["unit_of_measurement"] == "EUR"
    assert p["state_class"] == "measurement"
    assert "device_class" not in p  # pułapka #2 z BLUEPRINT: EUR bez device_class monetary
    assert p["device"]["identifiers"] == ["nokia_tracker"]
    assert p["device"]["sw_version"] == "0.1.0"


def test_discovery_payload_binary_sensor_shape():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/binary_sensor/nokia_tracker/market_open/config"]
    assert p["name"] == "Market Open"
    assert p["unique_id"] == "nokia_tracker_market_open"
    assert "unit_of_measurement" not in p


def test_discovery_payload_omits_absent_optional_fields():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/trend/config"]
    assert "unit_of_measurement" not in p
    assert "device_class" not in p
    assert "state_class" not in p


def test_render_values_rounds_floats():
    values = {"price_eur": 8.2619999999}
    out = render_values(values)
    assert out["price_eur"] == "8.262"


def test_render_values_missing_key_is_unknown():
    out = render_values({})
    assert out["price_eur"] == "unknown"
    assert out["sma_20"] == "unknown"


def test_render_values_binary_sensor_on_off():
    assert render_values({"market_open": True})["market_open"] == "ON"
    assert render_values({"market_open": False})["market_open"] == "OFF"
    assert render_values({})["market_open"] == "OFF"  # brak = domyślnie zamknięta


def test_render_values_passes_through_strings():
    out = render_values({"trend": "silny wzrost", "market_state": "sesja otwarta"})
    assert out["trend"] == "silny wzrost"
    assert out["market_state"] == "sesja otwarta"


def test_discovery_payload_ericsson_uses_sek():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/ericsson_price/config"]
    assert p["unit_of_measurement"] == "SEK"


def test_discovery_payload_alpha_verdict_has_no_unit():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/alpha_verdict/config"]
    assert "unit_of_measurement" not in p


def test_all_entity_slugs_unique():
    slugs = [e.slug for e in _ENTITIES]
    assert len(slugs) == len(set(slugs))


def test_discovery_payload_top_news_has_json_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/top_news/config"]
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/top_news/attrs"


def test_discovery_payload_sentiment_score_no_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/sentiment_score/config"]
    assert "json_attributes_topic" not in p


def test_render_attrs_only_entities_with_has_attrs():
    out = render_attrs({"top_news_attrs": {"items": [1, 2]}, "sentiment_score_attrs": {"x": 1}})
    assert out == {"top_news": '{"items": [1, 2]}'}


def test_render_attrs_missing_key_omitted():
    assert render_attrs({}) == {}


def test_discovery_payload_forecast_1w_has_json_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/forecast_1w_eur/config"]
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/forecast_1w_eur/attrs"
    assert p["unit_of_measurement"] == "EUR"


def test_discovery_payload_ai_recommendation_has_json_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/ai_recommendation/config"]
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/ai_recommendation/attrs"


def test_discovery_payload_sets_object_id_to_force_stable_entity_id():
    # object_id wymusza entity_id = sensor.<object_id> niezależnie od 'name' —
    # zapobiega klasie błędu z kroku 7 (entity_id ustala się przy pierwszej
    # rejestracji z device.name+name i już się nie zmienia przy zmianie name).
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/forecast_1w_eur/config"]
    assert p["object_id"] == "nokia_tracker_forecast_1w_eur"
    assert p["object_id"] == p["unique_id"]


def test_discovery_payload_forecast_accuracy_pct_no_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/forecast_accuracy_pct/config"]
    assert "json_attributes_topic" not in p
    assert p["unit_of_measurement"] == "%"


def test_discovery_payload_lots_entities_present_with_object_id():
    payloads = discovery_payloads("0.1.0")
    for slug in ("lots_total_qty", "lots_open_count", "lots_cost_basis_pln",
                 "realized_income_pln", "realized_tax_pln"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["unique_id"] == f"nokia_tracker_{slug}"


def test_discovery_payload_lots_open_count_has_json_attributes_topic():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/lots_open_count/config"]
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/lots_open_count/attrs"


def test_discovery_payload_lots_cost_basis_pln_is_monetary_pln():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/lots_cost_basis_pln/config"]
    assert p["unit_of_measurement"] == "PLN"
    assert p["device_class"] == "monetary"


def test_discovery_payload_market_value_eur_is_monetary_total():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/market_value_eur/config"]
    assert p["device_class"] == "monetary"
    assert p["state_class"] == "total"
    assert p["unit_of_measurement"] == "EUR"


def test_discovery_payload_avg_cost_eur_not_monetary():
    # avg_cost_eur to CENA per akcję (jak price_eur) — measurement, bez
    # device_class, nie 'wartość portfela' (BLUEPRINT §2 pułapka #2).
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/avg_cost_eur/config"]
    assert "device_class" not in p
    assert p["state_class"] == "measurement"


def test_discovery_payload_unrealized_pnl_pct_not_monetary():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/unrealized_pnl_pct/config"]
    assert "device_class" not in p
    assert p["unit_of_measurement"] == "%"


def test_discovery_payload_reclaimable_from_finland_eur_monetary_total():
    payloads = discovery_payloads("0.1.0")
    p = payloads["homeassistant/sensor/nokia_tracker/reclaimable_from_finland_eur/config"]
    assert p["device_class"] == "monetary"
    assert p["state_class"] == "total"


def test_discovery_payload_pit38_and_whatif_entities_present_with_object_id():
    payloads = discovery_payloads("0.1.0")
    for slug in ("pit38_income_pln", "pit38_tax_pln", "pit38_dividend_due_pln",
                 "pit38_reclaimable_pln", "whatif_sell_all_tax_pln"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["unique_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["device_class"] == "monetary"
        assert payloads[key]["unit_of_measurement"] == "PLN"


# --- krok 25 (0.9.0): wyniki - XIRR/TWR/atrybucja/benchmark ---

def test_discovery_payload_results_entities_present():
    payloads = discovery_payloads("0.9.0")
    pct_slugs = ("xirr_own_pct", "twr_pct")
    pln_slugs = ("fx_effect_pln", "benchmark_omxh25_counterfactual_pln")
    for slug in pct_slugs + pln_slugs:
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
    for slug in pct_slugs:
        assert payloads[f"homeassistant/sensor/nokia_tracker/{slug}/config"][
            "unit_of_measurement"] == "%"
    for slug in pln_slugs:
        p = payloads[f"homeassistant/sensor/nokia_tracker/{slug}/config"]
        assert p["unit_of_measurement"] == "PLN"
        assert p["device_class"] == "monetary"


# --- krok 26 (docs/PLAN_KROK_26_doradca.md): doradca planu pracowniczego ---

def test_discovery_payload_advisor_entities_present_with_object_id():
    payloads = discovery_payloads("0.10.0")
    for slug in ("forfeit_value_pln", "concentration_pct", "vest_this_year_qty"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["unique_id"] == f"nokia_tracker_{slug}"


def test_discovery_payload_forfeit_value_pln_is_monetary_total():
    payloads = discovery_payloads("0.10.0")
    p = payloads["homeassistant/sensor/nokia_tracker/forfeit_value_pln/config"]
    assert p["unit_of_measurement"] == "PLN"
    assert p["device_class"] == "monetary"
    assert p["state_class"] == "total"


def test_discovery_payload_concentration_pct_not_monetary():
    payloads = discovery_payloads("0.10.0")
    p = payloads["homeassistant/sensor/nokia_tracker/concentration_pct/config"]
    assert p["unit_of_measurement"] == "%"
    assert "device_class" not in p
    assert p["state_class"] == "measurement"


# --- krok 27 (0.11.0): straty z lat ubiegłych ---

def test_discovery_payload_losses_entities_present_with_object_id():
    payloads = discovery_payloads("0.11.0")
    for slug in ("loss_available_pln", "loss_used_this_year_pln"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["unique_id"] == f"nokia_tracker_{slug}"


def test_discovery_payload_losses_entities_are_monetary_total_sensors():
    payloads = discovery_payloads("0.11.0")
    for slug in ("loss_available_pln", "loss_used_this_year_pln"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        p = payloads[key]
        assert p["unit_of_measurement"] == "PLN"
        assert p["device_class"] == "monetary"
        assert p["state_class"] == "total"


# --- kalendarz dywidend (krok 30, 0.14.0) ---

def test_discovery_payload_dividend_outlook_entities_present_with_object_id():
    payloads = discovery_payloads("0.14.0")
    for slug in ("next_dividend_date", "dividend_next_12m_gross_eur",
                 "dividend_next_12m_net_pln"):
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        assert key in payloads
        assert payloads[key]["object_id"] == f"nokia_tracker_{slug}"
        assert payloads[key]["unique_id"] == f"nokia_tracker_{slug}"


def test_discovery_payload_next_dividend_date_has_json_attributes_topic():
    payloads = discovery_payloads("0.14.0")
    p = payloads["homeassistant/sensor/nokia_tracker/next_dividend_date/config"]
    assert p["json_attributes_topic"] == "nokia_tracker/sensors/next_dividend_date/attrs"
    # data, nie liczba - żadnej jednostki/klasy urządzenia (ta sama zasada co
    # next_vest_date - BLUEPRINT §2 pitfall #2, publisher.py:40-43)
    assert "device_class" not in p or p["device_class"] == "date"


def test_discovery_payload_dividend_next_12m_entities_are_monetary_total():
    payloads = discovery_payloads("0.14.0")
    for slug, unit in [("dividend_next_12m_gross_eur", "EUR"),
                       ("dividend_next_12m_net_pln", "PLN")]:
        key = f"homeassistant/sensor/nokia_tracker/{slug}/config"
        p = payloads[key]
        assert p["unit_of_measurement"] == unit
        assert p["device_class"] == "monetary"
        assert p["state_class"] == "total"


def test_discovery_payload_dividend_outlook_slugs_avoid_forecast_prefix():
    """Krok 30: `forecast_*` jest zajęte przez prognozy CENOWE - kolizja nazwy
    pomyliłaby dwie zupełnie różne rzeczy (patrz dividend_outlook.py docstring)."""
    payloads = discovery_payloads("0.14.0")
    for slug in ("next_dividend_date", "dividend_next_12m_gross_eur",
                 "dividend_next_12m_net_pln"):
        assert not slug.startswith("forecast")


def test_publish_import_status_publishes_only_that_entity():
    pub = MQTTPublisher("host", 1883, "", "")
    sent = []
    pub._client.publish = lambda topic, payload, retain=False: sent.append((topic, payload))
    pub._connected = True
    pub.publish_import_status({"last_ok": None, "last_ok_attrs": {"last_error": "OSError"}})
    assert sent == [("nokia_tracker/sensors/last_ok/state", "None"),
                    ("nokia_tracker/sensors/last_ok/attrs", '{"last_error": "OSError"}')]


def test_failed_first_run_does_not_overwrite_sensors_on_connect():
    pub = MQTTPublisher("host", 1883, "", "")
    pub.publish_import_status({"last_ok": "a", "last_ok_attrs": {}})
    sent = []
    pub._client.publish = lambda topic, payload, retain=False: sent.append(topic)
    pub._on_connect(pub._client, None, None, 0)
    states = [t for t in sent if t.startswith("nokia_tracker/sensors/") and t.endswith("/state")]
    assert states == ["nokia_tracker/sensors/last_ok/state"]
