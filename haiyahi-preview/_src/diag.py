import asyncio, sys
from playwright.async_api import async_playwright
PAGES = ['index.html','post-yeonmaljeongsan.html','post-minimum-wage.html','calculators.html','category.html','about.html','page/2/index.html']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':390,'height':844})
        for u in PAGES:
            await pg.goto('http://127.0.0.1:8105/'+u, wait_until='networkidle')
            res = await pg.evaluate('''() => {
              const vw = document.documentElement.clientWidth;
              const out = [];
              document.querySelectorAll('body *').forEach(el => {
                const r = el.getBoundingClientRect();
                if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
                  const cs = getComputedStyle(el);
                  if (cs.position === 'fixed') return;
                  out.push(el.tagName.toLowerCase()+'.'+(el.className||'').toString().split(' ').slice(0,2).join('.')+' right='+Math.round(r.right)+' w='+Math.round(r.width));
                }
              });
              return {vw, sw: document.documentElement.scrollWidth, items: out.slice(0,8)};
            }''')
            print(u, res)
        await b.close()
asyncio.run(main())
