"""Keep the published figures usable in both GitHub themes, without rerunning Chrome."""
import re

from PIL import Image, ImageSequence

from afm.setup import RESULTS, ROOT


def test_documentation_uses_themed_figures():
    for doc in [ROOT / "README.md", *ROOT.glob("docs/*.md")]:
        text = doc.read_text(encoding="utf-8")
        # A plain Markdown image would bypass theme selection.
        assert not re.search(r"!\[.*?\]\([^)]*results/", text), doc
        pictures = re.findall(r"<picture>(.*?)</picture>", text, re.S)
        assert len(pictures) == text.count("<img "), doc
        for picture in pictures:
            src, = re.findall(r'<img [^>]*src="([^"]+)"', picture)
            assert re.search(r'<img [^>]*alt="[^"]+"', picture), src
            light = doc.parent / src
            assert light.is_file() and not light.stem.endswith("_dark"), src
            sources = dict(re.findall(r'media="\(prefers-color-scheme: (\w+)\)" srcset="([^"]+)"', picture))
            assert sources == {"light": src, "dark": src.removesuffix(light.suffix) + "_dark" + light.suffix}


def test_figure_pairs_have_matching_geometry_and_playback():
    for path in RESULTS.iterdir():
        if path.suffix not in {".gif", ".png"} or path.stem.endswith("_dark"):
            continue
        with Image.open(path) as light, Image.open(path.with_stem(path.stem + "_dark")) as dark:
            assert light.size == dark.size, path
            assert light.info.get("loop") == dark.info.get("loop"), path
            for a, b in zip(ImageSequence.Iterator(light), ImageSequence.Iterator(dark), strict=True):
                assert a.info.get("duration") == b.info.get("duration"), path
                assert a.crop((0, 0, 1, 1)).convert("RGB").getpixel((0, 0)) == (255, 255, 255), path
                assert b.crop((0, 0, 1, 1)).convert("RGB").getpixel((0, 0)) == (13, 17, 23), path
