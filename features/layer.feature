# 명세: docs/spec/05-layer.md
# 키맵 시험 — 자리는 실물 위치(QWERTY 글자 기준)로 부르고, 켜진 레이어에서 그 칸을 찾는다.
# WIN 은 SYMBOL 위에서만 켜진다(THB-19) — 투명 칸은 SYMBOL, 그다음 기본 레이어로 내려간다.
# NAV 는 기본 레이어 위에서 켜진다(KEY-09).
# 키 이름: 윈도우의 Win 키는 ZMK 에서 맥 Cmd 와 같은 키 코드(GUI)다 — 시험은 「Cmd」로 적는다.
Feature: WIN · NAV 레이어 — 윈도우 단축키 · 탭 이동 · 가로 스크롤 · 조이스틱 스크롤 · 음악 · 볼륨

  # ── WIN — 윈도우 단축키 ──

  @LYR-01-성공-1
  Scenario Outline: W · E · R · T · G 는 윈도우 가상 데스크톱
    Given WIN 을 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키           |
      | W    | Cmd+Tab      |
      | E    | Ctrl+Cmd+←   |
      | R    | Ctrl+Cmd+→   |
      | T    | Ctrl+Cmd+D   |
      | G    | Ctrl+Cmd+F4  |

  # @LYR-01-경계 없음: 자리마다 조합 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @LYR-01-실패 없음: WIN 을 안 누른 쪽은 SYM · KEY 장이 본다

  @LYR-02-성공-1
  Scenario Outline: Q 는 창 닫기, A 는 앱 전환
    Given WIN 을 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키         |
      | Q    | Option+F4  |
      | A    | Option+Tab |

  # @LYR-02-경계 없음: 자리마다 조합 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @LYR-02-실패 없음: WIN 을 안 누른 쪽은 SYM · KEY 장이 본다

  @LYR-03-성공-1
  Scenario: S 는 화면 영역 캡처(imac27 GNOME 캡처 키)
    Given WIN 을 누르고 있다
    When "S" 자리를 누른다
    Then "Cmd+Shift+S" 가 나간다

  # @LYR-03-경계 없음: 자리 하나에 조합 하나 — 숫자나 상태로 갈리지 않는다
  # @LYR-03-실패 없음: WIN 을 안 누른 S 는 SYM-19 가 본다(글자 S)

  @LYR-04-성공-1
  Scenario Outline: D 는 바탕화면 보기, F 는 탐색기
    Given WIN 을 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키    |
      | D    | Cmd+D |
      | F    | Cmd+E |

  # @LYR-04-경계 없음: 자리마다 조합 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @LYR-04-실패 없음: WIN 을 안 누른 쪽은 SYM 장(D · F 축소 · 확대)이 본다

  @LYR-05-성공-1
  Scenario Outline: Z 는 화면 잠금, V 는 클립보드 기록
    Given WIN 을 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키    |
      | Z    | Cmd+L |
      | V    | Cmd+V |

  # @LYR-05-경계 없음: 자리마다 조합 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @LYR-05-실패 없음: WIN 을 안 누른 쪽은 SYM 장이 본다

  @LYR-06-성공-1
  Scenario Outline: H · L 은 이전 탭 · 다음 탭
    Given WIN 을 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키        |
      | H    | Ctrl+PgUp |
      | L    | Ctrl+PgDn |

  @LYR-06-실패-1
  Scenario: WIN 롤러는 탭을 넘기지 않는다(07-12 수식키가 눌린 채 남은 사고 — 키로 옮김)
    Given WIN 을 누르고 있다
    When 롤러를 돌린다
    Then 키는 하나도 나가지 않는다

  # @LYR-06-경계 없음: 자리마다 조합 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다

  @LYR-07-성공-1
  Scenario: WIN 을 누른 채 롤러를 아래로 굴리면 오른쪽, 위로 굴리면 왼쪽으로 스크롤
    Given WIN 을 누르고 있다
    When 롤러를 돌린다
    Then 아래로 굴리면 "오른쪽", 위로 굴리면 "왼쪽" 스크롤이 나간다

  # @LYR-07-경계 없음: 두 방향에 동작 하나씩 — 숫자나 상태로 갈리지 않는다(한 칸 양은 CFG-09)
  # @LYR-07-실패 없음: 수식키를 걸지 않는 것은 LYR-06-실패-1 · KEY-16 이 본다

  @LYR-08-성공-1
  Scenario: WIN 이 정한 자리 말고는 모두 SYMBOL 위 동작 그대로
    Given WIN 을 누르고 있다
    When "Q · W · E · R · T · A · S · D · F · G · H · L · Z · V" 말고 모든 자리를 누른다
    Then 모두 SYMBOL 위 동작이 그대로 나간다

  # @LYR-08-경계 없음: 자리마다 투명인가 아닌가 — 숫자나 상태로 갈리지 않는다
  # @LYR-08-실패 없음: WIN 이 정한 자리는 LYR-01 ~ 06 의 성공 사례가 본다

  # ── NAV — 조이스틱 스크롤 · 음악 ──

  @LYR-09-성공-1
  Scenario Outline: NAV 를 누른 채 조이스틱을 기울이면 그 방향으로 스크롤
    Given NAV 를 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<방향>" 스크롤이 나간다

    Examples:
      | 자리            | 방향   |
      | 조이스틱 위     | 위     |
      | 조이스틱 아래   | 아래   |
      | 조이스틱 왼쪽   | 왼쪽   |
      | 조이스틱 오른쪽 | 오른쪽 |

  # @LYR-09-경계 없음: 조이스틱은 방향마다 켜짐/꺼짐 스위치라 기울인 정도가 없다(속도는 CFG-10)
  # @LYR-09-실패 없음: NAV 를 안 누른 조이스틱(방향키 · 커서)은 KEY · SYM 장이 본다

  @LYR-10-성공-1
  Scenario: NAV 를 누른 채 조이스틱을 누르면 재생 / 정지
    Given NAV 를 누르고 있다
    When "조이스틱 누름" 자리를 누른다
    Then "재생/정지" 가 나간다

  # @LYR-10-경계 없음: 자리 하나에 동작 하나 — 숫자나 상태로 갈리지 않는다
  # @LYR-10-실패 없음: NAV 를 안 누른 조이스틱 누름(Enter)은 KEY 장이 본다

  @LYR-11-성공-1
  Scenario Outline: NAV 를 누른 채 D · F 는 이전 곡 · 다음 곡
    Given NAV 를 누르고 있다
    When "<자리>" 자리를 누른다
    Then "<동작>" 이 나간다

    Examples:
      | 자리 | 동작    |
      | D    | 이전 곡 |
      | F    | 다음 곡 |

  # @LYR-11-경계 없음: 자리마다 동작 하나 — 숫자나 상태로 갈리지 않는다
  # @LYR-11-실패 없음: NAV 를 안 누른 D · F(글자)는 KEY 장이 본다

  @LYR-12-성공-1
  Scenario: NAV 를 누른 채 롤러를 돌리면 볼륨 — 아래로 굴리면 커진다
    Given NAV 를 누르고 있다
    When 롤러를 돌린다
    Then 한 방향은 정확히 "C_VOL_UP", 반대 방향은 정확히 "C_VOL_DN" 가 나간다

  # @LYR-12-경계 없음: 두 방향에 동작 하나씩 — 숫자나 상태로 갈리지 않는다
  # @LYR-12-실패 없음: NAV 를 안 누른 롤러(스크롤)는 KEY-15 가 본다

  @LYR-13-성공-1
  Scenario: NAV 가 정한 자리 말고는 모두 기본 키 그대로
    Given NAV 를 누르고 있다
    When "조이스틱 위 · 조이스틱 아래 · 조이스틱 왼쪽 · 조이스틱 오른쪽 · 조이스틱 누름 · D · F" 말고 모든 자리를 누른다
    Then 모두 기본 레이어 동작이 그대로 나간다

  # @LYR-13-경계 없음: 자리마다 투명인가 아닌가 — 숫자나 상태로 갈리지 않는다
  # @LYR-13-실패 없음: NAV 가 정한 자리는 LYR-09 ~ 11 의 성공 사례가 본다

  # ── 켜는 키가 없는 레이어 ──

  @LYR-14-성공-1
  Scenario: 레이어 5(STUDIO3)를 켜는 키는 어디에도 없다
    Given 키맵 파일을 읽었다
    When 모든 레이어 · 롤러 · 동작 정의 · 콤보를 본다
    Then "STUDIO3" 레이어를 켜는 것은 없다

  # @LYR-14-경계 없음: 금지 규칙 — 숫자나 상태로 갈리지 않는다
  # @LYR-14-실패 없음: 금지 규칙이라 모든 곳을 성공 쪽 한 시나리오에서 본다
