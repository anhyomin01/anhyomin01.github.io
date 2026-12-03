import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1366,'height':900})
        await pg.goto('http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/post-minimum-wage.html', wait_until='networkidle')
        print(await pg.evaluate('''() => {
          const t = document.querySelector('.toc-widget');
          const cs = getComputedStyle(t);
          let a = t.parentElement, chain = [];
          while (a && a !== document.body) { const s = getComputedStyle(a); chain.push(a.className + ' overflow=' + s.overflow + ' pos=' + s.position + ' h=' + Math.round(a.getBoundingClientRect().height)); a = a.parentElement; }
          return {pos: cs.position, top: cs.top, h: Math.round(t.getBoundingClientRect().height), chain};
        }'''))
        await b.close()
asyncio.run(main())
