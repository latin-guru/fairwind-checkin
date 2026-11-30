"""Open Graph and Twitter tags for the public demo URL, plus the preview image."""

PUBLIC = "https://fairwind-checkin-demo.onrender.com"
IMAGE = PUBLIC + "/static/og-preview.png"
AGENCY = "Fairwind Travel Advisors"
PROJECT = "Fairwind Travel Guest Check-in"
DESCRIPTION = (
    "Consent-based travel guest check-in for Fairwind Travel Advisors, a fictional agency, "
    "flowing into HubSpot contact properties and traveler segments. Sample data."
)
ALT = (
    "Fairwind Travel Guest Check-in, a sample-data portfolio demo for the fictional "
    "agency Fairwind Travel Advisors."
)


def test_landing_page_has_preview_tags(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    assert f'<meta property="og:title" content="{PROJECT}">' in html
    assert '<meta property="og:site_name" content="Fairwind Travel Advisors">' in html
    assert f'<meta property="og:description" content="{DESCRIPTION}">' in html
    assert f'<meta property="og:image" content="{IMAGE}">' in html
    assert '<meta property="og:image:width" content="1200">' in html
    assert '<meta property="og:image:height" content="627">' in html
    assert f'<meta property="og:image:alt" content="{ALT}">' in html
    assert f'<meta property="og:url" content="{PUBLIC}">' in html
    assert '<meta property="og:type" content="website">' in html
    assert '<meta name="twitter:card" content="summary_large_image">' in html
    assert f'<meta name="twitter:title" content="{PROJECT}">' in html
    assert f'<meta name="twitter:description" content="{DESCRIPTION}">' in html
    assert f'<meta name="twitter:image" content="{IMAGE}">' in html
    assert f'<meta name="twitter:image:alt" content="{ALT}">' in html
    # The agency name is the full README/app name, not a shortened stand-in.
    assert html.count(AGENCY) >= 2
    assert "Fairwind Travel," not in html
    assert "Fairwind Travel<" not in html


def test_other_pages_keep_the_same_card(client):
    for path in ("/dashboard", "/mapping", "/opt-out"):
        html = client.get(path).text
        assert f'<meta property="og:image" content="{IMAGE}">' in html
        assert f'<meta property="og:url" content="{PUBLIC}{path}">' in html
        assert '<meta property="og:site_name" content="Fairwind Travel Advisors">' in html


def test_preview_png_is_public_and_named(client):
    response = client.get("/static/og-preview.png")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/png")
    data = response.content
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert int.from_bytes(data[16:20], "big") == 1200
    assert int.from_bytes(data[20:24], "big") == 627
    assert len(data) < 300 * 1024
    # Uncompressed PNG text chunks carry the names drawn on the card.
    assert b"Fairwind Travel Advisors" in data
    assert b"Fairwind Travel Guest Check-in" in data
    assert b"Built by Kevin Gaviria" in data or b"Kevin Gaviria" in data
