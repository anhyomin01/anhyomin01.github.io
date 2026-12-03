import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1366,'height':900}, device_scale_factor=2)
        await pg.goto('http://127.0.0.1:8105/calculators.html', wait_until='networkidle')
        el = await pg.query_selector('#pky-calc')
        await el.scroll_into_view_if_needed()
        await pg.wait_for_timeout(300)
        await el.screenshot(path='_src/shots/pk_card.png')
        box = await pg.evaluate('''() => { const l=document.querySelector('label[for="pky-gross"]'); const r=l.getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; }''')
        print(box)
        await b.close()
asyncio.run(main())
