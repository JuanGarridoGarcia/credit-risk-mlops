"""Draws the pictures of the README from the pages of this folder and from the site in ``web/``.

GitHub shows no font of its own choice in a README, so its text is drawn: edit the HTML here,
run ``make readme-images``, and copy the new words to the ``alt`` of the picture in README.md.
The logos are from Simple Icons 13.21 (CC0). ``captures/`` holds real captures of a session in AWS,
cropped.
"""

import functools
import os
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

import imagequant
from PIL import Image, ImageDraw
from playwright.sync_api import Browser, Page, sync_playwright

SOURCE = Path(__file__).resolve().parent
IMAGES = SOURCE.parent
ROOT = IMAGES.parent.parent
SCREENS = ROOT / "build" / "readme"  # screenshots of the site, used inside other drawings
LOAN = "loan.html?id=40198337"
WIDE, PHONE = 1012, 480  # the width of a README on a computer, and one for phones
CORNER = 35


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        """One line per file served says nothing here."""


@contextmanager
def site() -> Iterator[str]:
    """The folder ``web/`` served on a free port."""
    handler = functools.partial(Quiet, directory=str(ROOT / "web"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/"
    finally:
        server.shutdown()


def save(png: bytes, path: Path, *, rounded: bool = False, dithering: float = 0.0) -> None:
    """Few colours, so that the repository stays small."""
    image = Image.open(BytesIO(png)).convert("RGBA")
    if rounded:
        mask = Image.new("L", image.size, 0)
        box = (0, 0, image.width - 1, image.height - 1)
        ImageDraw.Draw(mask).rounded_rectangle(box, CORNER, fill=255)
        image.putalpha(mask)
    path.parent.mkdir(parents=True, exist_ok=True)
    imagequant.quantize_pil_image(image, dithering_level=dithering, max_colors=256).save(path)


def page_of(browser: Browser, width: int, height: int, scale: float) -> Page:
    return browser.new_page(
        viewport={"width": width, "height": height},
        device_scale_factor=scale,
        reduced_motion="reduce",
    )


def screens(browser: Browser, url: str) -> None:
    """The pages of the site that appear inside the drawings."""
    SCREENS.mkdir(parents=True, exist_ok=True)
    cover = page_of(browser, 1280, 800, 2)
    small = page_of(browser, 1280, 860, 1.25)
    for page, prefix, names in (
        (cover, "", {"loans": "loans.html", "loan": LOAN}),
        (small, "small-", {"loans": "loans.html", "loan": LOAN, "how": "how.html"}),
    ):
        for name, address in names.items():
            page.goto(url + address, wait_until="networkidle")
            page.screenshot(path=SCREENS / f"{prefix}{name}.png")


def what_if(browser: Browser, url: str) -> None:
    """The animation: the income and the credit score of one loan move and the models answer."""
    page = page_of(browser, 1280, 1300, 1.25)
    page.goto(url + LOAN.replace("loan", "try", 1), wait_until="networkidle")
    sliders = page.locator("input[type=range]")
    frames: list[Image.Image] = []

    def shot(times: int = 1) -> None:
        clip = {"x": 64, "y": 606, "width": 1152, "height": 576}
        image = Image.open(BytesIO(page.screenshot(clip=clip))).convert("RGB")
        frames.extend([image.resize((1000, 500), Image.Resampling.LANCZOS)] * times)

    move = "(e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }"
    shot(3)
    for slider, steps in (
        (0, (6, 5, 4, 3, 2, 1, 0)),
        (0, (2, 4, 6, 7)),
        (1, (3, 2, 1, 0)),
        (1, (2, 4, 6, 8, 10)),
        (1, (7, 4)),
    ):
        for step in steps:
            sliders.nth(slider).evaluate(move, str(step))
            page.wait_for_timeout(80)
            shot()
        shot(2)
    palette = frames[10].quantize(96, dither=Image.Dither.NONE)
    first, *rest = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    path = IMAGES / "demo-what-if.gif"
    first.save(path, save_all=True, append_images=rest, duration=385, loop=0, optimize=True)


def drawings(browser: Browser) -> None:
    page = page_of(browser, 1280, 200, 2)
    for name in ("cover", "author", "architecture", "result"):
        page.goto((SOURCE / f"{name}.html").as_uri(), wait_until="networkidle")
        dithering = 0.6 if name == "cover" else 0.0
        png = page.screenshot(full_page=True)
        save(png, IMAGES / f"{name}.png", rounded=True, dithering=dithering)


def month(browser: Browser) -> None:
    """The animation: a month of the system in AWS, one step at a time."""
    page = page_of(browser, WIDE, 520, 1)
    page.goto((SOURCE / "month.html").as_uri(), wait_until="networkidle")
    frames, times = [], []
    for step in range(page.evaluate("STEPS.length")):
        times.append(page.evaluate("k => show(k)", step))
        frames.append(Image.open(BytesIO(page.screenshot())).convert("RGB"))
    every = Image.new("RGB", (WIDE, 520 * len(frames)))
    for position, frame in enumerate(frames):
        every.paste(frame, (0, 520 * position))
    palette = every.quantize(128, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    first, *rest = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    path = IMAGES / "aws-month.gif"
    first.save(path, save_all=True, append_images=rest, duration=times, loop=0, optimize=True)


def pieces(browser: Browser, source: str) -> None:
    """Every piece of a page, wide and for phones."""
    for width, suffix in ((WIDE, ""), (PHONE, "-phone")):
        page = page_of(browser, width, 800, 2)
        page.goto((SOURCE / source).as_uri(), wait_until="networkidle")
        # One at a time at the top of the page: further down, half pixels blur the edges.
        page.add_style_tag(content="section { display: none } section.on { display: block }")
        show = "(e, on) => e.closest('section').classList.toggle('on', on)"
        names = "[data-name]" if width == WIDE else "[data-name]:not([data-wide])"
        for piece in page.locator(names).all():
            name = piece.get_attribute("data-name")
            piece.evaluate(show, True)
            save(piece.screenshot(omit_background=True), IMAGES / "text" / f"{name}{suffix}.png")
            piece.evaluate(show, False)


def main() -> None:
    with site() as url, sync_playwright() as playwright:
        executable = os.environ.get("CHROMIUM_EXECUTABLE") or None
        browser = playwright.chromium.launch(executable_path=executable)
        screens(browser, url)
        what_if(browser, url)
        drawings(browser)
        month(browser)
        pieces(browser, "text.html")
        pieces(browser, "captures.html")
        browser.close()


if __name__ == "__main__":
    main()
