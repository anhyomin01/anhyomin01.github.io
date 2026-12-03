import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1366,'height':900})
        await pg.goto('http://127.0.0.1:8105/calculators.html', wait_until='networkidle')
        r = await pg.evaluate('''() => {
          const lab = document.querySelector('label[for="pky-gross"]');
          const cs = getComputedStyle(lab);
          const rect = lab.getBoundingClientRect();
          return {text: lab.textContent, display: cs.display, color: cs.color, fontSize: cs.fontSize,
                  rect: [rect.x, rect.y, rect.width, rect.height], visibility: cs.visibility, opacity: cs.opacity,
                  parent: lab.parentElement.className};
        }''')
        print(r)
        r2 = await pg.evaluate('''() => {
          const el = document.getElementById('pky-outNet');
          return {net: el.textContent, badge: document.getElementById('pky-statusBadge').className};
        }''')
        print(r2)
        await b.close()
asyncio.run(main())
