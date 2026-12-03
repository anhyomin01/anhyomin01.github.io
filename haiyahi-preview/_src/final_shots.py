import asyncio
from playwright.async_api import async_playwright
S = 'https://anhyomin01.github.io/haiyahi-preview/'
V = '?v=3'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 모바일 홈 전체
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(S+'index.html'+V, wait_until='networkidle')
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_mobile.png', full_page=True)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_mobile_top.png', full_page=False)
        await pg.goto(S+'post-yeonmaljeongsan.html'+V, wait_until='networkidle')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_post_mobile.png', full_page=False)
        await pg.goto(S+'calculators.html'+V+'#calc-year-end', wait_until='networkidle')
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_calc_mobile.png', full_page=False)
        print('mobile done', await pg.evaluate('document.documentElement.scrollWidth'))
        await ctx.close()
        # PC 홈 전체
        ctx = await b.new_context(viewport={'width':1366,'height':900}, device_scale_factor=1)
        pg = await ctx.new_page()
        await pg.goto(S+'index.html'+V, wait_until='networkidle')
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_pc.png', full_page=True)
        await pg.goto(S+'post-yeonmaljeongsan.html'+V, wait_until='networkidle')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='/workspace/downloads/haiyahi_wp_preview_post_pc.png', full_page=False)
        print('pc done')
        await ctx.close()
        await b.close()
asyncio.run(main())
