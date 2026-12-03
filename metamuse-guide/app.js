/* ==========================================================================
   뮤즈가이드 — 공통 스크립트
   · 모바일 내비게이션
   · 가입 준비 체크리스트 & 준비도 계산
   · 초대코드 48시간 타이머
   · 무료 토큰 사용 기간 계산기
   · 코드 복사 버튼
   외부 라이브러리 없음. 모든 기능은 요소가 있을 때만 동작합니다.
   ========================================================================== */
(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var won = function (n) { return Math.round(n).toLocaleString("ko-KR"); };
  var store = {
    get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} },
    del: function (k) { try { window.localStorage.removeItem(k); } catch (e) {} }
  };

  /* ---------------------------------------------------------------- nav */
  function initNav() {
    var toggle = $(".nav-toggle");
    var nav = $("#nav");
    if (!toggle || !nav) return;
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    $$("a", nav).forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
    // 현재 페이지 표시
    var here = location.pathname.split("/").pop() || "index.html";
    $$("a", nav).forEach(function (a) {
      var href = a.getAttribute("href") || "";
      if (href === here || (here === "index.html" && href === "index.html")) a.classList.add("is-active");
    });
  }

  /* ---------------------------------------------------------- checklist */
  var CHECKS = [
    { id: "adult", t: "만 18세 이상 · Meta 계정 준비", d: "이메일·전화번호만으로 만들 수 있습니다. 페이스북·인스타가 없어도 됩니다." },
    { id: "vpn", t: "지원 국가 접속 수단 확보", d: "무료 VPN의 미국 서버 또는 미국 클라우드 브라우저. 데스크톱 크롬을 권장합니다.", tag: "가입 단계만" },
    { id: "id", t: "나이 확인 수단 택 1", d: "본인 명의 카드(해외 결제 가능) / 오래 쓴 인스타·페북 계정 / 신분증.", tag: "필수" },
    { id: "email", t: "본인이 계속 쓸 이메일·전화번호", d: "나중에 로그인·복구에 쓰입니다. 임시 메일은 피하세요." },
    { id: "workspace", t: "PC 크롬 또는 갤럭시 크롬 준비", d: "앱스토어에 앱이 없어 웹으로 가입합니다. 모바일은 '데스크톱 사이트' 모드를 켜 두면 안정적입니다." },
    { id: "code", t: "초대코드 미리 확보", d: "가입 후 48시간 안에만 입력할 수 있습니다. 코드가 마감되면 다른 코드가 필요합니다.", tag: "48시간" },
    { id: "timer", t: "가입 완료 시각 기록", d: "아래 타이머를 켜 두면 48시간 마감을 놓치지 않습니다." }
  ];

  function initChecklist() {
    var list = $("#checklist");
    if (!list) return;
    var saved = {};
    try { saved = JSON.parse(store.get("museChecklist") || "{}") || {}; } catch (e) { saved = {}; }

    list.innerHTML = CHECKS.map(function (c, i) {
      var on = saved[c.id] ? " checked" : "";
      return '<li><label class="check-item">' +
        '<input type="checkbox" data-check="' + c.id + '" id="chk-' + c.id + '"' + on + '>' +
        '<span class="check-box" aria-hidden="true"></span>' +
        '<span><span class="t">' + c.t + (c.tag ? ' <span class="tag">' + c.tag + '</span>' : '') + '</span>' +
        '<span class="d">' + c.d + '</span></span>' +
        '</label></li>';
    }).join("");

    function render() {
      var boxes = $$('input[data-check]', list);
      var done = boxes.filter(function (b) { return b.checked; });
      var pct = Math.round((done.length / boxes.length) * 100);

      var fill = $("#checkFill");
      var count = $("#checkCount");
      var pctEl = $("#checkPct");
      var score = $("#readiness");
      var scoreLabel = $("#readinessLabel");
      var next = $("#nextStep");
      var est = $("#estTime");

      if (fill) fill.style.width = pct + "%";
      if (count) count.innerHTML = "<b>" + done.length + "</b> / " + boxes.length + " 항목";
      if (pctEl) pctEl.textContent = pct + "%";
      if (score) score.innerHTML = pct + "<small>%</small>";

      var label = "준비 시작 전";
      if (pct >= 100) label = "바로 가입할 수 있어요";
      else if (pct >= 86) label = "거의 다 됐어요 — 5분이면 끝";
      else if (pct >= 57) label = "절반 넘었어요. 남은 항목부터";
      else if (pct >= 29) label = "준비 중 — 순서대로 하나씩";
      else if (pct > 0) label = "첫 단계를 시작했어요";
      if (scoreLabel) scoreLabel.textContent = label;

      var first = boxes.filter(function (b) { return !b.checked; })[0];
      if (next) {
        if (first) {
          var item = CHECKS.filter(function (c) { return c.id === first.getAttribute("data-check"); })[0];
          next.innerHTML = "<b>다음 할 일</b>" + item.t + " — " + item.d;
        } else {
          next.innerHTML = "<b>준비 완료</b>48시간 타이머를 켜고, 코드를 넣은 뒤 첫 대화를 시작하세요.";
        }
      }
      if (est) {
        var remains = boxes.length - done.length;
        var mins = 5 + remains * 4;
        est.innerHTML = "<span>예상 남은 시간</span><b>약 " + (remains ? mins + "~" + (mins + 8) + "분" : "0분") + "</b>";
      }
      var obj = {};
      boxes.forEach(function (b) { if (b.checked) obj[b.getAttribute("data-check")] = 1; });
      store.set("museChecklist", JSON.stringify(obj));
    }

    list.addEventListener("change", render);
    render();

    var reset = $("#checkReset");
    if (reset) reset.addEventListener("click", function () {
      $$('input[data-check]', list).forEach(function (b) { b.checked = false; });
      store.del("museChecklist");
      render();
    });
  }

  /* --------------------------------------------------------------- timer */
  var WINDOW_MS = 48 * 60 * 60 * 1000;

  function pad(n) { return String(n).padStart(2, "0"); }

  function initTimer() {
    var card = $("#timerCard");
    if (!card) return;
    var display = $("#timerDisplay");
    var sub = $("#timerSub");
    var bar = $("#timerFill");
    var startBtn = $("#timerStart");
    var nowBtn = $("#timerNow");
    var resetBtn = $("#timerReset");
    var customWrap = $("#timerCustom");
    var input = $("#timerInput");
    var copyBtn = $("#timerCopy");

    var startedAt = null;
    var stored = store.get("museTimerStart");
    if (stored) {
      var t = Number(stored);
      if (isFinite(t) && t > 0) startedAt = t;
    }

    function deadline() { return startedAt ? startedAt + WINDOW_MS : 0; }

    function fmtDate(ms) {
      var d = new Date(ms);
      var days = ["일", "월", "화", "수", "목", "금", "토"];
      return (d.getMonth() + 1) + "월 " + d.getDate() + "일(" + days[d.getDay()] + ") " +
        pad(d.getHours()) + ":" + pad(d.getMinutes());
    }

    function tick() {
      if (!startedAt) {
        display.innerHTML = '48:00:00<span>남음</span>';
        sub.innerHTML = "가입 완료 시각을 넣으면 마감까지 실시간으로 셉니다.";
        bar.style.width = "0%";
        card.classList.remove("is-urgent", "is-over");
        return;
      }
      var left = deadline() - Date.now();
      var elapsed = Date.now() - startedAt;
      var pct = Math.max(0, Math.min(100, (elapsed / WINDOW_MS) * 100));
      bar.style.width = pct + "%";

      if (left <= 0) {
        display.innerHTML = "00:00:00<span>마감</span>";
        sub.innerHTML = "48시간이 지났습니다. 이 계정에는 <b>코드를 더 넣을 수 없습니다.</b>";
        card.classList.add("is-over");
        card.classList.remove("is-urgent");
        return;
      }
      var h = Math.floor(left / 3600000);
      var m = Math.floor((left % 3600000) / 60000);
      var s = Math.floor((left % 60000) / 1000);
      display.innerHTML = pad(h) + ":" + pad(m) + ":" + pad(s) + "<span>남음</span>";
      sub.innerHTML = "마감 <b>" + fmtDate(deadline()) + "</b> · 코드는 계정당 1회만 넣을 수 있습니다.";
      if (h < 6) { card.classList.add("is-urgent"); card.classList.remove("is-over"); }
      else { card.classList.remove("is-urgent", "is-over"); }
    }

    function start(ms) {
      startedAt = ms;
      store.set("museTimerStart", String(ms));
      tick();
    }

    if (nowBtn) nowBtn.addEventListener("click", function () { start(Date.now()); });
    if (startBtn) startBtn.addEventListener("click", function () {
      if (!input || !input.value) {
        if (customWrap) customWrap.hidden = false;
        if (input) { input.focus(); if (input.showPicker) { try { input.showPicker(); } catch (e) {} } }
        return;
      }
      var d = new Date(input.value);
      if (isNaN(d.getTime())) return;
      start(d.getTime());
    });
    if (resetBtn) resetBtn.addEventListener("click", function () {
      startedAt = null;
      store.del("museTimerStart");
      tick();
    });
    if (copyBtn) copyBtn.addEventListener("click", function () {
      copyText("KVKC9K", copyBtn, "복사됨");
    });

    tick();
    setInterval(tick, 1000);
  }

  /* ------------------------------------------------------------ token calc */
  var BONUS = 1000; // 백만 토큰 단위 (10억)
  var POWER_WEEKLY = 500;
  var FREE_WEEKLY_DEFAULT = 100;

  function initCalc() {
    var form = $("#tokenForm");
    if (!form) return;

    var daily = 8;
    var freeWeekly = FREE_WEEKLY_DEFAULT;
    var customDaily = $("#customDaily");
    var customWrap = $("#customDailyWrap");

    function readDaily() {
      var picked = form.querySelector('input[name="profile"]:checked');
      if (!picked) return daily;
      if (picked.value === "custom") {
        var v = Number((customDaily && customDaily.value || "").replace(/[^\d.]/g, ""));
        return isFinite(v) && v > 0 ? v : daily;
      }
      return Number(picked.value);
    }

    function render() {
      daily = readDaily();
      var freeSel = $("#freeWeekly");
      freeWeekly = freeSel ? Number(freeSel.value) : FREE_WEEKLY_DEFAULT;

      var freeDaily = freeWeekly / 7;
      var bonusDays = BONUS / daily;                     // 보너스만 썼을 때
      var extraDays = daily > freeDaily ? BONUS / (daily - freeDaily) : Infinity; // 무료 한도와 함께
      var weeks = extraDays / 7;
      var verdict;
      if (extraDays === Infinity) {
        verdict = "무료 한도(주 " + freeWeekly + "M = 하루 약 " + won(freeDaily) + "M)만으로도 지금 사용량을 감당할 수 있습니다. 10억 보너스는 <b>예비 한도</b>로 남겨 두세요.";
      } else {
        verdict = "보너스 10억 토큰이면 무료 한도를 함께 쓸 때 <b>약 " + (weeks >= 1 ? weeks.toFixed(1) + "주" : extraDays.toFixed(0) + "일") + "</b> 더 사용할 수 있습니다. 주간 한도가 초기화되는 만큼 실제 체감 기간은 조금 더 길어질 수 있습니다.";
      }
      var days = bonusDays;

      var dOut = $("#resDays");
      var wOut = $("#resWeeks");
      var pOut = $("#resPower");
      var vOut = $("#resVerdict");
      var bOut = $("#resBonus");

      if (bOut) bOut.innerHTML = "10<small>억 토큰</small>";
      if (dOut) dOut.innerHTML = won(days) + "<small>일</small>";
      if (wOut) wOut.innerHTML = extraDays === Infinity ? "충분<small>무료 한도 내</small>" : (weeks >= 1 ? weeks.toFixed(1) + "<small>주</small>" : "<1<small>주</small>");
      if (pOut) pOut.innerHTML = "$9.2<small>Power 기준</small>";
      if (vOut) vOut.innerHTML = verdict;

      var perDay = $("#resPerDay");
      if (perDay) perDay.innerHTML = won(daily) + "<small>M / 일</small>";
    }

    form.addEventListener("change", function () {
      var picked = form.querySelector('input[name="profile"]:checked');
      if (customWrap) customWrap.hidden = !(picked && picked.value === "custom");
      render();
    });
    if (customDaily) customDaily.addEventListener("input", render);
    render();
  }

  /* ------------------------------------------------------------- copy util */
  function copyText(text, btn, doneLabel) {
    var original = btn ? btn.textContent : "";
    var done = function () {
      if (!btn) return;
      btn.textContent = doneLabel || "복사됨";
      setTimeout(function () { btn.textContent = original; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallback(); });
    } else { fallback(); }

    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-1000px";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
  }

  function initCopyButtons() {
    $$("[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        copyText(btn.getAttribute("data-copy"), btn, btn.getAttribute("data-copy-label") || "복사됨");
      });
    });
  }

  /* -------------------------------------------------------------- tables */
  /* 표가 실제로 넘칠 때만 '좌우로 넘겨 보세요' 안내를 보여 줍니다. */
  function initTables() {
    var wraps = $$(".table-wrap");
    if (!wraps.length) return;
    function sync() {
      wraps.forEach(function (w) {
        var t = w.querySelector("table");
        if (!t) return;
        w.classList.toggle("is-scrollable", t.getBoundingClientRect().width - w.clientWidth > 4);
      });
    }
    sync();
    setTimeout(sync, 700);
    window.addEventListener("resize", sync, { passive: true });
  }

  /* --------------------------------------------------------------- start */
  function boot() {
    initNav();
    initChecklist();
    initTimer();
    initCalc();
    initCopyButtons();
    initTables();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
