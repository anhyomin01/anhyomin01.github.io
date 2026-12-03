import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
        await pg.goto('http://127.0.0.1:8105/index.html', wait_until='networkidle')
        print(await pg.title(), await pg.evaluate('document.documentElement.scrollWidth'))
        await pg.screenshot(path='_src/shots/test.png', full_page=True)
        await b.close()
asyncio.run(main())
