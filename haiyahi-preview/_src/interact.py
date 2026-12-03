import asyncio
from playwright.async_api import async_playwright

SITE = 'http://127.0.0.1:8107/web-tools/haiyahi-wordpress-preview/'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # ---- 모바일 상호작용 ----
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(SITE + 'index.html', wait_until='networkidle')
        await pg.click('.burger')
        await pg.wait_for_timeout(300)
        open_ = await pg.is_visible('#mobile-menu')
        print('모바일 메뉴 열림:', open_)
        await pg.screenshot(path='_src/shots/m_menu.png')
        await pg.click('#mobile-menu a[href="calculators.html"]')
        await pg.wait_for_timeout(500)
        print('메뉴 링크 이동:', pg.url.split('/')[-1])

        # 카테고리 필터
        await pg.goto(SITE + 'category.html?cat=tax', wait_until='networkidle')
        vis = await pg.evaluate('''() => Array.from(document.querySelectorAll('#post-list [data-cat]')).filter(c => !c.hidden).length''')
        print('세금 카테고리 카드 수:', vis)
        await pg.screenshot(path='_src/shots/m_cat_tax.png')
        await pg.goto(SITE + 'category.html?cat=car', wait_until='networkidle')
        empty = await pg.is_visible('#empty-state')
        print('자동차 빈 상태 표시:', empty)
        await pg.screenshot(path='_src/shots/m_cat_car.png')
        await pg.goto(SITE + 'category.html?q=퇴직금', wait_until='networkidle')
        vis2 = await pg.evaluate('''() => Array.from(document.querySelectorAll('#post-list [data-cat]')).filter(c => !c.hidden).length''')
        print('퇴직금 검색 결과:', vis2)
        await pg.screenshot(path='_src/shots/m_search.png')

        # 검색 폼
        await pg.goto(SITE + 'index.html', wait_until='networkidle')
        await pg.fill('#s', '주휴수당')
        await pg.press('#s', 'Enter')
        await pg.wait_for_timeout(600)
        print('검색 이동:', pg.url.split('/')[-1])

        # 글 목차
        await pg.goto(SITE + 'post-minimum-wage.html', wait_until='networkidle')
        await pg.click('.toc-mobile summary')
        await pg.wait_for_timeout(300)
        items = await pg.evaluate('''() => document.querySelectorAll('#toc-mobile a').length''')
        print('모바일 목차 항목 수:', items)
        await pg.screenshot(path='_src/shots/m_toc_open.png')
        first = await pg.eval_on_selector('#toc-mobile a', 'a => a.getAttribute("href")')
        await pg.click('#toc-mobile a')
        await pg.wait_for_timeout(600)
        print('목차 클릭 이동:', first, 'scrollY=', await pg.evaluate('scrollY'))

        # 표 가로 스크롤 확인
        tbl = await pg.evaluate('''() => { const t = document.querySelector('.table-scroll'); return t ? [t.scrollWidth, t.clientWidth] : null }''')
        print('표 스크롤 폭:', tbl)
        await pg.goto(SITE + 'page/2/index.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/m_page2.png', full_page=True)
        await ctx.close()

        # ---- PC 상호작용 ----
        ctx = await b.new_context(viewport={'width': 1366, 'height': 900})
        pg = await ctx.new_page()
        await pg.goto(SITE + 'post-minimum-wage.html', wait_until='networkidle')
        await pg.evaluate('window.scrollBy(0, 2200)')
        await pg.wait_for_timeout(500)
        await pg.screenshot(path='_src/shots/pc_post_scrolled.png')
        active = await pg.evaluate('''() => { const a = document.querySelector('.toc a.is-active'); return a ? a.textContent.trim() : null }''')
        box = await pg.evaluate('''() => { const t = document.querySelector('.toc-widget'); const r = t.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height)] }''')
        print('PC 목차 활성 항목:', active, '목차 위치·높이:', box)
        await pg.goto(SITE + 'calculators.html', wait_until='networkidle')
        await pg.evaluate('document.getElementById("calc-year-end").scrollIntoView()')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path='_src/shots/pc_calc_ye2.png')
        await pg.goto(SITE + 'index.html', wait_until='networkidle')
        await pg.screenshot(path='_src/shots/pc_top2.png')
        await ctx.close()
        await b.close()

asyncio.run(main())
