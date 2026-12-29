"""Sandbox entrypoint: validate PREDICTED.json, then copy it to /output.

Offline and stdlib-only. Validation only gates the copy: on success the
output file is a byte-for-byte copy of PREDICTED.json, exactly as before.
"""

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path


def fail(message):
    """Exit with a clear, single-line error message."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def require_string(container, field, where):
    """Return container[field] if it is a non-empty string, else fail."""
    value = container.get(field)
    if not isinstance(value, str) or not value.strip():
        fail(f"PREDICTED.json: missing or empty '{field}' in {where}")
    return value


def validate(payload):
    """Check the required bind fields of a parsed PREDICTED.json payload."""
    if not isinstance(payload, dict):
        fail("PREDICTED.json: top level must be a JSON object")

    require_string(payload, "handle", "top level")

    order = payload.get("order")
    if not isinstance(order, dict):
        fail("PREDICTED.json: missing 'order' object (bind receipt)")
    order_agent_id = require_string(order, "agent_id", "'order'")
    order_id = require_string(order, "id", "'order'")

    receipt = payload.get("receipt")
    if not isinstance(receipt, dict):
        fail("PREDICTED.json: missing 'receipt' object (bind receipt)")
    receipt_agent_id = require_string(receipt, "agent_id", "'receipt'")
    receipt_order_id = require_string(receipt, "order_id", "'receipt'")

    if receipt_agent_id != order_agent_id:
        fail("PREDICTED.json: 'agent_id' differs between 'order' and 'receipt'")
    if receipt_order_id != order_id:
        fail("PREDICTED.json: 'receipt.order_id' does not match 'order.id'")


def main():
    src = Path(__file__).with_name("PREDICTED.json")
    if not src.is_file():
        fail(f"PREDICTED.json not found next to main.py: {src}")

    try:
        payload = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"PREDICTED.json is not valid JSON: {exc}")

    validate(payload)

    out = Path("/output")
    out.mkdir(parents=True, exist_ok=True)
    destination = out / "PREDICTED.json"

    # Atomic write: stage the exact source bytes in a temp file inside
    # /output, verify the staged bytes hash identically to the source,
    # then rename over the destination so readers never see a partial file.
    data = src.read_bytes()
    fd, tmp_name = tempfile.mkstemp(dir=out, prefix=".PREDICTED.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        staged = Path(tmp_name).read_bytes()
        if hashlib.sha256(staged).digest() != hashlib.sha256(data).digest():
            fail("staged copy does not match PREDICTED.json; not publishing")
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, destination)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise

    print("wrote", destination)


if __name__ == "__main__":
    main()
