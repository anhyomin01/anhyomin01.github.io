/* haiyahi.com 워드프레스 미리보기 — 공통 스크립트
   메뉴 토글 · 목차 생성/추적 · 읽기 진행률 · 카테고리·검색 필터 */
(function () {
  'use strict';

  /* ---------- 모바일 메뉴 ---------- */
  var burger = document.querySelector('.burger');
  var mobileMenu = document.getElementById('mobile-menu');
  if (burger && mobileMenu) {
    burger.addEventListener('click', function () {
      var open = mobileMenu.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    mobileMenu.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        mobileMenu.classList.remove('is-open');
        burger.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- 읽기 진행률 ---------- */
  var bar = document.getElementById('read-progress');
  if (bar) {
    var onScroll = function () {
      var h = document.documentElement;
      var total = h.scrollHeight - h.clientHeight;
      var pct = total > 0 ? (h.scrollTop || document.body.scrollTop) / total : 0;
      bar.style.width = Math.max(0, Math.min(1, pct)) * 100 + '%';
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ---------- 목차 ---------- */
  var entry = document.querySelector('.entry');
  var tocTargets = [
    document.getElementById('toc-sidebar'),
    document.getElementById('toc-mobile')
  ].filter(Boolean);

  function slugify(text) {
    var s = text.replace(/[^\w\uAC00-\uD7A3\s-]/g, '').trim().replace(/\s+/g, '-');
    return s || 'section';
  }

  if (entry && tocTargets.length) {
    var heads = Array.prototype.slice.call(entry.querySelectorAll('h2, h3')).filter(function (h) {
      return !h.closest('.cta-box') && !h.closest('.comments');
    });
    var used = {};
    var items = heads.map(function (h) {
      var text = (h.textContent || '').trim();
      if (!h.id) {
        var base = slugify(text), id = base, n = 2;
        while (used[id] || document.getElementById(id)) { id = base + '-' + n++; }
        h.id = id;
      }
      used[h.id] = true;
      return { el: h, id: h.id, text: text, level: h.tagName === 'H3' ? 3 : 2 };
    });

    if (items.length) {
      tocTargets.forEach(function (target) {
        var ol = document.createElement('ol');
        items.forEach(function (it) {
          var li = document.createElement('li');
          li.className = it.level === 3 ? 'lvl3' : 'lvl2';
          var a = document.createElement('a');
          a.href = '#' + it.id;
          a.textContent = it.text;
          a.setAttribute('data-toc-id', it.id);
          li.appendChild(a);
          ol.appendChild(li);
        });
        target.innerHTML = '';
        target.appendChild(ol);
      });

      /* 스크롤 위치에 따라 현재 목차 강조 */
      var links = Array.prototype.slice.call(document.querySelectorAll('.toc a[data-toc-id]'));
      var ticking = false;
      var sync = function () {
        ticking = false;
        var offset = 120;
        var current = items[0];
        for (var i = 0; i < items.length; i++) {
          if (items[i].el.getBoundingClientRect().top - offset <= 0) current = items[i];
          else break;
        }
        links.forEach(function (a) {
          a.classList.toggle('is-active', a.getAttribute('data-toc-id') === current.id);
        });
      };
      window.addEventListener('scroll', function () {
        if (!ticking) { ticking = true; window.requestAnimationFrame(sync); }
      }, { passive: true });
      sync();
    }
  }

  /* ---------- 카테고리 · 검색 필터 (category.html) ---------- */
  var list = document.getElementById('post-list');
  if (list) {
    var params = new URLSearchParams(location.search);
    var cat = params.get('cat') || 'all';
    var q = (params.get('q') || '').trim().toLowerCase();
    var cards = Array.prototype.slice.call(list.querySelectorAll('[data-cat]'));
    var empty = document.getElementById('empty-state');
    var emptyText = document.getElementById('empty-text');
    var catDesc = document.getElementById('cat-desc');
    var descs = {
      labor: '<b>노동</b> — 최저임금, 주휴수당, 퇴직금, 연차·수당처럼 급여명세서에서 바로 확인할 수 있는 노동법 기준을 정리합니다.',
      tax: '<b>세금</b> — 4대보험과 3.3% 원천징수, 종합소득세처럼 월급에서 빠지거나 돌려받는 세금을 숫자로 비교합니다.',
      year: '<b>연말정산</b> — 12월에 결정해야 환급이 커지는 항목과 1월 정산 서류를 한 번에 정리합니다.',
      car: '<b>자동차</b> — 차량 유지비와 보험·점검처럼 매달 새는 돈을 줄이는 글을 준비하고 있습니다. 기존 자동차 블로그 글을 이전하면 이 자리에 표시됩니다.'
    };

    /* 탭 활성 표시 */
    Array.prototype.forEach.call(document.querySelectorAll('.cat-tabs a'), function (a) {
      var target = a.getAttribute('data-tab');
      if (target === cat) a.classList.add('is-active');
    });

    var visible = 0;
    cards.forEach(function (card) {
      var okCat = (cat === 'all') || (card.getAttribute('data-cat') === cat);
      var hay = (card.textContent || '').toLowerCase();
      var okQ = !q || hay.indexOf(q) !== -1;
      var show = okCat && okQ;
      card.hidden = !show;
      if (show) visible++;
    });

    if (empty) {
      empty.hidden = visible > 0;
      var emptyMsg = {
        car: '자동차 카테고리는 아직 글이 없습니다.',
        tax: '세금 카테고리에 해당하는 글이 없습니다.',
        year: '연말정산 카테고리에 해당하는 글이 없습니다.',
        labor: '노동 카테고리에 해당하는 글이 없습니다.'
      };
      if (emptyText) {
        emptyText.textContent = q
          ? '"' + params.get('q') + '"에 해당하는 글이 없습니다. 다른 단어로 검색해 보세요.'
          : (emptyMsg[cat] || '해당하는 글이 없습니다.');
      }
    }
    if (catDesc) {
      catDesc.innerHTML = q
        ? '"<b>' + params.get('q').replace(/</g, '&lt;') + '</b>" 검색 결과 ' + visible + '건'
        : (descs[cat] || '<b>전체 글</b> — 노동·세금·연말정산·자동차 카테고리에 쌓인 글을 최신순으로 모았습니다.');
    }
    document.title = (q ? '검색: ' + params.get('q') : (cat !== 'all' && descs[cat] ? document.querySelector('.cat-tabs a.is-active').textContent.replace(/\s*\d+$/, '') : '전체 글')) + ' — 알바계산';
  }

  /* ---------- 사이드바 검색 ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('form[data-search]'), function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = form.querySelector('input[name="q"]');
      var v = input ? input.value.trim() : '';
      location.href = 'category.html' + (v ? '?q=' + encodeURIComponent(v) : '');
    });
  });

  /* ---------- 댓글 폼 (미리보기 안내) ---------- */
  var commentForm = document.querySelector('form[data-preview-form]');
  if (commentForm) {
    commentForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var note = commentForm.querySelector('.note');
      if (note) note.textContent = '미리보기입니다. 실제 워드프레스에서는 댓글이 저장되고 승인 후 표시됩니다.';
    });
  }
})();
