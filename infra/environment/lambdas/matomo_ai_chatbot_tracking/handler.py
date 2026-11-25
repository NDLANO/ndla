import base64
import gzip
import http.client
import json
import logging
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.parse import unquote, urlencode

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MATOMO_URL = os.environ["MATOMO_URL"].rstrip("/")
MATOMO_SITE_ID = int(os.environ["MATOMO_SITE_ID"])
SITE_BASE_URL = os.environ["SITE_BASE_URL"].rstrip("/")
USER_AGENT_REGEX = re.compile(
    "|".join(
        re.escape(p.strip())
        for p in os.environ["USER_AGENT_PATTERNS"].split(",")
        if p.strip()
    ),
    re.IGNORECASE,
)
TIMEOUT_SECONDS = 20
AMBIGUOUS_STATUS_CODES = {502, 504}

URL_EXCLUDE_REGEX = re.compile(
    r"^[^?]+\.(?:css|js|mjs|map|json|xml|webmanifest|manifest|png|jpe?g|gif|webp|avif|svg|ico|bmp|tiff?"
    r"|woff2?|ttf|otf|eot|rss|atom|wasm|txt)(?:\?|$)",
    re.IGNORECASE,
)
DOCUMENT_REGEX = re.compile(
    r"^[^?]+\.(?:pdf|docx?|xlsx?|pptx?|csv|json|txt|xml|epub|mobi|azw3|mp3|mp4|mpe?g|webm|mov|avi|ogg|wav"
    r"|flac|zip|gz|gzip|tgz|tar|bz2|tbz|7z|rar|dmg|exe|msi|apk|jar|md5|sig)(?:\?|$)",
    re.IGNORECASE,
)


def field(record: dict[str, Any], name: str) -> str:
    value = record.get(name)
    if value is None or value == "-":
        return ""
    return str(value)


def to_int(value: str) -> int | None:
    try:
        return int(value)
    except ValueError:
        return None


def build_tracking_request(log_event: dict[str, Any]) -> str | None:
    try:
        record = json.loads(log_event["message"])
    except (ValueError, TypeError):
        return None

    user_agent = unquote(field(record, "cs(User-Agent)"))
    if not USER_AGENT_REGEX.search(user_agent):
        return None
    if field(record, "cs-method").upper() != "GET":
        return None
    status = to_int(field(record, "sc-status"))
    if status is not None and 300 <= status < 400 and status != 304:
        return None

    host = field(record, "x-host-header").lower()
    base_url = f"https://{host}" if host else SITE_BASE_URL
    path = field(record, "cs-uri-stem") or "/"
    query = field(record, "cs-uri-query")
    url = f"{base_url}{path}?{query}" if query else f"{base_url}{path}"
    if URL_EXCLUDE_REGEX.search(url):
        return None

    timestamp = datetime.fromtimestamp(log_event["timestamp"] / 1000, tz=timezone.utc)
    params: dict[str, str | int] = {
        "idsite": MATOMO_SITE_ID,
        "rec": 1,
        "recMode": 1,
        "url": url,
        "ua": user_agent,
        "cdt": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "source": "CloudFront",
    }

    if status is not None:
        params["http_status"] = status
    bytes_sent = to_int(field(record, "sc-bytes"))
    if bytes_sent is not None:
        params["bw_bytes"] = bytes_sent
    try:
        params["pf_srv"] = round(float(field(record, "time-taken")) * 1000)
    except ValueError:
        pass
    if DOCUMENT_REGEX.search(url):
        params["download"] = url

    return "?" + urlencode(params)


def send_batch(requests: list[str]) -> None:
    body = json.dumps({"requests": requests}).encode()
    request = urllib.request.Request(
        f"{MATOMO_URL}/matomo.php",
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "User-Agent": "ndla-matomo-ai-chatbot-tracking",
        },
    )
    # Only raise (and let Lambda retry) when Matomo can't have stored anything: an error
    # from Matomo means the hits were neither tracked nor queued, and urllib raises
    # URLError only while connecting or sending, before Matomo sees the request.
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            content_type = response.headers.get_content_type()
            payload = response.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        if e.code in AMBIGUOUS_STATUS_CODES:
            logger.error(
                "Matomo returned %s, hits may be tracked, not retrying: %s",
                e.code,
                detail,
            )
            return
        raise RuntimeError(f"Matomo returned {e.code}: {detail}") from e
    except urllib.error.URLError:
        raise
    except (OSError, http.client.HTTPException) as e:
        logger.error(
            "No response from Matomo, hits may be tracked, not retrying: %r", e
        )
        return

    if content_type != "application/json":
        logger.info(
            "Matomo accepted %s hits (%s response)", len(requests), content_type
        )
        return
    try:
        result = json.loads(payload)
        logger.info(
            "Matomo bulk result: tracked=%s invalid=%s",
            result.get("tracked"),
            result.get("invalid"),
        )
    except ValueError:
        logger.info("Matomo bulk response: %s", payload[:500])


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, int]:
    data = json.loads(gzip.decompress(base64.b64decode(event["awslogs"]["data"])))
    if data.get("messageType") != "DATA_MESSAGE":
        return {"sent": 0, "skipped": 0}

    log_events = sorted(data.get("logEvents", []), key=lambda e: e["timestamp"])
    requests = [r for r in (build_tracking_request(e) for e in log_events) if r]

    if requests:
        send_batch(requests)

    summary = {"sent": len(requests), "skipped": len(log_events) - len(requests)}
    logger.info("Processed log events: %s", summary)
    return summary
