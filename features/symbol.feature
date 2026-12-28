# 명세: docs/spec/03-symbol.md
# 키맵 시험 — 자리는 실물 위치(QWERTY 글자 기준)로 부르고, 켜진 레이어에서 그 칸을 찾는다.
# SYMBOL 칸이 투명이면 ZMK 처럼 아래(기본) 레이어로 내려가 본다.
# SYMBOL 을 안 누른 쪽(그 자리는 기본 키)은 KEY 장이 본다 — 그래서 대부분의 규칙에 실패 사례가 없다.
Feature: SYMBOL 레이어 — 방향 · 페이지 · 마우스 · 축소/확대 · 슬롯 · 밝기 · 기호

  Background:
    Given SYMBOL 을 누르고 있다

  # ── 방향 · 페이지 ──

  @SYM-01-성공-1
  Scenario Outline: H J K L 은 vim 방향키
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키 |
      | H    | ←  |
      | J    | ↓  |
      | K    | ↑  |
      | L    | →  |

  # @SYM-01-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-01-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-02-성공-1
  Scenario Outline: Y U I O 는 Home · PgDn · PgUp · End
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키   |
      | Y    | Home |
      | U    | PgDn |
      | I    | PgUp |
      | O    | End  |

  # @SYM-02-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-02-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-03-성공-1
  Scenario Outline: N · M 은 단어 단위 ← · →
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키       |
      | N    | Option+← |
      | M    | Option+→ |

  # @SYM-03-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-03-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  # ── 마우스 ──

  @SYM-04-성공-1
  Scenario Outline: 조이스틱을 기울이면 마우스 커서가 그 방향으로
    When "조이스틱 <방향>" 자리를 누른다
    Then "커서 <방향>" 이 나간다

    Examples:
      | 방향   |
      | 위     |
      | 아래   |
      | 왼쪽   |
      | 오른쪽 |

  # @SYM-04-경계 없음: 방향마다 동작 하나를 정할 뿐 — 속도 · 가속은 CFG 장
  # @SYM-04-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-12 방향키)이 본다

  @SYM-05-성공-1
  Scenario Outline: W · E · R 은 마우스 왼 · 가운데 · 오른 클릭
    When "<자리>" 자리를 누른다
    Then "<동작>" 이 나간다

    Examples:
      | 자리 | 동작               |
      | W    | 마우스 왼 클릭     |
      | E    | 마우스 가운데 클릭 |
      | R    | 마우스 오른 클릭   |

  # @SYM-05-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-05-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-06-성공-1
  Scenario Outline: T · G 는 마우스 뒤로 · 앞으로
    When "<자리>" 자리를 누른다
    Then "<동작>" 이 나간다

    Examples:
      | 자리 | 동작          |
      | T    | 마우스 뒤로   |
      | G    | 마우스 앞으로 |

  # @SYM-06-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-06-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-07-성공-1
  Scenario: 조이스틱을 누르면 마우스 왼 클릭
    When "조이스틱 누름" 자리를 누른다
    Then "마우스 왼 클릭" 이 나간다

  # @SYM-07-경계 없음: 자리 하나에 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-07-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-13 Enter)이 본다

  # ── 화면 · 슬롯 ──

  @SYM-08-성공-1
  Scenario Outline: D · F 는 화면 축소 · 확대
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키    |
      | D    | Cmd+- |
      | F    | Cmd+= |

  @SYM-08-실패-1
  Scenario Outline: 축소 · 확대는 롤러에 없다(07-12 롤러에 걸었다가 Cmd 가 눌린 채 남은 사고)
    When 롤러를 돌린다
    Then "<키>" 는 나가지 않는다

    Examples:
      | 키    |
      | Cmd+- |
      | Cmd+= |

  # @SYM-08-경계 없음: 자리마다 동작 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다

  @SYM-09-성공-1
  Scenario Outline: Z · X · C 는 블루투스 슬롯 0 · 1 · 2
    When "<자리>" 자리를 누른다
    Then 블루투스 슬롯 "<슬롯>" 으로 바뀐다

    Examples:
      | 자리 | 슬롯 |
      | Z    | 0    |
      | X    | 1    |
      | C    | 2    |

  # @SYM-09-경계 없음: 자리마다 슬롯 하나를 정할 뿐 — 숫자로 판정이 갈리지 않는다
  # @SYM-09-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-10-성공-1
  Scenario Outline: X · C 로 바꿀 때는 mbp15(슬롯 0) 연결을 끊는다
    When "<자리>" 자리를 누른다
    Then mbp15 연결을 끊는다

    Examples:
      | 자리 |
      | X    |
      | C    |

  @SYM-10-실패-1
  Scenario: Z(mbp15 로 돌아감)는 mbp15 연결을 끊지 않는다
    When "Z" 자리를 누른다
    Then mbp15 연결은 끊지 않는다

  # @SYM-10-경계 없음: 슬롯 0 으로 가는가 아닌가 두 경우뿐이고 둘 다 성공 · 실패에서 본다

  @SYM-11-성공-1
  Scenario: 롤러를 돌리면 화면 밝기
    When 롤러를 돌린다
    Then 한 방향은 "F15", 반대 방향은 "F14" 가 나간다

  # @SYM-11-경계 없음: 두 방향에 동작 하나씩 — 숫자나 상태로 갈리지 않는다
  # @SYM-11-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-15 스크롤)이 본다

  # ── 기호 · 기능키 ──

  @SYM-12-성공-1
  Scenario Outline: 숫자 줄은 기능키
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리   | 키  |
      | 1 왼쪽 | F12 |
      | 1      | F1  |
      | 2      | F2  |
      | 3      | F3  |
      | 4      | F4  |
      | 5      | F5  |
      | 6      | F6  |
      | 7      | F7  |
      | 8      | F8  |
      | 9      | F9  |
      | 0      | F10 |

  # @SYM-12-경계 없음: 자리마다 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-12-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-02 · KEY-05)이 본다

  @SYM-13-성공-1
  Scenario Outline: Q 는 ` , A 는 ~
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키 |
      | Q    | `  |
      | A    | ~  |

  # @SYM-13-경계 없음: 자리마다 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-13-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-14-성공-1
  Scenario Outline: 오른새끼 네 자리는 - = [ ]
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리     | 키 |
      | P        | -  |
      | P 오른쪽 | =  |
      | ;        | [  |
      | '        | ]  |

  # @SYM-14-경계 없음: 자리마다 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-14-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01 · 03 · 04)이 본다

  @SYM-15-성공-1
  Scenario Outline: , . / 는 Insert · F11 · F12
    When "<자리>" 자리를 누른다
    Then "<키>" 가 나간다

    Examples:
      | 자리 | 키     |
      | ,    | Insert |
      | .    | F11    |
      | /    | F12    |

  # @SYM-15-경계 없음: 자리마다 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-15-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-03)이 본다

  @SYM-16-성공-1
  Scenario: A 왼쪽은 CapsLock
    When "A 왼쪽" 자리를 누른다
    Then "CapsLock" 이 나간다

  # @SYM-16-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-16-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-08 Tab)이 본다

  @SYM-18-성공-1
  Scenario: 롤러를 누르면 음소거
    When "롤러 누름" 자리를 누른다
    Then "음소거" 가 나간다

  # @SYM-18-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @SYM-18-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-14)이 본다

  @SYM-20-성공-1
  Scenario Outline: SYMBOL 이 정하지 않은 자리는 기본 키 그대로
    When "<자리>" 자리를 누른다
    Then 기본 레이어와 같은 동작이 나간다

    Examples:
      | 자리     |
      | Q 왼쪽   |
      | Z 왼쪽   |
      | / 오른쪽 |
      | 0 오른쪽 |

  # @SYM-20-경계 없음: 자리마다 투명인가 아닌가 — 숫자나 상태로 갈리지 않는다
  # @SYM-20-실패 없음: SYMBOL 이 정한 자리(기본 키가 아닌 쪽)는 SYM-01 ~ 16 · 18 · 21 ~ 23 의 성공 사례가 본다

  @SYM-21-성공-1
  Scenario: S 는 F19(마지막 단어 한/영 고치기)
    When "S" 자리를 누른다
    Then "F19" 가 나간다

  @SYM-21-실패-1
  Scenario: S 는 더 이상 글자 S 가 아니다
    When "S" 자리를 누른다
    Then 기본 레이어와 같은 동작이 나가지 않는다

  # @SYM-21-경계 없음: 자리 하나에 동작 하나 — 숫자나 상태로 갈리지 않는다

  @SYM-22-성공-1
  Scenario: V 는 RGB 조명 효과 뒤로
    When "V" 자리를 누른다
    Then "RGB 효과 뒤로" 이 나간다

  # @SYM-22-경계 없음: 자리 하나에 동작 하나 — 숫자나 상태로 갈리지 않는다
  # @SYM-22-실패 없음: SYMBOL 을 안 누른 쪽은 KEY 장(KEY-01)이 본다

  @SYM-23-성공-1
  Scenario: B 는 F16(화면 영역 캡처)
    When "B" 자리를 누른다
    Then "F16" 가 나간다

  @SYM-23-실패-1
  Scenario: B 는 글자 B 가 아니다
    When "B" 자리를 누른다
    Then 기본 레이어와 같은 동작이 나가지 않는다

  # @SYM-23-경계 없음: 자리 하나에 동작 하나 — 숫자나 상태로 갈리지 않는다
