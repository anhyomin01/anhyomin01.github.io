import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1366,'height':900})
        await pg.goto('http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/post-minimum-wage.html', wait_until='networkidle')
        for y in [500, 1500, 3000, 5000]:
            await pg.evaluate(f'window.scrollTo(0,{y})')
            await pg.wait_for_timeout(300)
            r = await pg.evaluate('''() => { const t=document.querySelector('.toc-widget').getBoundingClientRect(); const a=document.querySelector('.toc a.is-active'); return [Math.round(t.top), a?a.textContent.trim():null]; }''')
            print(y, r)
        await pg.evaluate('window.scrollTo(0,1500)'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='_src/shots/pc_toc_sticky.png')
        await b.close()
asyncio.run(main())
