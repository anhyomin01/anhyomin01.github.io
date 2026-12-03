# 🧸 뮤즈랜드 (Muse Land)

크림색 캐릭터와 친구들이 노는 **실시간 멀티플레이 놀이터**.
링크만 열면 로그인 없이 닉네임만 적고 바로 들어옵니다.

- 정적 페이지: GitHub Pages
- 실시간 동기화: MQTT over WSS (EMQX 공개 브로커, 계정 없음)
- 캐릭터 위치·채팅·입장/퇴장을 JSON으로 주고받아 서로의 캐릭터가 보입니다.

## 로컬에서 열기

    python3 -m http.server 8080
    # http://localhost:8080

## 구조

- `index.html` — 전체 앱(캔버스 렌더링, 이동, 채팅, 네트워킹)
- `avatar.jpg` — 원본 캐릭터 이미지(입장 화면)
