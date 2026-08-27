import pytest

from app.linkedin.url import InvalidProfileUrl, parse_profile_url


@pytest.mark.parametrize(
    ("raw", "slug", "canonical"),
    [
        ("https://www.linkedin.com/in/williamhgates", "williamhgates", "https://www.linkedin.com/in/williamhgates"),
        ("https://www.linkedin.com/in/williamhgates/", "williamhgates", "https://www.linkedin.com/in/williamhgates"),
        ("https://is.linkedin.com/in/hallatomasdottir/", "hallatomasdottir", "https://www.linkedin.com/in/hallatomasdottir"),
        ("https://br.linkedin.com/in/joao-silva", "joao-silva", "https://www.linkedin.com/in/joao-silva"),
        ("linkedin.com/in/john-doe", "john-doe", "https://www.linkedin.com/in/john-doe"),
        ("www.linkedin.com/in/john-doe", "john-doe", "https://www.linkedin.com/in/john-doe"),
        ("https://www.linkedin.com/in/matthew-swift-8ba7529", "matthew-swift-8ba7529", "https://www.linkedin.com/in/matthew-swift-8ba7529"),
        ("https://www.linkedin.com/in/john-doe?trk=public_profile_nav-header-signin", "john-doe", "https://www.linkedin.com/in/john-doe"),
        ("https://www.linkedin.com/in/john-doe/recent-activity/", "john-doe", "https://www.linkedin.com/in/john-doe"),
        ("https://www.linkedin.com/in/john-doe/overlay/contact-info/", "john-doe", "https://www.linkedin.com/in/john-doe"),
        ("  https://www.linkedin.com/in/john-doe  ", "john-doe", "https://www.linkedin.com/in/john-doe"),
    ],
)
def test_valid_profile_urls(raw, slug, canonical):
    parsed = parse_profile_url(raw)
    assert parsed.slug == slug
    assert parsed.canonical_url == canonical
    assert parsed.legacy_pub is False


def test_legacy_pub_url_is_accepted_and_flagged():
    parsed = parse_profile_url("https://www.linkedin.com/pub/john-doe/1/234/567")
    assert parsed.legacy_pub is True
    assert parsed.slug == "john-doe"
    assert parsed.canonical_url == "https://www.linkedin.com/pub/john-doe/1/234/567"


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ("", "empty"),
        ("   ", "empty"),
        ("https://example.com/in/john", "invalid_domain"),
        ("https://notlinkedin.com/in/john", "invalid_domain"),
        ("https://linkedin.com.evil.com/in/john", "invalid_domain"),
        ("https://www.linkedin.com/company/acme", "not_a_profile"),
        ("https://www.linkedin.com/jobs/view/123", "not_a_profile"),
        ("https://www.linkedin.com/school/harvard", "not_a_profile"),
        ("https://www.linkedin.com/posts/john", "not_a_profile"),
        ("https://www.linkedin.com/in/", "not_a_profile"),
        ("https://www.linkedin.com/in", "not_a_profile"),
        ("https://www.linkedin.com/in/foo_bar", "invalid_slug"),
        ("https://www.linkedin.com/in/foo%20bar", "invalid_slug"),
        ("ftp://www.linkedin.com/in/john", "unsupported_scheme"),
    ],
)
def test_invalid_profile_urls(raw, code):
    with pytest.raises(InvalidProfileUrl) as exc:
        parse_profile_url(raw)
    assert exc.value.code == code
