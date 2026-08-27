"""Validate LinkedIn profile URLs and extract the public identifier (slug).

Accepts full URLs, scheme-less strings, country subdomains, trailing slashes,
query strings and extra path segments (e.g. ``/recent-activity/``). Also accepts
legacy ``/pub/...`` profile paths, which LinkedIn redirects to the modern
``/in/<slug>`` form.

Rejects non-LinkedIn domains, non-profile LinkedIn paths (companies, jobs,
schools, posts, ...), empty identifiers and malformed identifiers.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse

_PROFILE_HOST_SUFFIX = "linkedin.com"

_SLUG_RE = re.compile(r"^[A-Za-z0-9-]{1,100}$")
_PROFILE_PATH_RE = re.compile(r"^/(?P<kind>in|pub)/(?P<slug>[^/?#]+)")


class InvalidProfileUrl(ValueError):
    """Raised when a value is not a valid, profile-shaped LinkedIn URL."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(message)


@dataclass(frozen=True)
class ProfileUrl:
    """A validated LinkedIn profile URL."""

    slug: str
    canonical_url: str
    legacy_pub: bool = False


def _is_linkedin_host(hostname: str | None) -> bool:
    if not hostname:
        return False
    host = hostname.lower().rstrip(".")
    return host == _PROFILE_HOST_SUFFIX or host.endswith("." + _PROFILE_HOST_SUFFIX)


def parse_profile_url(value: str) -> ProfileUrl:
    if not value or not value.strip():
        raise InvalidProfileUrl("empty", "URL must not be empty")

    raw = value.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", raw):
        raw = "https://" + raw.lstrip("/")

    parsed = urlparse(raw)

    if parsed.scheme not in ("http", "https"):
        raise InvalidProfileUrl("unsupported_scheme", "URL must use http or https")

    if not _is_linkedin_host(parsed.hostname):
        raise InvalidProfileUrl("invalid_domain", "URL is not a LinkedIn URL")

    match = _PROFILE_PATH_RE.match(parsed.path)
    if not match:
        raise InvalidProfileUrl("not_a_profile", "URL is not a LinkedIn profile URL")

    kind = match.group("kind")
    slug = match.group("slug")

    if not _SLUG_RE.match(slug):
        raise InvalidProfileUrl("invalid_slug", f"Invalid profile identifier: {slug!r}")

    if kind == "pub":
        rest = parsed.path[len("/pub/") :].rstrip("/")
        return ProfileUrl(
            slug=slug,
            canonical_url=f"https://www.linkedin.com/pub/{rest}",
            legacy_pub=True,
        )

    return ProfileUrl(slug=slug, canonical_url=f"https://www.linkedin.com/in/{slug}")
