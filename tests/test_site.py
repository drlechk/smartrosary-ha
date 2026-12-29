import runpy
from pathlib import Path
from urllib.parse import unquote


def test_site():
    site = runpy.run_path("site/build.py")
    assert len(site["LANGS"]) == 6
    for lang in site["LANGS"]:
        html = unquote(site["render"](lang))
        base = "https://drlechk.github.io/smartrosary-ha/"
        assert f'rel="canonical" href="{base}{lang}.html"' in html
        for other in site["LANGS"]:
            assert f'hreflang="{other}" href="{base}{other}.html"' in html
        assert f'hreflang="x-default" href="{base}"' in html
        assert html.count("/blueprint_import/") == 3
        assert "Home Assistant" in site["DETAILS"][lang][2] and "C3" in html
        assert 'id="views"' in html
        assert 'class="sr-mast"' in html and '<span>Smart Home</span>' in html
        assert 'id="view"' in html and 'id="sr-mode"' in html
        assert 'class="hero sr-sky"' in html
        assert "aspect-ratio:1600 / 520" in Path("site/assets/base.css").read_text()
        assert 'id="changelogVersion"' in html
        assert 'id="prev"' in html and 'id="next"' in html
        for version, notes in site["RELEASES"].items():
            assert f'id="v{version}"' in html and notes[lang] in html
        for slug in ("light", "battery", "reminder"):
            assert f'<article id="{slug}">' in html
        for flavor in ("light", "dark"):
            for suffix in ("", "-light", "-reminder", "-battery"):
                name = f"{lang}-{flavor}{suffix}.webp"
                assert (Path("site/assets") / name).stat().st_size > 5000
                if flavor == "light":
                    assert name in html
