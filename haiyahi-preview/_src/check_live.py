# -*- coding: utf-8 -*-
"""배포된 사이트(실제 URL) 최종 검수 — 레이아웃·링크·계산기 반응"""
import asyncio, re, urllib.parse, urllib.request
from playwright.async_api import async_playwright

SITE = 'https://anhyomin01.github.io/haiyahi-preview/'
PAGES = ['index.html', 'page/2/index.html', 'page/3/index.html', 'calculators.html',
         'category.html', 'about.html',
         'post-yeonmaljeongsan.html', 'post-minimum-wage.html', 'post-severance.html',
         'post-night-overtime.html', 'post-annual-leave.html', 'post-tax-vs-insurance.html',
         'post-guide.html']


def status(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'check'}), timeout=25) as r:
            return r.status
    except Exception as e:
        return str(e)


async def main():
    print('[HTTP]')
    bad = [(u, status(SITE + u)) for u in PAGES]
    for u, st in bad:
        if st != 200:
            print('   FAIL', u, st)
    print(f'   {len([1 for _, s in bad if s == 200])}/{len(PAGES)} 페이지 200')

    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 레이아웃
        for w, h, tag in [(390, 844, 'mobile'), (820, 1180, 'tablet'), (1366, 900, 'pc')]:
            ctx = await b.new_context(viewport={'width': w, 'height': h})
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            probs = []
            for u in PAGES:
                await pg.goto(SITE + u, wait_until='networkidle')
                sw = await pg.evaluate('document.documentElement.scrollWidth')
                iw = await pg.evaluate('window.innerWidth')
                if sw > iw + 1:
                    probs.append(f'{u} 넘침 {sw}>{iw}')
            if errs:
                probs.append('콘솔: ' + str(errs[:3]))
            print(f'[{tag}] 문제 {len(probs)}', probs)
            await ctx.close()

        # 계산기 — 입력을 바꾸면 결과가 바뀌는지
        ctx = await b.new_context(viewport={'width': 390, 'height': 844})
        pg = await ctx.new_page()
        await pg.goto(SITE + 'calculators.html', wait_until='networkidle')

        async def read(sel):
            el = await pg.query_selector(sel)
            return (await el.inner_text()).strip() if el else None

        checks = [
            ('연말정산', '#pky-gross', '72,000,000', '#pky-outTax'),
            ('실업급여', '#pku-basePay', '12,000,000', '#pku-outTotal'),
            ('대출이자', '#pkl-principal', '350,000,000', '#pkl-outPay'),
            ('육아휴직', '#pkp-wage', '2,400,000', '#pkp-outTotal'),
            ('종합소득세', '#pki-revenue', '88,000,000', '#pki-outNet'),
        ]
        print('[계산기 입력→결과 변화]')
        for name, inp, val, out in checks:
            before = await read(out)
            el = await pg.query_selector(inp)
            await el.fill(val)
            await pg.wait_for_timeout(300)
            after = await read(out)
            print(f'   {name}: {before} → {after} {"OK" if before != after else "변화 없음"}')

        # 모바일 메뉴
        await pg.goto(SITE + 'index.html', wait_until='networkidle')
        await pg.click('.burger')
        await pg.wait_for_timeout(300)
        print('[모바일 메뉴] 열림:', await pg.is_visible('#mobile-menu'))
        await b.close()

asyncio.run(main())
