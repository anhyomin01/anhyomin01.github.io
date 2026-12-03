import asyncio
from playwright.async_api import async_playwright
S='http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1366,'height':900})
        await pg.goto(S+'index.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/pc_home_v2.png', full_page=True)
        h = await pg.evaluate('''() => { const c=document.querySelector('.content').getBoundingClientRect(); const s=document.querySelector('.sidebar').getBoundingClientRect(); return [Math.round(c.height), Math.round(s.height)] }''')
        print('content vs sidebar height:', h)
        await b.close()
asyncio.run(main())
