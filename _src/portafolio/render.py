"""Builds jutte.co/portafolio.pdf. Run: python3 _src/portafolio/render.py (from the site repo root)."""
import base64, pathlib, sys, asyncio
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FONT = "data:font/woff2;base64," + base64.b64encode((ROOT / "assets" / "geist.woff2").read_bytes()).decode()
html = (HERE / "portafolio.html").read_text(encoding="utf-8").replace("{{FONT}}", FONT)
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "portafolio.pdf"

async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.set_content(html, wait_until="load")
        await pg.evaluate("document.fonts.ready")
        await pg.pdf(path=str(OUT), format="A4", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                     prefer_css_page_size=True)
        await b.close()
asyncio.run(main())
print(OUT)
