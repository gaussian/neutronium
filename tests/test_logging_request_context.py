import json
import logging
from dataclasses import replace

from neutronium.logging.filters import ContextFilter
from neutronium.logging.formatters import JsonFormatter
from neutronium.telemetry import RequestFacts
from neutronium.telemetry.context import clear_request_context, set_request_context
from neutronium.telemetry.sinks.access_log import AccessLogSink


def test_request_logs_carry_method_and_path(caplog):
    caplog.set_level(logging.INFO)
    caplog.handler.addFilter(ContextFilter())
    try:
        set_request_context(request_id="r1", http_method="POST", http_path="/hooks/")
        logging.getLogger(__name__).warning("anonymous warning")
        # Anonymous: no access-log line. Authenticated: its own `extra` values win.
        facts = RequestFacts(method="GET", path="/own/", status_code=200)
        AccessLogSink().emit(facts)
        AccessLogSink().emit(replace(facts, user_is_authenticated=True))
        clear_request_context()
        logging.getLogger(__name__).warning("outside request")
    finally:
        clear_request_context()

    lines = [json.loads(JsonFormatter().format(r)) for r in caplog.records]
    warning, access, outside = lines
    assert (warning["http.method"], warning["http.path"]) == ("POST", "/hooks/")
    assert warning["request_id"] == access["request_id"] == "r1"
    assert access["message"] == "Authenticated HTTP request"
    assert (access["http.method"], access["http.path"]) == ("GET", "/own/")
    assert access["http.status_code"] == 200
    assert not {"http.method", "http.path", "request_id"} & outside.keys()
