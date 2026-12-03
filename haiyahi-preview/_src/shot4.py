import asyncio
from playwright.async_api import async_playwright
S='http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(S+'post-yeonmaljeongsan.html', wait_until='networkidle')
        await pg.evaluate('window.scrollTo(0, document.body.scrollHeight-1700)')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='_src/shots/m_post_bottom.png')
        await pg.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='_src/shots/m_post_end.png')
        await ctx.close()
        ctx = await b.new_context(viewport={'width':820,'height':1180}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.goto(S+'index.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/t_home.png', full_page=False)
        await pg.goto(S+'post-guide.html', wait_until='networkidle')
        await pg.evaluate('window.scrollTo(0,1200)')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path='_src/shots/t_post.png')
        await b.close()
asyncio.run(main())
