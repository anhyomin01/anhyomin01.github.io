import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':390,'height':844})
        fails=[]
        pg.on('response', lambda r: fails.append((r.status, r.url)) if r.status>=400 else None)
        await pg.goto('http://127.0.0.1:8105/index.html', wait_until='networkidle')
        print(fails)
        await b.close()
asyncio.run(main())
