"""Official Cormak video client."""

import base64
import json
import os
import re
import time
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
from uuid import UUID


class CormakError(Exception):
    def __init__(self, code, status=None):
        self.code = code
        self.status = status
        super().__init__(code)


def image(path):
    """Prepare a local image for an inline API request."""
    with Path(path).open("rb") as file:
        data = file.read(2250001)
    if len(data) > 2250000:
        raise ValueError("Image exceeds 2,250,000 bytes")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError("Expected PNG, JPEG or WebP")
    return {"mime_type": mime, "data": base64.b64encode(data).decode("ascii")}


class Client:
    def __init__(self, api_key=None):
        self._key = api_key if api_key is not None else os.getenv("CORMAK_API_KEY", "")
        if not re.fullmatch("ck_live_[a-fA-F0-9]{64}", self._key):
            raise ValueError("Set CORMAK_API_KEY to a Cormak API key")

    def _call(self, path, body=None, timeout=40):
        conn = HTTPSConnection("api.cormak.app", timeout=timeout)
        headers = {"Content-Type": "application/json"}
        if path not in ("/quote", "/models"):
            headers["Authorization"] = "Bearer " + self._key
        try:
            conn.request(
                "GET" if body is None else "POST",
                "/v1" + path,
                None if body is None else json.dumps(body),
                headers,
            )
            response = conn.getresponse()
            try:
                data = json.loads(response.read(4000000))
            except ValueError:
                raise CormakError("invalid_response", response.status) from None
            if not isinstance(data, dict):
                raise CormakError("invalid_response", response.status)
            if not 200 <= response.status < 300:
                error = data.get("error")
                code = error.get("code") if isinstance(error, dict) else None
                raise CormakError(code or "http_error", response.status)
            return data
        except (OSError, HTTPException):
            raise CormakError("network_error") from None
        finally:
            conn.close()

    def account(self):
        return self._call("/account")

    def models(self):
        return self._call("/models")["videos"]

    def quote(self, **options):
        return self._call("/quote", {**options, "kind": "video"})

    def submit(self, *, request_id, max_credits, **options):
        """Start a paid job. Persist a fresh UUID before the first attempt."""
        uid = str(UUID(str(request_id)))
        if type(max_credits) is not int or max_credits < 1:
            raise ValueError("Expected a positive integer credit limit")
        price = self.quote(**options)
        if price["currency"] != "ai_credits" or price["credits"] > max_credits:
            raise CormakError("quote_changed")
        return self._call(
            "/videos",
            {
                **options,
                "request_id": uid,
            },
        )

    def status(self, job_id, *, timeout=40):
        job = self._call("/jobs/" + str(UUID(str(job_id))), timeout=timeout)
        if job.get("kind") != "video":
            raise CormakError("unexpected_job")
        return job

    def wait(self, job_id, *, timeout=900, interval=10):
        """Return signed output metadata. Timeout leaves the cloud job running."""
        if interval <= 0:
            raise ValueError("Expected a positive interval")
        end = time.monotonic() + timeout
        while (left := end - time.monotonic()) > 0:
            job = self.status(job_id, timeout=min(left, 40))
            if job.get("status") == "complete":
                output = job.get("output") or {}
                if not str(output.get("url", "")).startswith("https://"):
                    raise CormakError("missing_output")
                return output
            if job.get("status") != "running":
                error = job.get("error")
                raise CormakError(
                    (error.get("code") if isinstance(error, dict) else error)
                    or "result_unknown"
                )
            time.sleep(max(0, min(interval, end - time.monotonic())))
        raise TimeoutError(str(job_id))
