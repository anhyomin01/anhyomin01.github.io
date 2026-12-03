# -*- coding: utf-8 -*-
"""배포 전 자체 검수 (2차)
   - 페이지별 링크·이미지·콘솔 오류·가로 넘침
   - 계산기 5종: 미리보기 임베드 vs 원본 계산기 페이지 결과 대조
"""
import asyncio, re, urllib.parse, urllib.request
from playwright.async_api import async_playwright

ROOT = 'http://127.0.0.1:8107/'
SITE = ROOT + 'web-tools/haiyahi-wordpress-preview/'
ALBA = ROOT + 'web-tools/albagyesan/'

PAGES = ['index.html', 'page/2/index.html', 'page/3/index.html', 'calculators.html',
         'category.html', 'about.html',
         'post-yeonmaljeongsan.html', 'post-minimum-wage.html', 'post-severance.html',
         'post-night-overtime.html', 'post-annual-leave.html', 'post-tax-vs-insurance.html',
         'post-guide.html']

CASES = [
    # (이름, 미리보기 URL, 원본 URL, [(미리보기 셀렉터, 원본 셀렉터, 값)], 출력 셀렉터(공통 접미), 원본 접두 제거)
    dict(name='연말정산 환급액', page='calculators.html#calc-year-end', src='year-end-tax-calc.html',
         pairs=[('#pky-gross', '#gross', '60,000,000'), ('#pky-dep', '#dep', '3'), ('#pky-kids', '#kids', '1')],
         outs=[('#pky-outNet', '#outNet'), ('#pky-outTax', '#outTax'), ('#pky-outPrepaid', '#outPrepaid')]),
    dict(name='종합소득세', page='calculators.html#calc-income', src='income-tax-calc.html',
         pairs=[('#pki-revenue', '#revenue', '72,000,000'), ('#pki-dep', '#dep', '2')],
         outs=[('#pki-outNet', '#outNet'), ('#pki-outBase', '#outBase'), ('#pki-outCalc', '#outCalc')]),
    dict(name='실업급여', page='calculators.html#calc-unemployment', src='unemployment-calc.html',
         pairs=[('#pku-basePay', '#basePay', '12,000,000'), ('#pku-age', '#age', '50')],
         outs=[('#pku-outTotal', '#outTotal'), ('#pku-outDay', '#outDay'), ('#pku-outDays', '#outDays')]),
    dict(name='대출이자', page='calculators.html#calc-loan', src='loan-interest-calc.html',
         pairs=[('#pkl-principal', '#principal', '250,000,000'), ('#pkl-rate', '#rate', '4.2'), ('#pkl-years', '#years', '30')],
         outs=[('#pkl-outPay', '#outPay'), ('#pkl-outInterest', '#outInterest'), ('#pkl-outTotal', '#outTotal')]),
    dict(name='육아휴직급여', page='calculators.html#calc-parental', src='parental-leave-calc.html',
         pairs=[('#pkp-wage', '#wage', '2,800,000'), ('#pkp-months', '#months', '6')],
         outs=[('#pkp-outTotal', '#outTotal'), ('#pkp-outFirst', '#outFirst'), ('#pkp-outSeventh', '#outSeventh')]),
]


def crawl():
    seen, bad, nlinks = set(), [], 0
    queue = [SITE + p for p in PAGES]
    while queue:
        url = queue.pop()
        if url in seen:
            continue
        seen.add(url)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'check'}), timeout=10) as r:
                if r.status != 200:
                    bad.append((url, r.status))
                    continue
                body = r.read().decode('utf-8', 'ignore')
        except Exception as e:
            bad.append((url, str(e)))
            continue
        for m in re.finditer(r'(?:href|src)="([^"]+)"', body):
            u = m.group(1)
            if u.startswith(('http', 'mailto:', 'tel:', '#', 'data:', '//', 'javascript:')):
                continue
            nlinks += 1
            target = urllib.parse.urljoin(url, u.split('#')[0])
            target = urllib.parse.quote(target, safe=':/?&=#%~')
            if target.startswith(SITE) and target not in seen:
                queue.append(target)
    return len(seen), nlinks, bad


async def audit(b):
    problems = []
    for w, h, tag in [(390, 844, 'mobile'), (820, 1180, 'tablet'), (1366, 900, 'pc')]:
        ctx = await b.new_context(viewport={'width': w, 'height': h})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        for u in PAGES:
            await pg.goto(SITE + u, wait_until='networkidle')
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            iw = await pg.evaluate('window.innerWidth')
            if sw > iw + 1:
                problems.append(f'[{tag}] {u}: 가로 넘침 {sw}>{iw}')
            broken = await pg.evaluate('() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute("src"))')
            if broken:
                problems.append(f'[{tag}] {u}: 깨진 이미지 {broken}')
        tag_errs = [e for e in errs if 'favicon' not in e.lower()]
        if tag_errs:
            problems.append(f'[{tag}] 콘솔 오류: {tag_errs[:4]}')
        await ctx.close()
    return problems


async def calc_compare(b):
    rows = []
    for c in CASES:
        ctx = await b.new_context(viewport={'width': 1366, 'height': 900})
        pg = await ctx.new_page()
        await pg.goto(SITE + c['page'], wait_until='networkidle')
        for sel, _src, v in c['pairs']:
            el = await pg.query_selector(sel)
            tag = await el.evaluate('e => e.tagName')
            if tag == 'SELECT':
                await pg.select_option(sel, value=v)
            else:
                await el.fill(v)
            await pg.wait_for_timeout(80)
        got = [(await pg.inner_text(o)).strip() for o, _ in c['outs']]
        badge = await pg.evaluate('''() => { const b = document.querySelector('[id$="statusBadge"]'); return b ? b.className : 'none'; }''')
        await pg.goto(ALBA + c['src'], wait_until='networkidle')
        for _emb, sel, v in c['pairs']:
            el = await pg.query_selector(sel)
            tag = await el.evaluate('e => e.tagName')
            if tag == 'SELECT':
                await pg.select_option(sel, value=v)
            else:
                await el.fill(v)
            await pg.wait_for_timeout(80)
        want = [(await pg.inner_text(o)).strip() for _, o in c['outs']]
        rows.append((c['name'], got, want, got == want, badge))
        await ctx.close()
    return rows


async def main():
    n, nlinks, bad = crawl()
    print(f'[링크] 페이지 {n}개 · 내부 링크 {nlinks}개 · 실패 {len(bad)}')
    for x in bad:
        print('   FAIL', x)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        probs = await audit(b)
        print(f'[레이아웃] 문제 {len(probs)}건')
        for x in probs:
            print('   ', x)
        rows = await calc_compare(b)
        print('[계산기] 임베드 vs 원본 대조')
        for name, got, want, same, badge in rows:
            print(f'   {name}: {"일치" if same else "불일치"} | 임베드 {got} | 원본 {want} | badge={badge}')
        await b.close()

asyncio.run(main())
