# 01 엄지 줄 — THB

> 상태: **확정**

엄지는 다섯 손가락 중 가장 덜 지치는 손가락이다. 자주 쓰는 수정자(Ctrl · Shift · Cmd)와 Enter · Space · 지우기 · 한/영을
엄지 줄에 모아 새끼손가락과 왼손목 부담을 줄인다(12-21 통증에서 시작 · 12-23 한/영을 자주 써서 다시 배치).
자리 이름은 00-index 「용어」의 **엄지 자리**(손마다 바깥 → 안, 첫째 … 다섯째)를 따른다.

**외울 문장(12-25):** 왼엄지는 띄우기(Space) · 오른엄지는 끝내기 · 지우기(Enter · Backspace · 한/영) · SYMBOL 을 누르면 같은 자리에서 같은 계열의 변형 · 수정자는 바깥 그대로.
**덧붙임(12-25 #10):** 셋째는 겸용 — 톡 치면 글자 바꾸기(왼 원샷 Shift · 오른 한/영), 누르고 있으면 수정자(왼 Cmd · 오른 Ctrl). 바깥 Ctrl · Shift 는 엄지 쉼 자리(넷째)에서 손을 떼야 닿아서(대장 「키보드에서 손을 떼고 가야 해」), 손 닿는 셋째에 겸하게 했다.
12-21 이후 키맵 커밋이 22번이었고 SYMBOL 짝에 규칙이 없어 낱낱이 외워야 했다 — 대장 「배열이 머리에 안 남아 자판을 계속 보게 되고 한 번 치는 데 평균 2초 이상」 · 「불편한 채로 동결하면 잘못된 배열에 익숙해진다」(동결 거부). 규칙은 Miryoku 의 「역할로 손을 나눈다」에서 빌렸다.

근거 문서:
- 12-21 home-lab `notes/conversations/sofle-usage-thumb-1221.html` 3절(엄지 줄 재설계 · 커밋 표)
- 12-22 home-lab `notes/conversations/sofle-symbol-system-drawing-1222.html`(SYMBOL · SYSTEM 들어가는 길)
- 12-23 home-lab 세션 `45e5aac9` — 대장 「한/영 전환이 많으니 delete 키와 바꾸자 · 왼쪽 cmd 키를 shift 키와 교체」 →
  「shift 를 양쪽 모두 바깥쪽으로」 → 「오른 엄지 bspc 와 ctrl 바꾸어 양 엄지 일치」 → 「양손 모두 shift 와 ctl 바꾸자 ·
  오른쪽 한/영과 bspc 바꾸자」(최종) · 「sofle 잘 동작 해」
- 12-24 home-lab 세션 — 대장 「오른손 bspc 와 왼손 enter 키를 바꾸자」 · Delete 는 오른엄지 다섯째에 남기는 계획(A안) 승인 · 이슈 #8
- 12-25 claude-hub 세션 — 대장이 엄지 줄 개편안(외울 문장 · 맞바꿈 한 번 · SYMBOL 짝 · 원샷 Shift)을 승인해 home-lab 으로 보냄 · home-lab 세션 계획 「진행」 · 이슈 #9. 대장 「한국어 쌍자음 칠 때 Shift 가 힘들다」(ㅃㅉㄸㄲㅆ 가 모두 왼손 윗줄 Q ~ T)
- 12-25 home-lab 세션 — 대장 「shift, ctl 이 엄지가 가기 힘든 위치야 · 갈려면 키보드에서 손을 떼고 가야 해」 · 「ctl 도 많이 사용해 필요해」 → 셋째 겸용 계획 「진행」 · 이슈 #10
- ZMK v0.3.0 `app/src/behaviors/behavior_sticky_key.c` · `app/dts/behaviors/sticky_key.dtsi` — 원샷 Shift(`&sk`)의 동작과 기본값

## 기본 레이어(QWERTY) — 왼엄지

- **THB-01 [대장결정 2026-12-23] 왼엄지 첫째(맨 바깥)는 Ctrl 이다.**
- **THB-02 [대장결정 2026-12-23] 왼엄지 둘째는 Shift 다.**
- **THB-03 [기각 2026-12-25] 왼엄지 셋째는 Cmd 다.** → THB-35 ~ THB-38 로 바뀜(톡 원샷 Shift · 누름 Cmd 겸용 · #10).
- **THB-35 [대장결정 2026-12-25] 왼엄지 셋째를 짧게 누르면 원샷 Shift(LSHFT)다.** 원샷 설정은 둘째와 같다(THB-31 ~ 33).
- **THB-36 [대장결정 2026-12-25] 왼엄지 셋째를 길게 누르면 Cmd(LGUI)다.**
- **THB-37 [대장결정 2026-12-25] 왼엄지 셋째의 짧게와 길게를 가르는 시간은 200ms 다.** 한/영 키(THB-15)와 같은 값. 정확히 200ms 일 때 어느 쪽인지는 ZMK hold-tap 이 정한다.
- **THB-38 [대장결정 2026-12-25] 왼엄지 셋째를 누른 채 다른 키를 눌렀다 떼면, 200ms 전이라도 길게(Cmd)다(ZMK `balanced`).** 빠른 Cmd+C 가 Shift+C 로 새지 않게. 대가: 셋째를 톡 치고 떼기 전에 겹쳐 누른 글자를 먼저 떼면 Cmd+글자로 판정된다.
- **THB-04 [기각 2026-12-24] 왼엄지 넷째(엄지 쉼 자리)는 Enter 다.** → THB-23 으로 바뀜(Backspace 와 자리 바꿈 · #8). 12-21 에 맨 안쪽까지 뻗지 않게 한 자리 물렸던 자리다(왼손목 통증 · 커밋 648594c).
- **THB-05 [대장결정 2026-12-21] 왼엄지 다섯째(맨 안쪽)는 누르는 동안 SYMBOL 레이어를 켠다.**
- **THB-23 [기각 2026-12-25] 왼엄지 넷째(엄지 쉼 자리)는 Backspace(뒤로 지우기)다.** → THB-26 · THB-27 로 바뀜(오른엄지 넷째 Space 와 자리 바꿈 · #9).
- **THB-26 [대장결정 2026-12-25] 왼엄지 넷째(엄지 쉼 자리)는 Space 다.** 왼엄지는 띄우기 — 오른엄지 넷째의 Backspace 와 자리를 바꿨다(#9).

## 기본 레이어(QWERTY) — 오른엄지

- **THB-06 [대장결정 2026-12-23] 오른엄지 첫째(맨 바깥)는 Ctrl 이다.**
- **THB-07 [대장결정 2026-12-23] 오른엄지 둘째는 Shift 다.**
- **THB-08 [대장결정 2026-12-23] 오른엄지 셋째는 한/영 키다.**
- **THB-09 [기각 2026-12-25] 오른엄지 넷째는 Space 다.** → THB-26 · THB-27 로 바뀜(왼엄지 넷째 Backspace 와 자리 바꿈 · #9).
- **THB-27 [대장결정 2026-12-25] 오른엄지 넷째는 Backspace(뒤로 지우기)다.** 오른엄지는 끝내기 · 지우기. 조이스틱 바로 옆(다섯째)이 아니라 한 칸 바깥이다(#9).
- **THB-10 [기각 2026-12-24] 오른엄지 다섯째(조이스틱 바로 옆)는 Backspace(뒤로 지우기)다.** → THB-24 · THB-23 으로 바뀜(Enter 와 자리 바꿈 · #8). 12-25 Backspace 는 오른엄지 넷째로(THB-27).
- **THB-24 [대장결정 2026-12-24] 오른엄지 다섯째(조이스틱 바로 옆)는 Enter 다.** 왼엄지 넷째의 Backspace 와 자리를 바꿨다(#8).
- **THB-11 [대장결정 2026-12-23] 양손 첫째 · 둘째는 같은 키다(왼엄지 첫째 = 오른엄지 첫째, 왼엄지 둘째 = 오른엄지 둘째).** 한쪽만 바꾸면 어긋난다.

## 원샷 Shift — 양손 엄지 둘째

쌍자음(ㄲ · ㄸ · ㅃ · ㅆ · ㅉ)은 왼손 윗줄 Q ~ T 라 Shift 를 누른 채 치기가 힘들다. Shift 를 톡 치고 떼면 다음 한 키에만 Shift 가 걸리게 한다(ㄲ = Shift 톡 → R).
Shift 를 누른 채 다른 키를 누르면 떼기 전까지 평범한 Shift 다(Shift+화살표 · Cmd+Shift 조합) — ZMK `&sk` 의 기본 동작이라 설정이 없다(`behavior_sticky_key.c` `on_sticky_key_binding_released` 「Another key was pressed while the sticky key was pressed. Act like a normal key.」).
걸린 원샷을 Esc 로 취소하는 기능은 ZMK v0.3.0 에 없다 — Esc 를 누르면 원샷이 Esc 에 걸려 Shift+Esc 가 나간다(같은 파일 · 키 이름을 가리지 않고 다음 키에 건다). 그냥 두면 THB-32 시간 뒤 저절로 풀린다. Shift 를 다시 톡 쳐도 풀리지 않고 새로 걸린다(`on_sticky_key_binding_pressed` 「release it first」 뒤 다시 저장).

- **THB-30 [대장결정 2026-12-25] 양손 엄지 둘째의 Shift 는 원샷(`&sk`)이다.** 왼엄지는 LSHFT · 오른엄지는 RSHFT 그대로 보낸다(보내는 키는 바꾸지 않음).
- **THB-31 [대장결정 2026-12-25] 원샷 Shift 는 다음에 누른 키 하나에만 걸린다 — 그 키를 떼기 전에 겹쳐 누른 다음 키에는 걸리지 않는다(`quick-release`).** 「다음 한 글자에만」을 지키려는 설정이다. 없으면 빨리 굴려 친 두 글자(예: T 를 떼기 전 H)가 둘 다 Shift 로 나간다(`behavior_sticky_key.c` — 원샷은 걸린 키를 뗄 때 풀림).
- **THB-32 [문서확인] 원샷 Shift 를 톡 친 뒤 1000ms 안에 다른 키를 누르지 않으면 저절로 풀린다(`release-after-ms`).** ZMK 기본값(`sticky_key.dtsi`)을 키맵에 그대로 적는다. 정확히 1000ms 일 때 어느 쪽인지는 ZMK 가 정한다 — 이 규칙은 값만 정한다.
- **THB-33 [대장결정 2026-12-25] 원샷 Shift 가 걸린 채 다른 수정자(Ctrl · Cmd · Option · Shift)를 눌러도 원샷은 풀리지 않고 다음 글자 키에 함께 걸린다(`ignore-modifiers`).** Cmd+Shift 조합을 지키려는 것(대장 「Cmd+Shift 조합 유지」). ZMK 기본값과 같지만 키맵에 적어 둔다.

## 한/영 키

- **THB-12 [대장결정 2026-12-21] 한/영 키를 짧게 누르면 F18 을 보낸다(맥 Karabiner · imac27 GNOME 이 F18 을 한/영 전환으로 받는다).**
- **THB-13 [기각 2026-12-25] 한/영 키를 길게 누르면 Cmd 다(왼손 부담 나누기 · 커밋 4b4d02e).** → THB-34 로 바뀜(Cmd 는 왼엄지 셋째 길게로 · #10).
- **THB-14 [기각 2026-12-25] 길게 누를 때 Cmd 는 왼쪽 Cmd(LGUI)로 보낸다.** 오른쪽 Cmd(RGUI)로 보내면 mbp15 Karabiner 프로필 전체 규칙 「right_command → f18」이 다시 한/영으로 바꾼다. 출처: `sofle-usage-thumb-1221.html` 3절 4b4d02e 줄. → 한/영 키가 Cmd 를 보내지 않게 되어(THB-34) 쓸 데가 없어짐 · 왼엄지 셋째 길게도 LGUI(THB-36).
- **THB-34 [대장결정 2026-12-25] 한/영 키를 길게 누르면 Ctrl 이다.** Ctrl 단축키는 0.2초 누르고 있다가 친다(THB-15 · 16 그대로).
- **THB-39 [대장결정 2026-12-25] 길게 누를 때 Ctrl 은 왼쪽 Ctrl(LCTRL)로 보낸다.** 엄지 첫째 Ctrl 과 같은 코드 — 기기 쪽 설정(Karabiner 등)을 새로 볼 일이 없게.
- **THB-15 [대장결정 2026-12-24] 짧게와 길게를 가르는 시간은 200ms 다.** 정확히 200ms 일 때 어느 쪽인지는 ZMK hold-tap 이 정한다 — 이 규칙은 값만 정한다.
- **THB-16 [대장결정 2026-12-24] 한/영 키를 누른 채 다른 키를 눌러도, 200ms 안에 한/영 키를 떼면 한/영(탭)이다(ZMK `tap-preferred`).** 한/영 직후 빠른 타자가 Cmd+글자로 새지 않게 하려는 것.

## SYMBOL 을 누른 채 오른엄지

SYMBOL 을 누르면 **같은 자리에서 같은 계열의 변형**이 나온다(12-25 · #9): Backspace 자리 → Delete(지우기의 변형) · Enter 자리 → Shift+Enter(줄 바꾸기의 변형) · 한/영 자리 → WIN 레이어 · Ctrl 자리 → SYSTEM 레이어 · Shift 자리 → Shift 그대로.
12-24 의 「Delete 만 Backspace 를 따라가지 않는다」 예외(THB-25)는 Backspace 가 오른엄지로 돌아와 사라졌다. Option 은 SYMBOL 짝에서 빠지고 오른쪽 새끼 맨 아래 바깥(LALT · KEY 장)에만 남는다. SYMBOL 을 누른 채 Space 는 칠 수 없다(둘 다 왼엄지).

- **THB-17 [기각 2026-12-24] SYMBOL 을 누른 채 Backspace 자리를 누르면 Delete(앞으로 지우기)다(커밋 9c7808c).** → THB-25 로 바뀜(Backspace 가 왼엄지로 가도 Delete 는 오른엄지에 남음 · #8).
- **THB-18 [기각 2026-12-25] SYMBOL 을 누른 채 Space 자리를 누르면 Option(Alt)이다(커밋 2fc6096 표).** → THB-28 로 바뀜(그 자리는 이제 Backspace · #9).
- **THB-19 [대장결정 2026-12-21] SYMBOL 을 누른 채 한/영 자리를 누르는 동안 WIN 레이어가 켜진다(커밋 2fc6096 표 「바깥 둘째 → WIN 레이어」 · 12-23 한/영 자리를 따라 셋째로).**
- **THB-20 [대장결정 2026-12-21] SYMBOL 을 누른 채 오른엄지 Ctrl 자리를 누르는 동안 SYSTEM 레이어가 켜진다(`sofle-symbol-system-drawing-1222.html` 「SYSTEM — SYMBOL 을 누른 채 오른엄지 맨 바깥 키」 · 12-23 Ctrl 을 따라 다시 맨 바깥).**
- **THB-21 [대장결정 2026-12-24] SYMBOL 을 누른 채 오른엄지 Shift 자리는 Shift 그대로다(SYMBOL 레이어에서 투명).**
- **THB-22 [대장결정 2026-12-24] SYMBOL 을 누른 채 왼엄지 첫째 ~ 넷째(Ctrl · Shift · 원샷 Shift/Cmd · Space)는 기본 키 그대로다(SYMBOL 레이어에서 투명).** 넷째는 12-24 #8 에서 Enter → Backspace, 12-25 #9 에서 Backspace → Space, 셋째는 12-25 #10 에서 Cmd → 겸용(투명은 그대로).
- **THB-25 [기각 2026-12-25] SYMBOL 을 누른 채 오른엄지 다섯째(조이스틱 바로 옆)를 누르면 Delete(앞으로 지우기)다.** → THB-28 · THB-29 로 바뀜(Delete 는 Backspace 자리로 · #9).
- **THB-28 [대장결정 2026-12-25] SYMBOL 을 누른 채 오른엄지 넷째(Backspace 자리)를 누르면 Delete(앞으로 지우기)다.** Backspace 와 Delete 가 같은 자리다(#9).
- **THB-29 [대장결정 2026-12-25] SYMBOL 을 누른 채 오른엄지 다섯째(Enter 자리)를 누르면 Shift+Enter(보내지 않고 줄만 바꾸기)다.** (#9)

## 이 장에서 다루지 않는 것

- 조이스틱 누름(Enter) · 왼쪽 롤러 누름(음소거) — 엄지 줄 배열에 함께 있지만 엄지 키가 아니다 → `KEY` 장.
- SYSTEM · WIN 레이어 안의 키 — `SYS` · `LYR` 장.
- 키를 실제로 눌렀을 때 맥 · imac27 이 받는 결과(한/영 전환 등) — 기기 쪽 설정이다. 이 장은 키보드가 보내는 것만 정한다.

## 시나리오 (`features/thumb.feature`)

<!-- 시나리오 목록: 기계가 만든다 — 손으로 고치지 말고 `uv run python -m tools.spectrace` -->

- **THB-01** 왼엄지 첫째(맨 바깥)는 Ctrl 이다.
  - `THB-01-성공-1` 왼엄지 맨 바깥은 Ctrl
- **THB-02** 왼엄지 둘째는 Shift 다.
  - `THB-02-성공-1` 왼엄지 둘째는 Shift
- **THB-03** 왼엄지 셋째는 Cmd 다.
- **THB-35** 왼엄지 셋째를 짧게 누르면 원샷 Shift(LSHFT)다.
  - `THB-35-성공-1` 왼엄지 셋째를 짧게 누르면 원샷 Shift
  - `THB-35-실패-1` 왼엄지 셋째를 길게 누르면 Shift 가 나가지 않는다
- **THB-36** 왼엄지 셋째를 길게 누르면 Cmd(LGUI)다.
  - `THB-36-성공-1` 왼엄지 셋째를 길게 누르면 Cmd
  - `THB-36-실패-1` 왼엄지 셋째를 짧게 누르면 Cmd 가 나가지 않는다
- **THB-37** 왼엄지 셋째의 짧게와 길게를 가르는 시간은 200ms 다.
  - `THB-37-성공-1` 왼엄지 셋째의 짧게와 길게를 가르는 시간은 200ms
- **THB-38** 왼엄지 셋째를 누른 채 다른 키를 눌렀다 떼면, 200ms 전이라도 길게(Cmd)다(ZMK `balanced`).
  - `THB-38-성공-1` 왼엄지 셋째는 누른 채 다른 키를 눌렀다 떼면 길게로 친다
- **THB-04** 왼엄지 넷째(엄지 쉼 자리)는 Enter 다.
- **THB-05** 왼엄지 다섯째(맨 안쪽)는 누르는 동안 SYMBOL 레이어를 켠다.
  - `THB-05-성공-1` 왼엄지 맨 안쪽은 누르는 동안 SYMBOL 레이어를 켠다
  - `THB-05-실패-1` 왼엄지 맨 안쪽을 떼면 SYMBOL 레이어가 남지 않는다
- **THB-23** 왼엄지 넷째(엄지 쉼 자리)는 Backspace(뒤로 지우기)다.
- **THB-26** 왼엄지 넷째(엄지 쉼 자리)는 Space 다.
  - `THB-26-성공-1` 왼엄지 넷째(엄지 쉼 자리)는 Space
  - `THB-26-실패-1` 왼엄지 넷째는 지우기(Backspace)가 아니다
- **THB-06** 오른엄지 첫째(맨 바깥)는 Ctrl 이다.
  - `THB-06-성공-1` 오른엄지 맨 바깥은 Ctrl
- **THB-07** 오른엄지 둘째는 Shift 다.
  - `THB-07-성공-1` 오른엄지 둘째는 Shift
- **THB-08** 오른엄지 셋째는 한/영 키다.
  - `THB-08-성공-1` 오른엄지 셋째는 한/영 키
- **THB-09** 오른엄지 넷째는 Space 다.
- **THB-27** 오른엄지 넷째는 Backspace(뒤로 지우기)다.
  - `THB-27-성공-1` 오른엄지 넷째는 Backspace
  - `THB-27-실패-1` 오른엄지 넷째는 앞으로 지우기(Delete)가 아니다
- **THB-10** 오른엄지 다섯째(조이스틱 바로 옆)는 Backspace(뒤로 지우기)다.
- **THB-24** 오른엄지 다섯째(조이스틱 바로 옆)는 Enter 다.
  - `THB-24-성공-1` 오른엄지 맨 안쪽은 Enter
- **THB-11** 양손 첫째 · 둘째는 같은 키다(왼엄지 첫째 = 오른엄지 첫째, 왼엄지 둘째 = 오른엄지 둘째).
  - `THB-11-성공-1` 양손 같은 자리는 같은 키
- **THB-30** 양손 엄지 둘째의 Shift 는 원샷(`&sk`)이다.
  - `THB-30-성공-1` 양손 엄지 둘째는 원샷 Shift
  - `THB-30-실패-1` 원샷이 아닌 엄지 키는 원샷으로 걸리지 않는다
- **THB-31** 원샷 Shift 는 다음에 누른 키 하나에만 걸린다 — 그 키를 떼기 전에 겹쳐 누른 다음 키에는 걸리지 않는다(`quick-release`).
  - `THB-31-성공-1` 원샷 Shift 는 다음 키 하나를 누르자마자 풀린다
- **THB-32** 원샷 Shift 를 톡 친 뒤 1000ms 안에 다른 키를 누르지 않으면 저절로 풀린다(`release-after-ms`).
  - `THB-32-성공-1` 원샷 Shift 가 저절로 풀리는 시간은 1000ms
- **THB-33** 원샷 Shift 가 걸린 채 다른 수정자(Ctrl · Cmd · Option · Shift)를 눌러도 원샷은 풀리지 않고 다음 글자 키에 함께 걸린다(`ignore-modifiers`).
  - `THB-33-성공-1` 원샷 Shift 는 다른 수정자를 눌러도 풀리지 않는다
- **THB-12** 한/영 키를 짧게 누르면 F18 을 보낸다(맥 Karabiner · imac27 GNOME 이 F18 을 한/영 전환으로 받는다).
  - `THB-12-성공-1` 한/영 키를 짧게 누르면 F18
  - `THB-12-실패-1` 한/영 키를 길게 누르면 F18 이 나가지 않는다
- **THB-13** 한/영 키를 길게 누르면 Cmd 다(왼손 부담 나누기 · 커밋 4b4d02e).
- **THB-14** 길게 누를 때 Cmd 는 왼쪽 Cmd(LGUI)로 보낸다.
- **THB-34** 한/영 키를 길게 누르면 Ctrl 이다.
  - `THB-34-성공-1` 한/영 키를 길게 누르면 Ctrl
  - `THB-34-실패-1` 한/영 키를 짧게 누르면 Ctrl 이 나가지 않는다
- **THB-39** 길게 누를 때 Ctrl 은 왼쪽 Ctrl(LCTRL)로 보낸다.
  - `THB-39-성공-1` 한/영 키를 길게 누를 때 Ctrl 은 왼쪽 Ctrl
  - `THB-39-실패-1` 한/영 키를 길게 눌러도 오른쪽 Ctrl 은 나가지 않는다
- **THB-15** 짧게와 길게를 가르는 시간은 200ms 다.
  - `THB-15-성공-1` 짧게와 길게를 가르는 시간은 200ms
- **THB-16** 한/영 키를 누른 채 다른 키를 눌러도, 200ms 안에 한/영 키를 떼면 한/영(탭)이다(ZMK `tap-preferred`).
  - `THB-16-성공-1` 한/영 키는 다른 키와 겹쳐도 시간 안에 떼면 짧게로 친다
- **THB-17** SYMBOL 을 누른 채 Backspace 자리를 누르면 Delete(앞으로 지우기)다(커밋 9c7808c).
- **THB-18** SYMBOL 을 누른 채 Space 자리를 누르면 Option(Alt)이다(커밋 2fc6096 표).
- **THB-19** SYMBOL 을 누른 채 한/영 자리를 누르는 동안 WIN 레이어가 켜진다(커밋 2fc6096 표 「바깥 둘째 → WIN 레이어」 · 12-23 한/영 자리를 따라 셋째로).
  - `THB-19-성공-1` SYMBOL 을 누른 채 한/영 자리는 누르는 동안 WIN 레이어
  - `THB-19-실패-1` SYMBOL 없이 한/영 자리는 WIN 레이어를 켜지 않는다
- **THB-20** SYMBOL 을 누른 채 오른엄지 Ctrl 자리를 누르는 동안 SYSTEM 레이어가 켜진다(`sofle-symbol-system-drawing-1222.html` 「SYSTEM — SYMBOL 을 누른 채 오른엄지 맨 바깥 키」 · 12-23 Ctrl 을 따라 다시 맨 바깥).
  - `THB-20-성공-1` SYMBOL 을 누른 채 오른엄지 Ctrl 자리는 누르는 동안 SYSTEM 레이어
  - `THB-20-실패-1` SYMBOL 없이 오른엄지 Ctrl 자리는 SYSTEM 레이어를 켜지 않는다
- **THB-21** SYMBOL 을 누른 채 오른엄지 Shift 자리는 Shift 그대로다(SYMBOL 레이어에서 투명).
  - `THB-21-성공-1` SYMBOL 을 누른 채 오른엄지 Shift 자리는 Shift 그대로
- **THB-22** SYMBOL 을 누른 채 왼엄지 첫째 ~ 넷째(Ctrl · Shift · 원샷 Shift/Cmd · Space)는 기본 키 그대로다(SYMBOL 레이어에서 투명).
  - `THB-22-성공-1` SYMBOL 을 누른 채 왼엄지 첫째 ~ 넷째는 기본 키 그대로
  - `THB-22-성공-2` SYMBOL 을 누른 채 왼엄지 셋째(원샷 Shift/Cmd 겸용)도 기본 키 그대로
- **THB-25** SYMBOL 을 누른 채 오른엄지 다섯째(조이스틱 바로 옆)를 누르면 Delete(앞으로 지우기)다.
- **THB-28** SYMBOL 을 누른 채 오른엄지 넷째(Backspace 자리)를 누르면 Delete(앞으로 지우기)다.
  - `THB-28-성공-1` SYMBOL 을 누른 채 Backspace 자리는 Delete
  - `THB-28-실패-1` SYMBOL 없이 Backspace 자리는 Delete 가 아니다
- **THB-29** SYMBOL 을 누른 채 오른엄지 다섯째(Enter 자리)를 누르면 Shift+Enter(보내지 않고 줄만 바꾸기)다.
  - `THB-29-성공-1` SYMBOL 을 누른 채 Enter 자리는 Shift+Enter
  - `THB-29-실패-1` SYMBOL 없이 Enter 자리는 Shift+Enter 가 아니다

<!-- /시나리오 목록 -->
