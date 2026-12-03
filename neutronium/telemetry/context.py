from contextvars import ContextVar

# set_request_context keyword -> ContextVar named after the log record attribute it fills.
# Adding a request-scoped log field is one entry here (plus JsonFormatter.CONTEXT_FIELDS).
CONTEXT_VARS: dict[str, ContextVar[str | None]] = {
    "request_id": ContextVar("request_id", default=None),
    "user_id": ContextVar("user_id", default=None),
    "client_ip": ContextVar("client_ip", default=None),
    "enterprise_id": ContextVar("enterprise_id", default=None),
    "http_method": ContextVar("http.method", default=None),
    "http_path": ContextVar("http.path", default=None),  # path only, no query string
}
request_id_var = CONTEXT_VARS["request_id"]
user_id_var = CONTEXT_VARS["user_id"]
client_ip_var = CONTEXT_VARS["client_ip"]
enterprise_id_var = CONTEXT_VARS["enterprise_id"]


def set_request_context(**values: object) -> None:
    """Set request context variables for logging (keywords: CONTEXT_VARS keys)."""
    if unknown := values.keys() - CONTEXT_VARS.keys():
        raise TypeError(f"unknown request context: {sorted(unknown)}")
    for key, value in values.items():
        if value is not None:
            CONTEXT_VARS[key].set(str(value))


def clear_request_context() -> None:
    """Clear all request context variables."""
    for var in CONTEXT_VARS.values():
        var.set(None)
