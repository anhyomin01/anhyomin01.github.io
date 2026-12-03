import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
        await pg.goto('http://127.0.0.1:8105/index.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/m_top.png')
        await pg.evaluate('window.scrollBy(0,700)')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path='_src/shots/m_2.png')
        await pg.goto('http://127.0.0.1:8105/post-yeonmaljeongsan.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/m_post_top.png')
        await pg.evaluate('window.scrollBy(0,900)')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path='_src/shots/m_post_2.png')
        await b.close()
asyncio.run(main())
