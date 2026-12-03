# 뮤즈가이드 — 메타뮤즈 한국 가이드 (정적 사이트)

메타뮤즈(Meta Muse)를 처음 시작하는 한국 사용자를 위한 정보 사이트입니다.
서버·DB·로그인 없이 **순수 정적 HTML/CSS/JS**로 동작하며, 애드센스 심사를 염두에 두고 만들었습니다.

- 확인 기준일: **2026년 12월 3일**
- 페이지: 총 **11개** (허브 1 + 가이드 6 + 필수 4)
- 도메인 자리표시자: `https://muse.haiyahi.com`

---

## 1. 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 메인 허브 — 3단계 요약·가이드 목록·초대코드 카드·FAQ (체크리스트·타이머·계산기는 접힌 ‘준비 도구’ 안) |
| `guide-what-is-muse.html` | 메타뮤즈란? 기능·요금제·한국 출시 현황 |
| `guide-korea-signup.html` | 가입 방법 — 지원 7개국 공식 5단계, 한국 출시 전 준비 4가지 |
| `guide-age-verification.html` | 나이 확인(카드 $1·인스타·페북·신분증)과 복구 순서 |
| `guide-invite-code.html` | 초대코드 10억 토큰, 48시간, 실패 메시지 |
| `guide-how-to-use.html` | 첫 세팅, 커넥터, 예약 작업, 요청문 6가지 |
| `guide-monetization-faq.html` | 429·약관 오류·코드 메뉴 해결 + 활용 팁 |
| `about.html` | 사이트 소개·편집 원칙·검증 방법·광고 고지 |
| `privacy.html` | 개인정보처리방침(애드센스·쿠키 고지 포함) |
| `contact.html` | 문의 안내 |
| `terms.html` | 이용약관 |
| `style.css` | 디자인 시스템 전체 (다크 네이비 + 블루, 390/768/1280 대응) |
| `app.js` | 내비게이션·체크리스트·타이머·토큰 계산기·코드 복사 |
| `robots.txt`, `sitemap.xml` | SEO |
| `swap-domain.sh` | 도메인·문의 메일 일괄 치환 |

---

## 2. 로컬에서 확인하기

```bash
cd web-tools/metamuse-guide
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000
```

`file://`로 열면 localStorage·fetch 동작이 브라우저마다 달라질 수 있으니, 반드시 HTTP로 확인하세요.

---

## 3. 도메인 바꾸기 (1초 컷)

정식 도메인이 정해지면 **한 줄**로 끝납니다.

```bash
./swap-domain.sh https://내도메인.com
```

`canonical`, `og:url`, `sitemap.xml`, `robots.txt`, 문의 메일(`contact@내도메인.com`)이 함께 바뀝니다.
치환 후 남은 자리표시자가 없는지 스크립트가 확인해 줍니다.

> 문의 메일함은 도메인 구입처(가비아·Cloudflare 등)에서 `contact@` 주소를 만들어야 실제로 받을 수 있습니다.
> 메일함을 만들기 전까지는 개인 메일로 임시 연결해도 됩니다.

---

## 4. 배포

### Cloudflare Pages (권장)
1. Cloudflare 대시보드 → Workers & Pages → Create → Pages → Upload assets
2. 이 폴더(`web-tools/metamuse-guide`) 전체를 업로드
3. 커스텀 도메인 연결 (예: `muse.haiyahi.com`)

### GitHub Pages
```bash
cd web-tools/metamuse-guide
git init && git add . && git commit -m "metamuse guide"
git branch -M main
git remote add origin https://github.com/<계정>/<저장소>.git
git push -u origin main
# 저장소 Settings → Pages → Branch: main / root
```
`<계정>.github.io` 서브도메인은 애드센스 신청이 막히므로 **개인 도메인 연결이 필수**입니다.

### 배포 후 순서
1. `swap-domain.sh`로 도메인 치환 → 재배포
2. 구글 서치콘솔 → 속성 추가 → `sitemap.xml` 제출
3. 네이버 서치어드바이저 → 사이트 등록 → `robots.txt` 확인
4. 애드센스 신청 (심사 2~4주)

---

## 5. 애드센스 붙이는 법

1. 모든 HTML의 `<head>`에 있는 아래 주석을 찾습니다.
   ```html
   <!-- AdSense 스크립트: 승인 후 주석 해제 -->
   ```
2. 아래 코드로 교체합니다.
   ```html
   <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>
   ```
3. 광고를 넣을 위치의 주석을 찾습니다.
   ```html
   <!-- ▼ ADSENSE_SLOT: 본문 상단 (반응형) — 승인 후 광고 코드로 교체 -->
   <div class="ad-slot" aria-hidden="true">AD</div>
   ```
4. `div.ad-slot`을 실제 광고 단위 코드로 바꿉니다.
   ```html
   <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-XXXXXXXXXXXXXXXX"
        data-ad-slot="1234567890" data-ad-format="auto" data-full-width-responsive="true"></ins>
   <script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
   ```
5. 사이트 루트에 `ads.txt` 추가:
   ```
   google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0
   ```

광고 슬롯 위치: index 2곳(도구 아래·FAQ 아래), 각 가이드 2곳(리드 직후·본문 하단), about/contact 각 1곳, privacy/terms는 주석만(선택).

---

## 6. 콘텐츠 관리 규칙

- 모든 글 상단의 **마지막 확인일**을 갱신합니다(현재 2026.12.03).
- 구조화 데이터의 `dateModified`도 함께 수정합니다.
- 사실이 바뀌면 본문 + `article-foot`(근거) + `sitemap.xml`의 `lastmod`를 같이 고칩니다.
- 무료 한도·요금·코드 정책처럼 Meta가 공개하지 않는 값은 **추정임을 본문에 표시**합니다.

### 확인된 기준값 (2026.12.03)
- 서비스 국가: 미국·캐나다·일본·싱가포르·멕시코·호주·영국 (7개국), 한국 미출시
- 요금: Free(한도 비공개) / Power 월 $20 · 주 5억 토큰 / Maximum 월 $100 · 주 30억 토큰
- 초대코드: 신규 가입 후 48시간 이내, 계정당 1회, 코드당 20~30회, 양쪽 각 10억 토큰
- 나이 확인: 카드 $1 가승인(5~7영업일 반환) / 인스타·페북 연동 / 신분증
- 2026.12.02 전자신문: 이달 국내 출시 관측

---

## 7. 검증 기록

`python3 work/verify_site.py`, `python3 work/verify_site2.py`(워크스페이스 루트 기준)로 확인했습니다.

- 1차: 95개 항목 — 페이지 로드·타이틀·메타·canonical·중복 id·가로 넘침·내부 링크·앵커·콘솔 에러·체크리스트/타이머/계산기 동작·본문 분량(6편 3,552~5,544자)
- 2차: 반응형 경계 360~1440px 8구간, 헤더 겹침, 상태 저장(새로고침), 지난 시각 입력 시 마감 처리, 스킵 링크 포커스, 인쇄 스타일, JSON-LD·사이트맵 유효성 — 전부 통과
- 스크린샷: `work/shots/muse_site_pc.png`, `work/shots/muse_site_mobile.png`

---

## 8. 남은 작업 (사람이 결정할 것)

1. 도메인 확정 → `swap-domain.sh` 실행
2. 호스팅 업로드 → 서치콘솔·서치어드바이저 등록
3. 애드센스 신청 → 승인 후 광고 코드 삽입
4. `contact@` 메일함 개설
5. (선택) 사이트 로고 이미지·파비콘 교체 — 현재는 인라인 SVG
