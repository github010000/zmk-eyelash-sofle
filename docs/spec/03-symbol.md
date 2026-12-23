# 03 SYMBOL 레이어 — SYM

> 상태: **초안**

SYMBOL(왼엄지 맨 안쪽을 누르는 동안 · THB-05)은 타자 칠 때 손을 떼지 않고 쓰는 도구 — 방향 · 페이지 이동 · 마우스 · 기호 · 슬롯 전환이다.
자리는 `KEY` 장처럼 QWERTY 글자로 부른다. 엄지 줄(오른엄지 Delete · Option · WIN · SYSTEM, 왼엄지 투명)은 `THB` 장이 정한다.

근거 문서:
- 07-02 · 07-12 claude-hub `memory/life/reference_eyelash_sofle.md` — vim HJKL · Home/End · 마우스(조이스틱 · W/E/R) · CapsLock · D/F 축소/확대
- 12-21 home-lab `notes/conversations/sofle-usage-thumb-1221.html` 3절 — 슬롯 Z/X/C · 단어 이동 N/M(커밋 2fc6096 표)
- 12-21 home-lab `notes/conversations/sofle-imac27-reading-1221.html` — 슬롯 2 = mbp13 · 롤러 밝기(커밋 01b7f82)
- 12-22 home-lab `notes/conversations/sofle-symbol-system-drawing-1222.html` 「SYMBOL」 — 지금 배치 설명(고른 기록 아님)

## 방향 · 페이지

- **SYM-01 [대장결정 2026-07-02] SYMBOL 을 누른 채 H J K L 은 ← ↓ ↑ → 다.** vim 방향감.
- **SYM-02 [대장결정 2026-07-02] SYMBOL 을 누른 채 Y U I O 는 Home · PgDn · PgUp · End 다.**
- **SYM-03 [대장결정 2026-12-21] SYMBOL 을 누른 채 N · M 은 단어 단위 ← · → (Option + ← / →)다.** 세 키 조합을 두 키로(커밋 2fc6096).

## 마우스

- **SYM-04 [대장결정 2026-07-02] SYMBOL 을 누른 채 조이스틱을 기울이면 마우스 커서가 그 방향으로 움직인다.** 속도 · 가속은 `CFG` 장.
- **SYM-05 [대장결정 2026-07-02] SYMBOL 을 누른 채 W · E · R 은 마우스 왼 · 가운데 · 오른 클릭이다.**
- **SYM-06 [결정필요] SYMBOL 을 누른 채 T · G 는 마우스 뒤로 · 앞으로 버튼(MB4 · MB5)이다.** 고른 기록 없음(2024-12 원저자 키맵부터).
- **SYM-07 [결정필요] SYMBOL 을 누른 채 조이스틱을 누르면 마우스 왼 클릭이다.** 고른 기록 없음(원저자 키맵부터).

## 화면 · 슬롯

- **SYM-08 [대장결정 2026-07-12] SYMBOL 을 누른 채 D · F 는 화면 축소 · 확대(Cmd + − · Cmd + =)다.** 롤러에 걸었다가 수식키가 눌린 채 남는 사고로 키로 옮겼다(KEY-16).
- **SYM-09 [대장결정 2026-12-21] SYMBOL 을 누른 채 Z · X · C 는 블루투스 슬롯 0 · 1 · 2(mbp15 · imac27 · mbp13)로 바꾼다.** 커밋 2fc6096 · 슬롯 2 는 12-21 밤 윈도우 → mbp13.
- **SYM-10 [대장결정 2026-12-21] X · C 로 바꿀 때는 mbp15(슬롯 0) 연결을 끊는다.** 끊지 않으면 mbp15 Karabiner 가 내장 키보드를 계속 막는다(커밋 40c54b1). 끊는 동작 자체는 `CFG` 장.
- **SYM-11 [대장결정 2026-12-21] SYMBOL 을 누른 채 롤러를 돌리면 화면 밝기다 — F15 밝게 · F14 어둡게.** 맥은 F14/F15 를 밝기로, imac27 은 GNOME 단축키로 받는다(커밋 01b7f82).

## 기호 · 기능키 — 고른 기록을 찾지 못한 것

- **SYM-12 [결정필요] SYMBOL 을 누른 채 숫자 1 ~ 0 은 F1 ~ F10, 1 왼쪽(Esc 자리)은 F12 다.**
- **SYM-13 [결정필요] SYMBOL 을 누른 채 Q 는 ` , A 는 ~ 다.** 2025-12-25 Workman 커밋부터.
- **SYM-14 [결정필요] SYMBOL 을 누른 채 오른새끼 네 자리 P · P 오른쪽 · ; · ' 는 - · = · [ · ] 다.** SYSTEM 의 같은 자리는 Shift 누른 글자(_ + { })다(`SYS` 장).
- **SYM-15 [결정필요] SYMBOL 을 누른 채 , . / 는 Insert · F11 · F12 다.**
- **SYM-16 [결정필요] SYMBOL 을 누른 채 A 왼쪽은 CapsLock 이다.** 07-02 「CapsLock 은 layer1 같은 물리키」 — 그때 A 왼쪽은 Ctrl 이었고 12-21 Tab 으로 바뀌었다(KEY-08). 같은 자리 SYMBOL 은 「그대로」(12-21 노트).
- **SYM-17 [결정필요] SYMBOL 을 누른 채 V · B 는 RGB 조명 효과 뒤로 · 속도 올리기다.** 12-21 「RGB 조명 키는 SYSTEM 오른손 윗줄로 옮겼다」 — 이 둘은 SYSTEM 에 없어 SYMBOL 에만 남았다(07-04 커밋부터).
- **SYM-18 [결정필요] SYMBOL 을 누른 채 롤러를 누르면 음소거다.** 기본 레이어와 같다(KEY-14).
- **SYM-19 [결정필요] SYMBOL 이 따로 정하지 않은 자리 — Q 왼쪽 · Z 왼쪽 · / 오른쪽 · 0 오른쪽 · S — 는 기본 키 그대로다(투명).** S 는 SYMBOL 위에서도 글자 S 가 나간다.

## 이 장에서 다루지 않는 것

- SYMBOL 위 엄지 줄 — `THB` 장(THB-17 ~ THB-22).
- 커서 속도 · 가속, 슬롯을 바꿀 때 연결을 끊는 동작의 내용 — `CFG` 장.
