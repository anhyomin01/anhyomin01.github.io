# -*- coding: utf-8 -*-
"""배포 전 자체 검수: 링크·콘솔 오류·가로 넘침·계산기 동작 확인"""
import asyncio, re, sys, urllib.parse, urllib.request
from playwright.async_api import async_playwright

BASE = 'http://127.0.0.1:8105/'
PAGES = ['index.html', 'page/2/index.html', 'page/3/index.html', 'calculators.html',
         'category.html', 'about.html',
         'post-yeonmaljeongsan.html', 'post-minimum-wage.html', 'post-severance.html',
         'post-night-overtime.html', 'post-annual-leave.html', 'post-tax-vs-insurance.html',
         'post-guide.html']


def check_links():
    seen, bad, total = set(), [], 0
    queue = [BASE + p for p in PAGES]
    while queue:
        url = queue.pop()
        if url in seen:
            continue
        seen.add(url)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'check'})
            with urllib.request.urlopen(req, timeout=10) as r:
                body = r.read().decode('utf-8', 'ignore')
                status = r.status
        except Exception as e:
            bad.append((url, str(e)))
            continue
        if status != 200:
            bad.append((url, status))
        for m in re.finditer(r'(?:href|src)="([^"]+)"', body):
            u = m.group(1)
            if u.startswith(('http', 'mailto:', 'tel:', '#', 'data:', '//')):
                continue
            target = urllib.parse.urljoin(url, u.split('#')[0])
            if target.startswith(BASE) and target not in seen:
                queue.append(target)
            total += 1
    return len(seen), total, bad


async def audit(browser, width, height, tag):
    ctx = await browser.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2)
    pg = await ctx.new_page()
    problems = []
    for u in PAGES:
        errs, fails = [], []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: fails.append(r.url))
        resp = await pg.goto(BASE + u, wait_until='networkidle')
        if resp and resp.status != 200:
            problems.append(f'{u}: HTTP {resp.status}')
        sw = await pg.evaluate('document.documentElement.scrollWidth')
        iw = await pg.evaluate('window.innerWidth')
        if sw > iw + 1:
            problems.append(f'{u} [{tag}]: horizontal overflow {sw}>{iw}')
        if errs:
            problems.append(f'{u} [{tag}] console: {errs[:3]}')
        if fails:
            problems.append(f'{u} [{tag}] failed requests: {fails[:3]}')
        # 이미지 로드 실패
        broken = await pg.evaluate('''() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)''')
        if broken:
            problems.append(f'{u} [{tag}] broken images: {broken}')
        # 내부 링크 대상 확인
        hrefs = await pg.evaluate('''() => Array.from(document.querySelectorAll('a[href]')).map(a => a.getAttribute('href'))''')
        for h in hrefs:
            if not h or h.startswith(('http', 'mailto:', 'tel:', '#', 'javascript:')):
                continue
            target = urllib.parse.urljoin(BASE + u, h.split('#')[0])
            try:
                with urllib.request.urlopen(target, timeout=10) as r:
                    if r.status != 200:
                        problems.append(f'{u}: dead link {h} ({r.status})')
            except Exception as e:
                problems.append(f'{u}: dead link {h}')
        pg.remove_listener('console', lambda *a: None) if False else None
    await ctx.close()
    return problems


async def calc_tests(browser):
    ctx = await browser.new_context(viewport={'width': 390, 'height': 844})
    pg = await ctx.new_page()
    await pg.goto(BASE + 'calculators.html', wait_until='networkidle')
    out = []

    async def val(sel):
        return (await pg.inner_text(sel)).strip()

    # 1) 연말정산
    before = await val('#pky-outNet')
    await pg.fill('#pky-gross', '60,000,000')
    await pg.select_option('#pky-dep', '3')
    await pg.select_option('#pky-kids', '1')
    await pg.wait_for_timeout(200)
    after = await val('#pky-outNet')
    tax = await val('#pky-outTax')
    out.append(('연말정산', before, after, tax, before != after))

    # 2) 종합소득세
    await pg.evaluate('document.getElementById("calc-income").scrollIntoView()')
    await pg.wait_for_timeout(200)
    before = await val('#pki-outNet') if await pg.query_selector('#pki-outNet') else 'n/a'
    inputs = await pg.query_selector_all('#pki-calcForm input[type="text"]')
    if inputs:
        await inputs[0].fill('35,000,000')
        await pg.wait_for_timeout(250)
    after = await val('#pki-outNet') if await pg.query_selector('#pki-outNet') else 'n/a'
    out.append(('종합소득세', before, after, '-', before != after))

    # 3) 실업급여
    await pg.evaluate('document.getElementById("calc-unemployment").scrollIntoView()')
    await pg.wait_for_timeout(200)
    ids = await pg.evaluate('''() => Array.from(document.querySelectorAll('#pku-calcForm input, #pku-calcForm select')).map(e => e.id)''')
    before = await val('#pku-outTotal') if await pg.query_selector('#pku-outTotal') else 'n/a'
    if ids:
        el = await pg.query_selector('#' + ids[0])
        tag = await el.evaluate('e => e.tagName')
        if tag == 'SELECT':
            await pg.select_option('#' + ids[0], index=1)
        else:
            await el.fill('2,400,000')
        await pg.wait_for_timeout(250)
    after = await val('#pku-outTotal') if await pg.query_selector('#pku-outTotal') else 'n/a'
    out.append(('실업급여', before, after, '-', before != after))

    # 4) 대출이자
    await pg.evaluate('document.getElementById("calc-loan").scrollIntoView()')
    await pg.wait_for_timeout(200)
    before = await pg.evaluate('''() => { const e = document.querySelector('#pkl-outPay') || document.querySelector('#pkl-outMonthly'); return e ? e.textContent : 'n/a'; }''')
    amt = await pg.query_selector('#pkl-amount')
    if amt:
        await amt.fill('50,000,000')
        await pg.wait_for_timeout(250)
    after = await pg.evaluate('''() => { const e = document.querySelector('#pkl-outPay') || document.querySelector('#pkl-outMonthly'); return e ? e.textContent : 'n/a'; }''')
    out.append(('대출이자', before, after, '-', before != after))

    # 5) 육아휴직
    await pg.evaluate('document.getElementById("calc-parental").scrollIntoView()')
    await pg.wait_for_timeout(200)
    before = await pg.evaluate('''() => { const e = document.querySelector('#pkp-outTotal') || document.querySelector('#pkp-outFirst'); return e ? e.textContent : 'n/a'; }''')
    wage = await pg.query_selector('#pkp-wage')
    if wage:
        await wage.fill('3,000,000')
        await pg.wait_for_timeout(250)
    after = await pg.evaluate('''() => { const e = document.querySelector('#pkp-outTotal') || document.querySelector('#pkp-outFirst'); return e ? e.textContent : 'n/a'; }''')
    out.append(('육아휴직', before, after, '-', before != after))

    await ctx.close()
    return out


async def main():
    n, links, bad = check_links()
    print(f'링크 점검: 페이지 {n}개, 링크 {links}개, 실패 {len(bad)}')
    for b in bad:
        print('   FAIL', b)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, tag in [(390, 844, 'mobile'), (820, 1180, 'tablet'), (1366, 900, 'pc')]:
            probs = await audit(b, w, h, tag)
            print(f'[{tag}] 문제 {len(probs)}건')
            for x in probs:
                print('   ', x)
        tests = await calc_tests(b)
        print('계산기 동작:')
        for t in tests:
            print('   ', t)
        await b.close()

asyncio.run(main())
