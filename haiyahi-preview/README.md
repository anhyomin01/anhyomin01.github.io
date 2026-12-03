# haiyahi.com — 워드프레스 미리보기

워드프레스(GeneratePress 계열 테마)로 운영할 때의 **모습을 그대로 재현한 정적 미리보기**입니다.
결제·도메인·호스팅 없이 GitHub Pages에 올려 폰에서 직접 눌러볼 수 있습니다.

- 실제 배포 주소: **https://anhyomin01.github.io/haiyahi-preview/**
- 배포 위치: `anhyomin01.github.io` 저장소의 `haiyahi-preview/` 폴더 (GitHub Pages 자동 빌드)
- 대상 도메인: `haiyahi.com` (미구매)

## 페이지

| 파일 | 역할 |
| --- | --- |
| `index.html` | 블로그 홈 — 대표 글 큰 카드, 최신 글 카드, 사이드바, 페이지네이션 1 |
| `page/2/index.html`, `page/3/index.html` | 페이지네이션 2·3 (워드프레스의 `/page/2/` 주소 구조) |
| `post-yeonmaljeongsan.html` | 글 상세 — 연말정산 카드 소득공제 (대표 이미지·목차·관련 글·댓글 자리) |
| `post-minimum-wage.html` | 글 상세 — 2026년 최저임금 |
| `post-severance.html` / `post-night-overtime.html` / `post-annual-leave.html` / `post-tax-vs-insurance.html` / `post-guide.html` | 나머지 글 5편 |
| `calculators.html` | 계산기 모음 — 카드 8개 + **실제 동작하는 계산기 5종** |
| `category.html` | 카테고리별 글 목록 (`?cat=labor·tax·car·year`, `?q=검색어`) |
| `about.html` | 사이트 소개·계산 기준·개인정보 |

## 계산기 5종 (워드프레스 사용자 정의 HTML 방식 그대로)

`web-tools/albagyesan/wp-embeds/` 의 임베드를 **수정 없이 그대로** 넣었습니다.
외부 스크립트·라이브러리 의존이 없어 워드프레스 편집기의 `사용자 정의 HTML` 블록에 붙여넣으면 그대로 동작합니다.

1. 연말정산 예상 환급액 (`pky-`)
2. 종합소득세 (`pki-`)
3. 실업급여(구직급여) (`pku-`)
4. 대출이자 (`pkl-`)
5. 육아휴직급여 (`pkp-`)

원본 계산기 페이지와 같은 값을 넣어 결과를 대조했고 5종 모두 일치했습니다.

## 디자인 기준

- 파스텔 파랑(`#3182f6`)·회색 톤은 `web-tools/albagyesan/style.css` 계승
- 헤더(로고+가로 메뉴+모바일 햄버거), 대표 글 카드, 카드형 글 목록, 사이드바 위젯,
  스크롤을 따라오는 사이드 목차, 작성자 박스, 관련 글, 댓글 폼 자리 — 워드프레스 테마 전형
- 브레이크포인트: 폰 640px 이하 / 태블릿 1000px 이하(사이드바 2열) / PC 1160px
- 폰 390px에서 가로 스크롤 없음(표만 표 안에서 가로 스크롤)

## 광고 자리

`<!-- AdSense 광고 슬롯: 승인 후 ... -->` 주석과 점선 박스로 표시했습니다.
실제 애드센스 스크립트는 넣지 않았습니다(승인 전). 위치:

- 홈: 대표 글 아래 728×90
- 글 상세: 본문 상단, 사이드바 300×250
- 계산기 모음: 목록 아래

## 재빌드

```bash
cd web-tools/haiyahi-wordpress-preview
python3 _src/build.py          # 페이지 재생성 (글 본문은 ../albagyesan 에서 읽어 옴)
python3 _src/check2.py         # 링크·레이아웃·계산기 자체 검수 (로컬 서버 8107 필요)
```

## 실제 워드프레스로 옮길 때

1. 도메인 `haiyahi.com` 구매 → 호스팅(예: 카페24·클라우드웨이즈) 신청
2. 워드프레스 설치 → 테마 **GeneratePress**(또는 Astra) 설치, 이 미리보기와 같은 메뉴·위젯 구성
3. 글 7편 본문을 그대로 붙여넣기 (이 미리보기의 `.entry` 본문 HTML이 원문)
4. 계산기는 `calculators.html` 의 각 계산기 블록을 `사용자 정의 HTML` 블록으로 붙여넣기
5. 목차 플러그인(예: Easy Table of Contents)으로 사이드 목차 재현
6. 애드센스 승인 후 광고 코드 삽입 (`<!-- AdSense 광고 슬롯 -->` 위치)
7. 검색 노출: 이 미리보기는 `robots.txt`로 수집을 막아 두었으므로, 실제 사이트에서만 색인을 허용

## 배포·수정 방법

```bash
# 이 폴더를 고친 뒤
cd /workspace/tmp/haiyahi-deploy && git pull --rebase origin main
python3 - <<'PY'
import shutil, pathlib
src = pathlib.Path('/workspace/web-tools/haiyahi-wordpress-preview')
dst = pathlib.Path('/workspace/tmp/haiyahi-deploy/haiyahi-preview')
shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=lambda d, n: [x for x in n if x in ('.git','__pycache__') or pathlib.Path(d).name=='shots'])
PY
git add -A && git commit -m "haiyahi-preview 갱신" && git push origin main
```

> GitHub 연동(Pickle 앱)에는 저장소 생성 권한이 없어 `haiyahi-preview` 저장소를 새로 만들지 못했습니다.
> 그래서 이미 Pages가 켜져 있는 `anhyomin01.github.io` 저장소의 하위 폴더로 배포했고, 주소는 처음 계획한
> `https://anhyomin01.github.io/haiyahi-preview/` 그대로입니다. 따로 저장소를 만들면 폴더만 옮기면 됩니다.

## 남은 것

- 자동차 카테고리 글 0편 (미리보기에서는 빈 상태 화면으로 표시)
- 검색은 페이지 안 카드 필터(정적 사이트 한계) — 워드프레스에서는 기본 검색이 동작
- 댓글 폼은 화면만 재현 (저장되지 않음)
- 연봉 실수령액·퇴직금, 주휴수당 계산기는 아직 이 페이지에 넣지 않음 (`web-tools/albagyesan/app.js` 이전 필요)
