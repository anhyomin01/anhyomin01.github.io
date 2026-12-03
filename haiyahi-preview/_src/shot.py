import sys, asyncio
from playwright.async_api import async_playwright

BASE = 'http://127.0.0.1:8105/'
targets = sys.argv[1:] or ['index.html']

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vp in [('mobile', 390, 844), ('pc', 1366, 900)]:
            ctx = await b.new_context(viewport={'width': vp[1], 'height': vp[2]}, device_scale_factor=2)
            pg = await ctx.new_page()
            errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            for t in targets:
                await pg.goto(BASE + t, wait_until='networkidle')
                w = await pg.evaluate('document.documentElement.scrollWidth')
                iw = await pg.evaluate('window.innerWidth')
                name = t.replace('/', '_').replace('.html', '')
                f = f'_src/shots/{vp[0]}_{name}.png'
                await pg.screenshot(path=f, full_page=True)
                print(f'{vp[0]:6} {t:34} scrollW={w} innerW={iw} {"OVERFLOW" if w > iw+1 else "ok"}  {f}')
            if errs:
                print('  console errors:', errs[:6])
            await ctx.close()
        await b.close()

asyncio.run(main())
