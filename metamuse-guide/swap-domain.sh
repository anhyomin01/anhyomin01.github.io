#!/usr/bin/env bash
# 뮤즈가이드 — 도메인 일괄 치환 스크립트
# 사용법: ./swap-domain.sh https://내도메인.com
#   canonical, og:url, sitemap.xml, robots.txt, 문의 이메일이 한 번에 바뀝니다.
set -euo pipefail

OLD="https://muse.haiyahi.com"
OLD_MAIL="contact@muse.haiyahi.com"

if [ $# -ne 1 ]; then
  echo "사용법: ./swap-domain.sh https://내도메인.com"
  echo "예시:   ./swap-domain.sh https://muse.example.kr"
  exit 1
fi

NEW="${1%/}"

case "$NEW" in
  http://*|https://*) ;;
  *) echo "오류: http:// 또는 https:// 로 시작해야 합니다."; exit 1 ;;
esac

HOST="${NEW#https://}"
HOST="${HOST#http://}"
NEW_MAIL="contact@${HOST}"

echo "치환: $OLD  →  $NEW"
echo "치환: $OLD_MAIL  →  $NEW_MAIL"

FILES=$(grep -rl -e "$OLD" -e "$OLD_MAIL" --include='*.html' --include='*.txt' --include='*.xml' . || true)

if [ -z "$FILES" ]; then
  echo "치환할 파일이 없습니다. (이미 바뀌었을 수 있습니다)"
  exit 0
fi

for f in $FILES; do
  # macOS/BSD와 GNU sed 모두에서 동작하도록 임시 파일 방식 사용
  sed -e "s|${OLD}|${NEW}|g" -e "s|${OLD_MAIL}|${NEW_MAIL}|g" "$f" > "$f.tmp"
  mv "$f.tmp" "$f"
  echo "  · $f"
done

echo "완료. 남은 자리표시자 확인:"
grep -rn "muse.haiyahi.com" --include='*.html' --include='*.txt' --include='*.xml' . || echo "  (없음)"
