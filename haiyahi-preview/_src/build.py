# -*- coding: utf-8 -*-
"""haiyahi-wordpress-preview 빌드 스크립트
   기존 web-tools/albagyesan 의 실제 글 본문 + wp-embeds 계산기를 워드프레스 스타일 페이지로 조립한다.
   실행: python3 _src/build.py
"""
import pathlib, re, math, html

ROOT = pathlib.Path(__file__).resolve().parent.parent          # web-tools/haiyahi-wordpress-preview
SRC = ROOT / '_src'
ALBA = ROOT.parent / 'albagyesan'

SITE_NAME = '알바계산'
SITE_DOMAIN = 'haiyahi.com'
SITE_DESC = '급여·세금 계산기와 노동 정보를 직접 확인할 수 있게 정리합니다.'
TODAY = '2026-12-03'

NAV = [
    ('home',  '홈',       'index.html'),
    ('calc',  '계산기',   'calculators.html'),
    ('labor', '노동',     'category.html?cat=labor'),
    ('tax',   '세금',     'category.html?cat=tax'),
    ('car',   '자동차',   'category.html?cat=car'),
    ('year',  '연말정산', 'category.html?cat=year'),
    ('about', '소개',     'about.html'),
]

CATS = {
    'labor': ('노동', 'is-labor', 5),
    'tax': ('세금', 'is-tax', 1),
    'year': ('연말정산', 'is-year', 1),
    'car': ('자동차', 'is-car', 0),
}

POSTS = [
    dict(
        slug='post-yeonmaljeongsan.html', cat='year', date='2026.12.02', iso='2026-12-02',
        title='연말정산 카드 소득공제, 12월 남은 한 달로 환급 늘리는 법',
        img='assets/img/year-end-tax.jpg',
        alt='계산기와 영수증, 달력이 놓인 사무실 책상',
        excerpt='총급여의 25% 문턱을 넘긴 돈에만 공제가 붙습니다. 신용 15%·체크 30%·전통시장 40%의 구조와 12월 배분 순서를 예시로 정리했습니다.',
        intro='연말정산에서 카드 공제는 많이 쓴 사람이 아니라 <strong>문턱을 넘긴 사람</strong>에게 돌아갑니다. 12월 한 달 남은 기간에 신용카드와 체크카드 중 어디에 돈을 써야 환급이 커지는지, 25% 문턱과 두 겹 한도 구조를 숫자로 확인해 보세요.',
        body='year-end-body.html', featured=True, tags=['연말정산', '카드공제'],
    ),
    dict(
        slug='post-minimum-wage.html', cat='labor', date='2026.12.01', iso='2026-12-01',
        title='2026년 최저임금 10,320원 총정리 — 일급·주급·월급 환산표',
        img='assets/img/minimum-wage.jpg',
        alt='작은 카페 카운터에서 일하는 아르바이트생',
        excerpt='시간급 10,320원이 일급·주급·월급(209시간)으로 어떻게 바뀌는지, 주 15·20·30·40시간 근무별 실수령액까지 한 표로 비교했습니다.',
        intro='2026년 1월 1일부터 적용되는 최저임금은 <strong>시간급 10,320원</strong>입니다. 2025년 10,030원보다 2.9% 오른 금액으로, 일급·주급·월급 환산과 수습 감액 예외까지 함께 확인해야 급여명세서가 맞는지 알 수 있습니다.',
        body='minimum-wage-body.html', tags=['최저임금', '주휴수당'],
    ),
    dict(
        slug='post-severance.html', cat='labor', date='2026.11.29', iso='2026-11-29',
        title='알바·단기근로자도 퇴직금 받을 수 있을까 — 조건과 계산식',
        img='assets/img/severance.jpg',
        alt='나무 책상 위의 저금통과 지폐, 계산기',
        excerpt='주 15시간 이상·1년 이상이면 고용 형태와 상관없이 대상입니다. 평균임금 계산식과 계약 갱신에서 놓치기 쉬운 함정을 정리했습니다.',
        intro='퇴직금은 정규직만의 제도가 아닙니다. 근로자퇴직급여 보장법은 고용 형태로 사람을 나누지 않습니다. 다만 <strong>주 15시간 이상, 1년 이상</strong>이라는 두 조건과 평균임금 계산을 정확히 알아야 실제 받을 금액이 맞습니다.',
        body='severance-pay-body.html', tags=['퇴직금', '4대보험'],
    ),
    dict(
        slug='post-night-overtime.html', cat='labor', date='2026.11.27', iso='2026-11-27',
        title='야간·연장·휴일수당 1.5배, 언제 얼마나 붙을까',
        img='assets/img/night-overtime.jpg',
        alt='밤에 켜 둔 작은 스탠드 조명과 노트, 창밖 빌딩 불빛',
        excerpt='세 가지 가산이 겹치면 최대 2.5배까지 됩니다. 시급 10,320원 기준 시간대별 금액과 5인 이상·미만의 결정적 차이를 비교했습니다.',
        intro='근로기준법 제56조가 정한 가산수당은 세 가지입니다. 연장, 야간(22~06시), 휴일. 각각 50%씩 붙고 두 가지가 겹치면 배수가 달라집니다. 내 월급에 얼마가 빠졌는지 시간대별 금액으로 확인해 보세요.',
        body='night-overtime-pay-body.html', tags=['야간수당', '최저임금'],
    ),
    dict(
        slug='post-annual-leave.html', cat='labor', date='2026.11.25', iso='2026-11-25',
        title='연차수당과 해고예고수당, 퇴사 전에 얼마나 받을 수 있나',
        img='assets/img/annual-leave.jpg',
        alt='달력과 선글라스, 작은 카메라가 놓인 밝은 책상',
        excerpt='1년 미만도 월 개근하면 연차가 쌓입니다. 미사용 연차수당 계산과 해고예고수당 30일분, 계약만료와 해고의 차이를 정리했습니다.',
        intro='연차는 1년을 채워야 생긴다고 알고 있는 경우가 많지만, 1년 미만 근로자도 월 개근하면 하루씩 쌓입니다. 못 쓴 연차의 수당과 해고예고수당 30일분은 퇴사 전에 직접 계산해 두어야 합니다.',
        body='annual-leave-dismissal-body.html', tags=['연차수당'],
    ),
    dict(
        slug='post-tax-vs-insurance.html', cat='tax', date='2026.11.23', iso='2026-11-23',
        title='4대보험 vs 3.3% 프리랜서, 실수령액은 어디가 많을까',
        img='assets/img/tax-vs-insurance.jpg',
        alt='파스텔 책상 위의 두 커피잔과 노트, 손그림 차트',
        excerpt='3.3%와 4대보험은 선택지가 아니라 자격의 문제입니다. 월 100·200·250만 원 실수령액 비교와 5월 종합소득세 환급 구조를 정리했습니다.',
        intro='알바 정산에서 가장 자주 나오는 질문이 "3.3%로 떼는 것과 4대보험으로 떼는 것 중 뭐가 유리하냐"입니다. 결론부터 말하면 <strong>둘은 선택지가 아니라 자격의 문제</strong>입니다. 같은 월급에서 실제로 손에 쥐는 금액을 나란히 놓고 비교했습니다.',
        body='tax-vs-insurance-body.html', tags=['3.3%', '4대보험'],
    ),
    dict(
        slug='post-guide.html', cat='labor', date='2026.11.21', iso='2026-11-21',
        title='주휴수당 계산법과 지급 조건 3가지',
        img='assets/img/guide.jpg',
        alt='스마트폰 계산기와 노트북을 함께 놓고 사용하는 손',
        excerpt='주 15시간 이상, 소정근로일 개근, 계속 근무. 세 조건이 모두 맞아야 주휴수당이 나옵니다. 정산에서 자주 틀리는 5가지도 함께 봅니다.',
        intro='주휴수당은 "정해진 대로 일했으니 유급으로 쉬는 하루"를 보장하는 제도입니다. 주 15시간 이상, 소정근로일 개근, 다음 주에도 계속 근무라는 세 조건이 모두 맞아야 발생합니다.',
        body='guide-body.html', tags=['주휴수당', '최저임금'],
    ),
]

CALCS = [
    ('calc-year-end', '&#129518;', '연말정산 예상 환급액', '총급여·부양가족·카드 사용액으로 환급 또는 추가납부 확인', 'year-end-tax-wp.html', '연말정산',
     '기본값에서는 기납부세액을 자동으로 추정하기 때문에 환급액이 0원으로 나오는 것이 정상입니다. 아래 <b>카드·의료비·월세 등 공제 항목</b>을 열어 실제 사용액을 넣으면 환급액이 계산됩니다.'),
    ('calc-income', '&#129534;', '종합소득세 계산기', '사업·기타소득의 과세표준과 누진세율 적용 세액', 'income-tax-wp.html', '세금', ''),
    ('calc-unemployment', '&#128188;', '실업급여(구직급여) 계산기', '이직 전 급여와 근무기간으로 수급액·수급일수 확인', 'unemployment-wp.html', '노동', ''),
    ('calc-loan', '&#127974;', '대출이자 계산기', '원리금균등·원금균등 상환액과 총 이자 비교', 'loan-interest-wp.html', '금융', ''),
    ('calc-parental', '&#128118;', '육아휴직급여 계산기', '6+6 부모육아휴직제와 월별 급여 상한 반영', 'parental-leave-wp.html', '노동', ''),
]

POST_TILES = [
    ('post-minimum-wage.html', '&#128176;', '2026 최저임금 환산표', '시간급에서 월급(209시간)까지 한 표로', '글에서 표로 확인'),
    ('post-severance.html', '&#128220;', '퇴직금 조건 3가지', '주 15시간·1년 이상과 평균임금 계산', '글에서 확인'),
    ('post-guide.html', '&#9989;', '주휴수당 계산법', '지급 조건과 4.345주 환산', '글에서 확인'),
]

TAGS = ['최저임금', '주휴수당', '4대보험', '3.3%', '퇴직금', '연차수당', '야간수당', '연말정산', '카드공제', '실수령액']


# --------------------------------------------------------------------------- utils
def read(name):
    return (SRC / name).read_text(encoding='utf-8')

def text_len(s):
    return len(re.sub(r'<[^>]+>', '', s).strip())

def read_time(body_html):
    chars = text_len(body_html)
    return max(3, int(math.ceil(chars / 900)))

def cat_of(key):
    return CATS[key]

def badge(key, floating=False):
    name, cls, _ = CATS[key]
    extra = ' is-floating' if floating else ''
    return f'<span class="cat-badge {cls}{extra}">{name}</span>'

def head(title, desc, rel=''):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#3182f6">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="https://{SITE_DOMAIN}/">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{rel}assets/css/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%233182f6'/%3E%3Ctext x='32' y='44' font-size='34' font-family='sans-serif' font-weight='bold' fill='white' text-anchor='middle'%3E%E2%82%A9%3C/text%3E%3C/svg%3E">
</head>
<body>
<a class="skip-link" href="#main">본문으로 바로 가기</a>

<!-- 미리보기 안내 띠 (실제 사이트에서는 삭제) -->
<div class="demo-bar">
  <div class="wrap">
    <span class="pill">미리보기</span>
    <b>워드프레스 미리보기</b>
    <span class="dot">·</span>
    <span>실제 운영 시 이 구조 그대로</span>
    <span class="dot hide-sm">·</span>
    <span class="hide-sm">도메인 {SITE_DOMAIN} (미구매)</span>
    <span class="spacer"></span>
    <span class="hide-sm">GeneratePress 계열 테마 재현</span>
  </div>
</div>
'''

def header(active, rel=''):
    links = []
    mob = []
    for key, label, href in NAV:
        cls = ' class="is-active"' if key == active else ''
        links.append(f'<a href="{href}"{cls}>{label}</a>')
        mob.append(f'<a href="{href}"{cls}>{label}<span aria-hidden="true">›</span></a>')
    return f'''
<header class="site-head">
  <div class="head-inner">
    <a class="brand" href="index.html">
      <span class="brand-mark">&#8361;</span>
      <span class="brand-text"><b>{SITE_NAME}</b><span>{SITE_DOMAIN}</span></span>
    </a>
    <nav class="nav" aria-label="주 메뉴">
      {''.join(links)}
    </nav>
    <a class="head-cta" href="calculators.html">계산기 열기</a>
    <button class="burger" type="button" aria-label="메뉴 열기" aria-expanded="false" aria-controls="mobile-menu"><span></span></button>
  </div>
  <div class="mobile-menu" id="mobile-menu">
    <div class="wrap">
      {''.join(mob)}
      <a class="head-cta" href="calculators.html">계산기 열기</a>
    </div>
  </div>
</header>
'''

def footer(rel=''):
    cat_links = ''.join(
        f'<li><a href="category.html?cat={k}">{v[0]}</a></li>' for k, v in CATS.items()
    )
    return f'''
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div class="brand-col">
        <a class="brand" href="index.html">
          <span class="brand-mark">&#8361;</span>
          <span class="brand-text"><b>{SITE_NAME}</b><span>{SITE_DOMAIN}</span></span>
        </a>
        <p>{SITE_DESC}<br>계산 결과는 참고용이며 법적 효력이 없습니다.</p>
      </div>
      <div>
        <p class="foot-title">카테고리</p>
        <ul class="foot-list">
          {cat_links}
          <li><a href="calculators.html">계산기 모음</a></li>
        </ul>
      </div>
      <div>
        <p class="foot-title">안내</p>
        <ul class="foot-list">
          <li><a href="about.html">사이트 소개</a></li>
          <li><a href="about.html#standard">계산 기준</a></li>
          <li><a href="mailto:contact@{SITE_DOMAIN}">문의 메일</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>&copy; 2026 {SITE_NAME}. All rights reserved.</span>
      <span class="note">이 페이지는 워드프레스 미리보기입니다 &middot; 실제 사이트는 워드프레스에서 운영됩니다</span>
    </div>
  </div>
</footer>
<script src="{rel}assets/js/main.js"></script>
</body>
</html>
'''

def ad_slot(kind='is-inline', size='', note=''):
    return f'''<!-- AdSense 광고 슬롯: 승인 후 이 주석을 지우고 <ins class="adsbygoogle" ...> 광고 단위 코드를 넣습니다.
     data-ad-client="ca-pub-XXXXXXXXXXXXXXXX" / data-ad-slot="0000000000" -->
<div class="ad-slot {kind}" role="complementary" aria-label="광고 자리">
  <div class="inner">
    <span class="lab">ADVERTISEMENT</span>
    <span class="t">광고 자리 (AdSense){(' &middot; ' + size) if size else ''}</span>
    <span class="s">승인 후 이 위치에 광고가 표시됩니다</span>
  </div>
</div>'''

def widget_search():
    return '''<section class="widget">
  <h3 class="widget-title">검색</h3>
  <form class="search-box" data-search role="search">
    <label class="sr-only" for="s">검색어</label>
    <input type="search" id="s" name="q" placeholder="예: 최저임금, 연말정산" autocomplete="off">
    <button type="submit">검색</button>
  </form>
</section>'''

def widget_popular():
    items = [
        ('post-yeonmaljeongsan.html', '연말정산 카드 소득공제, 12월에 환급 늘리는 법', '연말정산 · 12.02'),
        ('post-minimum-wage.html', '2026년 최저임금 10,320원 총정리', '노동 · 12.01'),
        ('post-guide.html', '주휴수당 계산법과 지급 조건 3가지', '노동 · 11.21'),
        ('post-severance.html', '알바·단기근로자도 퇴직금 받을 수 있을까', '노동 · 11.29'),
        ('post-tax-vs-insurance.html', '4대보험 vs 3.3% 프리랜서 실수령액 비교', '세금 · 11.23'),
    ]
    lis = ''.join(
        f'<li><span class="num">{i+1}</span><div><a href="{h}">{t}</a><span class="d">{d}</span></div></li>'
        for i, (h, t, d) in enumerate(items))
    return f'''<section class="widget">
  <h3 class="widget-title">인기 글</h3>
  <ul class="pop-list">{lis}</ul>
</section>'''

def widget_recent():
    items = POSTS[:4]
    lis = ''.join(
        f'<li><a class="th" href="{p["slug"]}"><img src="{p["img"]}" alt="" loading="lazy"></a>'
        f'<div><a href="{p["slug"]}">{p["title"]}</a><time datetime="{p["iso"]}">{p["date"]}</time></div></li>'
        for p in items)
    return f'''<section class="widget">
  <h3 class="widget-title">최근 글</h3>
  <ul class="recent-list">{lis}</ul>
</section>'''

def widget_cats():
    lis = ''.join(
        f'<li><a href="category.html?cat={k}">{v[0]}<span class="n">{v[2]}</span></a></li>'
        for k, v in CATS.items())
    lis += '<li><a href="calculators.html">계산기<span class="n">5</span></a></li>'
    return f'''<section class="widget">
  <h3 class="widget-title">카테고리</h3>
  <ul class="cat-list">{lis}</ul>
</section>'''

def widget_tags():
    lis = ''.join(f'<a href="category.html?q={t}">#{t}</a>' for t in TAGS)
    return f'''<section class="widget">
  <h3 class="widget-title">태그</h3>
  <div class="tag-cloud">{lis}</div>
</section>'''

def widget_ad():
    return f'''<section class="widget ad-widget">
  <h3 class="widget-title">광고</h3>
  {ad_slot('is-side', '300×250')}
</section>'''

def widget_toc():
    return '''<section class="widget toc-widget">
  <h3 class="widget-title">목차</h3>
  <nav class="toc" id="toc-sidebar" aria-label="글 목차"><p class="toc-empty">목차를 불러오는 중입니다.</p></nav>
</section>'''

def sidebar(toc=False, rel=''):
    parts = []
    if toc:
        parts += [widget_toc(), widget_ad(), widget_popular(), widget_recent(), widget_cats()]
    else:
        parts += [widget_search(), widget_popular(), widget_recent(), widget_cats(), widget_ad(), widget_tags()]
    return '<aside class="sidebar">' + ''.join(parts) + '</aside>'

def post_card(p, wide=False):
    cls = 'post-card is-wide' if wide else 'post-card'
    return f'''<article class="{cls}"{(' data-cat="%s"' % p['cat'])}>
  <a class="thumb" href="{p['slug']}" tabindex="-1" aria-hidden="true">
    {badge(p['cat'], True)}
    <img src="{p['img']}" alt="{p['alt']}" loading="lazy">
  </a>
  <div class="body">
    <h3><a href="{p['slug']}">{p['title']}</a></h3>
    <p class="excerpt">{p['excerpt']}</p>
    <div class="meta">
      <span class="who"><span class="avatar">알</span>알바계산</span>
      <span class="sep">·</span><time datetime="{p['iso']}">{p['date']}</time>
      <span class="sep">·</span><span>{read_time(clean_body(p))}분 읽기</span>
    </div>
  </div>
</article>'''

def clean_body(p):
    body = read(p['body'])
    body = body.replace('href="index.html"', 'href="calculators.html"')
    body = body.replace('href="privacy.html"', 'href="about.html"')
    body = body.replace('href="terms.html"', 'href="about.html"')
    body = body.replace('href="guide.html"', 'href="post-guide.html"')
    body = body.replace('href="contact.html"', 'href="mailto:contact@haiyahi.com"')
    # 내부 계산기 페이지 링크 → 계산기 모음 페이지의 해당 위치로
    m = {
        'year-end-tax.html': 'calculators.html#calc-year-end',
        'income-tax-calc.html': 'calculators.html#calc-income',
        'unemployment-calc.html': 'calculators.html#calc-unemployment',
        'loan-interest-calc.html': 'calculators.html#calc-loan',
        'parental-leave-calc.html': 'calculators.html#calc-parental',
    }
    for a, b in m.items():
        body = body.replace('href="%s"' % a, 'href="%s"' % b)
    import re as _re
    body = _re.sub(r'href="(?!https?:|mailto:|#|\.\./)([a-z0-9\-]+\.html)"', 'href="calculators.html"', body)
    return body


def rebase(doc, prefix):
    """하위 폴더(page/N/)에 놓인 페이지의 상대 경로를 사이트 루트 기준으로 올린다."""
    def repl(m):
        attr, url = m.group(1), m.group(2)
        if url.startswith(('http://', 'https://', 'mailto:', 'tel:', '#', 'data:', '//', 'javascript:')):
            return m.group(0)
        return f'{attr}="{prefix}{url}"'
    return re.sub(r'(href|src)="([^"]+)"', repl, doc)


# --------------------------------------------------------------------------- pages
def build_home():
    ordered = [p for p in POSTS if not p.get('featured')]
    featured = [p for p in POSTS if p.get('featured')][0]
    # 1페이지는 카드 3개, 이후 페이지는 2개씩 (7편 → 1·2·3페이지)
    sizes, rest = [3], len(ordered) - 3
    while rest > 0:
        sizes.append(min(2, rest))
        rest -= 2
    chunks, i = [], 0
    for n in sizes:
        chunks.append(ordered[i:i + n])
        i += n
    total = len(chunks)

    for idx, chunk in enumerate(chunks, start=1):
        up = '' if idx == 1 else '../../'
        sib = '' if idx == 1 else '../'
        rel = up
        title = f'{SITE_NAME} — 급여·세금 계산기와 노동 정보' if idx == 1 else f'{SITE_NAME} — 글 목록 {idx}페이지'
        desc = '2026년 최저임금과 주휴수당, 퇴직금, 4대보험, 연말정산 카드 공제까지 급여명세서를 직접 확인할 수 있게 정리한 블로그입니다.'
        h = [head(title, desc)]
        h.append(header('home'))
        h.append('<main id="main"><div class="wrap"><div class="layout"><div class="content">')

        if idx == 1:
            h.append(f'''<article class="featured">
  <a class="thumb" href="{featured['slug']}" tabindex="-1" aria-hidden="true">
    <span class="cat-badge is-year is-floating">대표 글</span>
    <img src="{featured['img']}" alt="{featured['alt']}">
  </a>
  <div class="body">
    {badge(featured['cat'])}
    <h2><a href="{featured['slug']}">{featured['title']}</a></h2>
    <p>{featured['excerpt']}</p>
    <div class="meta">
      <span class="who"><span class="avatar">알</span>알바계산</span>
      <span class="sep">·</span><time datetime="{featured['iso']}">{featured['date']}</time>
      <span class="sep">·</span><span>{read_time(clean_body(featured))}분 읽기</span>
    </div>
    <a class="btn-read" href="{featured['slug']}" style="margin-top:16px">글 읽기 &rarr;</a>
  </div>
</article>''')
            h.append(ad_slot('is-banner', '728×90'))
            h.append('<div class="sec-head"><h2>최신 글</h2><a class="more" href="category.html">전체 글 보기 &rsaquo;</a></div>')
        else:
            h.append(f'<div class="sec-head"><h2>글 목록 &middot; {idx}페이지</h2><a class="more" href="../category.html">전체 글 보기 &rsaquo;</a></div>')

        cards = []
        for i, p in enumerate(chunk):
            wide = (len(chunk) % 2 == 1 and i == len(chunk) - 1)
            cards.append(post_card(p, wide))
        h.append('<div class="post-grid">' + ''.join(cards) + '</div>')

        # 페이지네이션
        def page_href(n):
            if n == 1:
                return up + 'index.html'
            return (f'page/{n}/index.html' if idx == 1 else f'{sib}{n}/index.html')
        nav = ['<nav class="pagination" aria-label="페이지">']
        if idx > 1:
            nav.append(f'<a class="wide" href="{page_href(idx-1)}">&larr; 이전</a>')
        else:
            nav.append('<span class="wide disabled">&larr; 이전</span>')
        for n in range(1, total + 1):
            if n == idx:
                nav.append(f'<span class="current" aria-current="page">{n}</span>')
            else:
                nav.append(f'<a href="{page_href(n)}">{n}</a>')
        if idx < total:
            nav.append(f'<a class="wide" href="{page_href(idx+1)}">다음 &rarr;</a>')
        else:
            nav.append('<span class="wide disabled">다음 &rarr;</span>')
        nav.append('</nav>')
        h.append(''.join(nav))

        h.append('</div>')  # content
        h.append(sidebar(rel=rel))
        h.append('</div></div></main>')
        h.append(footer())

        out = ROOT / ('index.html' if idx == 1 else f'page/{idx}/index.html')
        out.parent.mkdir(parents=True, exist_ok=True)
        page_html = ''.join(h)
        if up:
            page_html = rebase(page_html, up)
        out.write_text(page_html, encoding='utf-8')
        print('  home ->', out.relative_to(ROOT))


def build_posts():
    for i, p in enumerate(POSTS):
        body = clean_body(p)
        mins = read_time(body)
        others = [q for q in POSTS if q is not p][:3]
        related = ''.join(f'''<article class="related-card">
  <a class="thumb" href="{q['slug']}" tabindex="-1" aria-hidden="true"><img src="{q['img']}" alt="" loading="lazy"></a>
  <div class="body"><h3><a href="{q['slug']}">{q['title']}</a></h3><time datetime="{q['iso']}">{q['date']}</time></div>
</article>''' for q in others)

        h = [head(f"{p['title']} — {SITE_NAME}", p['excerpt'])]
        h.append(header(p['cat']))
        h.append('''<div class="progress" id="read-progress" aria-hidden="true"></div>''')
        h.append('<main id="main"><div class="wrap"><div class="layout"><div class="content">')
        h.append(f'''<nav class="breadcrumb" aria-label="위치">
  <a href="index.html">홈</a><span class="sep">›</span>
  <a href="category.html?cat={p['cat']}">{cat_of(p['cat'])[0]}</a><span class="sep">›</span>
  <span>글</span>
</nav>
<header class="post-head">
  {badge(p['cat'])}
  <h1 class="post-title">{p['title']}</h1>
  <div class="post-meta">
    <span class="who"><span class="avatar">알</span>알바계산 편집팀</span>
    <span class="sep">·</span>
    <time datetime="{p['iso']}">{p['iso'].replace('-', '.')}</time>
    <span class="sep">·</span>
    <span>{mins}분 읽기</span>
    <span class="sep">·</span>
    <a href="#comments">댓글 0</a>
  </div>
</header>
<figure class="post-thumb" style="margin-left:0;margin-right:0">
  <img src="{p['img']}" alt="{p['alt']}">
</figure>
<p class="thumb-caption">사진: 미리보기용 이미지</p>

<details class="toc-mobile">
  <summary>목차 열기</summary>
  <nav class="toc" id="toc-mobile" aria-label="글 목차"></nav>
</details>
''')
        h.append(ad_slot('is-inline', '본문 상단'))
        h.append(f'<article class="entry"><p>{p["intro"]}</p>{body}</article>')
        h.append('''<div class="author-box">
  <span class="avatar">알</span>
  <div>
    <b>알바계산 편집팀</b>
    <div class="role">급여·노동 정보 에디터</div>
    <p>최저임금 고시와 근로기준법, 4대보험 요율을 확인해 급여명세서와 대조할 수 있는 숫자로 정리합니다. 모든 계산은 브라우저 안에서만 이루어집니다.</p>
  </div>
</div>''')
        h.append(f'<section class="related"><div class="sec-head"><h2>관련 글</h2><a class="more" href="category.html">더 보기 &rsaquo;</a></div><div class="related-grid">{related}</div></section>')
        h.append('''<section class="comments" id="comments">
  <h2>댓글 0</h2>
  <p class="lead">로그인 없이 댓글을 남길 수 있습니다. (미리보기에서는 저장되지 않습니다)</p>
  <form class="comment-form" data-preview-form>
    <label class="sr-only" for="comment">댓글 내용</label>
    <textarea id="comment" placeholder="궁금한 점이나 계산 결과를 남겨 주세요."></textarea>
    <div class="row">
      <span class="note">워드프레스 기본 댓글 영역 &middot; 스팸 방지 플러그인 연동 자리</span>
      <button type="submit">댓글 달기</button>
    </div>
  </form>
</section>''')
        h.append('</div>')  # content
        h.append(sidebar(toc=True))
        h.append('</div></div></main>')
        h.append(footer())
        (ROOT / p['slug']).write_text(''.join(h), encoding='utf-8')
        print('  post ->', p['slug'])


def build_category():
    tabs = [('all', '전체', len(POSTS))] + [(k, v[0], v[2]) for k, v in CATS.items()]
    tab_html = ''.join(
        f'<a href="category.html{"?cat=" + k if k != "all" else ""}" data-tab="{k}">{label}<span class="c">{n}</span></a>'
        for k, label, n in tabs)
    h = [head(f'글 모아보기 — {SITE_NAME}', '노동·세금·연말정산·자동차 카테고리별 글 목록입니다.')]
    h.append(header('labor'))
    h.append('''<main id="main"><div class="wrap"><div class="layout"><div class="content">
<header class="page-head">
  <span class="eyebrow">카테고리</span>
  <h1>글 모아보기</h1>
  <p>관심 있는 주제를 고르면 해당 카테고리의 글만 모아 볼 수 있습니다.</p>
</header>''')
    h.append(f'<nav class="cat-tabs" aria-label="카테고리">{tab_html}</nav>')
    h.append('<div class="cat-desc" id="cat-desc"><b>전체 글</b> — 노동·세금·연말정산·자동차 카테고리에 쌓인 글을 최신순으로 모았습니다.</div>')
    h.append('<div class="post-grid" id="post-list">' + ''.join(post_card(p) for p in POSTS) + '</div>')
    h.append('''<div class="empty-state" id="empty-state" hidden>
  <div class="ico">&#128221;</div>
  <b id="empty-text">해당하는 글이 없습니다.</b>
  <p>다른 카테고리를 선택하거나 검색어를 바꿔 보세요.</p>
</div>''')
    h.append('</div>')
    h.append(sidebar())
    h.append('</div></div></main>')
    h.append(footer())
    (ROOT / 'category.html').write_text(''.join(h), encoding='utf-8')
    print('  category -> category.html')


def fix_embed(src):
    """wp-embeds 원본의 클래스 접두사 누락 버그를 고쳐 페이지에 넣는다."""
    s = src
    s = s.replace("badge.className = 'badge ' + (isRefund ? 'badge--ok' : (absDiff < 1 ? 'badge--info' : 'badge--no'));",
                  "badge.className = 'pk-badge ' + (isRefund ? 'pk-badge--ok' : (absDiff < 1 ? 'pk-badge--info' : 'pk-badge--no'));")
    s = s.replace("badge.className = 'badge ' + (wage > 0 ? 'badge--ok' : 'badge--warn');",
                  "badge.className = 'pk-badge ' + (wage > 0 ? 'pk-badge--ok' : 'pk-badge--warn');")
    s = s.replace("badge.className = 'badge ' + (total > 0 ? 'badge--ok' : 'badge--warn');",
                  "badge.className = 'pk-badge ' + (total > 0 ? 'pk-badge--ok' : 'pk-badge--warn');")
    s = s.replace('class=\\"notice-icon\\"', 'class=\\"pk-notice-icon\\"')
    s = s.replace('class="notice-icon"', 'class="pk-notice-icon"')
    return s


def build_calculators():
    tiles = []
    for anchor, ico, name, desc, _src, tag, _note in CALCS:
        tiles.append(f'''<a class="calc-tile" href="#{anchor}">
  <span class="ico" aria-hidden="true">{ico}</span>
  <div><b>{name}</b><span>{desc}</span><span class="go">{tag} &middot; 바로 계산 &rarr;</span></div>
</a>''')
    for href, ico, name, desc, go in POST_TILES:
        tiles.append(f'''<a class="calc-tile" href="{href}">
  <span class="ico" aria-hidden="true">{ico}</span>
  <div><b>{name}</b><span>{desc}</span><span class="go">{go} &rarr;</span></div>
</a>''')

    sections = []
    for i, (anchor, ico, name, desc, srcfile, tag, note) in enumerate(CALCS):
        embed = fix_embed((ALBA / 'wp-embeds' / srcfile).read_text(encoding='utf-8'))
        note_html = f'<div class="calc-note" style="margin:12px 0 0">{note}</div>' if note else ''
        sections.append(f'''<section class="calc-section" id="{anchor}">
  <div class="head"><h2>{name}</h2><span class="tag">{tag} &middot; 동작 확인</span></div>
  <p class="hint" style="margin:10px 0 0">{desc}</p>
  {note_html}
  {embed}
  <p class="calc-note">이 계산기는 워드프레스 편집기의 <strong>사용자 정의 HTML</strong> 블록에 위 코드를 그대로 붙여넣는 방식입니다. 별도 플러그인 없이 동작하고, 입력값은 서버로 전송되지 않습니다.</p>
</section>''')

    h = [head(f'계산기 모음 — {SITE_NAME}', '연말정산 환급액, 종합소득세, 실업급여, 대출이자, 육아휴직급여를 로그인 없이 바로 계산합니다.')]
    h.append(header('calc'))
    h.append('''<main id="main"><div class="wrap"><div class="layout"><div class="content entry" style="font-size:16px">
<header class="page-head">
  <span class="eyebrow">무료 계산기 5종</span>
  <h1>계산기 모음</h1>
  <p>2026년 기준 요율과 법령을 반영했습니다. 입력하는 즉시 결과가 바뀌고, 입력값은 브라우저 밖으로 나가지 않습니다.</p>
</header>''')
    h.append('<div class="calc-grid">' + ''.join(tiles) + '</div>')
    h.append(ad_slot('is-inline', '계산기 목록 아래'))
    h.append(''.join(sections))
    h.append('''<div class="calc-note" style="margin-top:34px">
  <strong>다음 업데이트 예정</strong> — 연봉 실수령액·퇴직금 계산기와 주휴수당·급여명세서 계산기는 기존 계산기 사이트의 로직을 그대로 옮겨 이 페이지에 붙일 예정입니다.
  워드프레스로 옮길 때도 같은 방식(사용자 정의 HTML 블록)으로 이전합니다.
</div>''')
    h.append('</div>')
    h.append(sidebar())
    h.append('</div></div></main>')
    h.append(footer())
    (ROOT / 'calculators.html').write_text(''.join(h), encoding='utf-8')
    print('  calculators -> calculators.html')


def build_about():
    h = [head(f'사이트 소개 — {SITE_NAME}', '알바계산은 주휴수당과 급여를 직접 확인할 수 있도록 만든 무료 계산 블로그입니다.')]
    h.append(header('about'))
    h.append('''<main id="main"><div class="wrap"><div class="layout"><div class="content">
<header class="page-head">
  <span class="eyebrow">About</span>
  <h1>사이트 소개</h1>
  <p>급여명세서에 찍힌 숫자가 맞는지 스스로 확인할 수 있게, 계산기와 근거 글을 함께 정리합니다.</p>
</header>
<article class="entry">
  <p>알바계산은 아르바이트·단기근로자와 그 가족이 급여명세서를 직접 검산할 수 있도록 만든 무료 도구입니다. 시급과 근무시간만 넣으면 주휴수당, 주급, 월 환산액, 공제 후 실수령액을 보여 주고, 왜 그 숫자가 나왔는지 근거 조문과 함께 설명합니다.</p>

  <h2 id="standard">계산 기준</h2>
  <div class="table-scroll"><table>
    <tbody>
      <tr><th>최저임금</th><td>2026년 10,320원(월 2,156,880원) · 2027년 10,700원(월 2,236,300원)</td></tr>
      <tr><th>최저임금 근거</th><td>고용노동부고시 제2025-47호(2025.8.5) · 제2026-60호(2026.8.5)</td></tr>
      <tr><th>주휴수당</th><td>근로기준법 제55조, 같은 법 시행령 제30조 — 주 15시간 이상 · 소정근로일 개근 · 계속 근무</td></tr>
      <tr><th>주휴시간</th><td>주 40시간 이상 8시간, 미만은 (주 소정근로시간 ÷ 40) × 8시간</td></tr>
      <tr><th>월 환산</th><td>주급 × 4.345주 (365 ÷ 12 ÷ 7), 급여 비교는 209시간 기준</td></tr>
      <tr><th>3.3% 원천징수</th><td>소득세 3% + 지방소득세 0.3% (사업소득)</td></tr>
      <tr><th>4대보험(2026년 근로자)</th><td>국민연금 4.75% · 건강보험 3.595% · 장기요양(건강보험료의 13.14%) · 고용보험 0.9%</td></tr>
      <tr><th>가산수당</th><td>근로기준법 제56조 — 연장·야간 50%, 휴일 8시간 이내 50%·초과 100% (상시 5인 이상)</td></tr>
      <tr><th>퇴직금</th><td>1일 평균임금 × 30일 × (계속근로일수 ÷ 365), 1년 이상·주 15시간 이상</td></tr>
    </tbody>
  </table></div>

  <h2 id="limit">계산의 한계</h2>
  <p>정확한 계산을 위해 다음 항목은 반영하지 않았습니다. 실제 지급액은 근로계약서와 회사 규정에 따라 달라질 수 있습니다.</p>
  <ul>
    <li>근로소득세·지방소득세 — 4대보험 계산에는 포함되지 않습니다.</li>
    <li>국민연금 기준소득월액 하한(41만 원)과 월 8일 미만 근무자의 가입 제외</li>
    <li>식대·교통비 등 비과세 수당, 상여금, 연차수당</li>
    <li>수습 기간 최저임금 90% 감액 적용 여부, 5인 미만 사업장의 가산수당 제외</li>
  </ul>
  <div class="callout warn">
    계산 결과는 근로계약 내용을 확인하기 위한 <strong>참고 자료</strong>입니다. 법적 효력이 없으며, 개별 사안은 근로계약서·취업규칙과 노무 전문가의 검토를 따릅니다.
  </div>

  <h2 id="privacy">개인정보와 광고</h2>
  <p>계산기에 입력한 시급·근무시간·이름 등은 <strong>브라우저 안에서만 계산</strong>되고 서버로 전송되거나 저장되지 않습니다. 사이트에는 Google AdSense 광고가 들어가며, 광고 제공 과정에서 쿠키가 사용될 수 있습니다. 광고 위치는 본문 상단·중간·하단과 사이드바입니다.</p>
  <p>문의는 <a href="mailto:contact@haiyahi.com">contact@haiyahi.com</a>으로 보내 주세요.</p>

  <h2 id="update">업데이트 이력</h2>
  <ul>
    <li>2026. 12. 03. — 워드프레스 이전을 앞두고 블로그형 레이아웃 미리보기를 제작했습니다.</li>
    <li>2026. 12. 01. — 정보글 5편(최저임금·4대보험과 3.3%·퇴직금·가산수당·연차와 해고예고) 추가, 사이트 주소를 haiyahi.com으로 정리.</li>
    <li>2026. 11. 24. — 사이트 오픈. 2026·2027년 최저임금과 2026년 4대보험 요율 반영.</li>
  </ul>
  <div class="cta-box">
    <h2>바로 계산해 보세요</h2>
    <p>로그인 없이, 무료로 사용할 수 있습니다.</p>
    <a class="btn btn--primary" href="calculators.html">계산기 열기</a>
  </div>
</article>
</div>''')
    h.append(sidebar())
    h.append('</div></div></main>')
    h.append(footer())
    (ROOT / 'about.html').write_text(''.join(h), encoding='utf-8')
    print('  about -> about.html')


if __name__ == '__main__':
    print('building…')
    build_home()
    build_posts()
    build_category()
    build_calculators()
    build_about()
    (ROOT / '.nojekyll').write_text('', encoding='utf-8')
    (ROOT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf-8')
    print('done')
