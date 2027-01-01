"""Optional single-machine reviewer. No automatic pulls, fallback or retries."""

import http.client
import time

from .data import MAX_BYTES, canonical, parse, require

MODEL = "qwen3.8:27b-mxfp8"
MODEL_SHA = "569f507f4d148f523352c03586a9a0ac26b0e0b35137f41a9b2cb83666946002"
ENGINE = "0.40.26"
OPTIONS = {"temperature": 0, "num_ctx": 8192, "num_predict": 1024}
REVIEW = {
    "type": "object",
    "properties": {"bad": {"type": "array", "items": {"type": "integer"}}},
    "required": ["bad"],
    "additionalProperties": False,
}
ITEM = {
    "type": "object",
    "properties": {
        "slot": {"type": "integer"},
        "x": {"type": "array", "items": {"type": "integer"}},
        "expect": {"type": "string"},
    },
    "required": ["slot", "x", "expect"],
    "additionalProperties": False,
}
REPAIR = {
    "type": "object",
    "properties": {"rows": {"type": "array", "items": ITEM}},
    "required": ["rows"],
    "additionalProperties": False,
}


RECOMPUTE = {
    "type": "object",
    "properties": {"predictions": {"type": "array", "items": {"type": "string"}}},
    "required": ["predictions"],
    "additionalProperties": False,
}


def _http(route, data=None):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        conn.request(
            "GET" if data is None else "POST", "/api/" + route, data, {"Content-Type": "application/json"}
        )
        response = conn.getresponse()
        raw = response.read(MAX_BYTES + 1)
        require(
            response.status == 200 and len(raw) <= MAX_BYTES, f"local server status {response.status}"
        )
        return parse(raw)
    finally:
        conn.close()


def identity():
    info = _http("version")
    matches = [m for m in _http("tags")["models"] if m["name"] == MODEL]
    require(
        info["version"] == ENGINE and len(matches) == 1 and matches[0]["digest"] == MODEL_SHA,
        "study identity differs from installed model or runtime",
    )
    return {"model": MODEL, "digest": MODEL_SHA, "server": ENGINE, "options": OPTIONS, "think": False}


def request(job):
    return {
        "model": MODEL,
        "stream": False,
        "think": False,
        "messages": [
            {"role": "user", "content": job["instruction"] + "\n" + canonical(job["display"]).decode()}
        ],
        "format": {"review": REVIEW, "recompute": RECOMPUTE}.get(job["kind"], REPAIR),
        "options": {**OPTIONS, "seed": int(job["token"][:7], 16)},
    }


def call(job):
    """Wall time includes request encoding, local inference, response reading and JSON decoding."""
    start = time.monotonic_ns()
    reply = _http("chat", canonical(request(job)))
    require(reply["model"] == MODEL and reply["done"] is True, "provider completion")
    raw = reply["message"]["content"]
    require(type(raw) is str, "non-string completion")
    stats = {
        k: reply.get(k)
        for k in ("load_duration", "prompt_eval_count", "eval_count", "total_duration", "done_reason")
    }
    require(
        type(stats["prompt_eval_count"]) is int
        and 0 < stats["prompt_eval_count"] <= 7168
        and type(stats["eval_count"]) is int
        and 0 <= stats["eval_count"] <= 1024,
        "provider bounds",
    )
    return {
        "raw": raw,
        "stats": stats,
        "elapsed_ns": time.monotonic_ns() - start,
        "ok": stats["done_reason"] == "stop",
    }
