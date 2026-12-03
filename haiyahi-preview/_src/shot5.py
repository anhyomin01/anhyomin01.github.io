import asyncio
from playwright.async_api import async_playwright
S='http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(S+'post-yeonmaljeongsan.html', wait_until='networkidle')
        for sel, name in [('.author-box','author'), ('.related','related'), ('.comments','comments')]:
            el = await pg.query_selector(sel)
            await el.scroll_into_view_if_needed()
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'_src/shots/m_{name}.png')
        await b.close()
asyncio.run(main())
