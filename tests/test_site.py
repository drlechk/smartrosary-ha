import runpy
from pathlib import Path
from urllib.parse import unquote


def test_site():
    site = runpy.run_path("site/build.py")
    assert len(site["LANGS"]) == 6
    for lang in site["LANGS"]:
        html = unquote(site["render"](lang))
        assert html.count("/blueprint_import/") == 3
        assert 'id="views"' in html
        assert 'class="sr-mast"' in html and '<span>Smart Home</span>' in html
        assert 'id="view"' in html and 'id="sr-mode"' in html
        assert "aspect-ratio:1600 / 520" in Path("site/style.css").read_text()
        for flavor in ("light", "dark"):
            for suffix in ("", "-light", "-reminder", "-battery"):
                name = f"{lang}-{flavor}{suffix}.webp"
                assert (Path("site/assets") / name).stat().st_size > 5000
                if flavor == "light":
                    assert name in html
