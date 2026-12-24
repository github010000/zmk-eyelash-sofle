# 명세: docs/spec/01-thumb.md
# 키맵 시험 — 키맵 파일을 읽어 자리마다 바인딩을 대조한다. 실제 키보드의 시간 동작은 보지 않는다.
Feature: 엄지 줄 — 양손 엄지 10키 · SYMBOL 위 오른엄지 짝 · 한/영 키

  # ── 기본 레이어 — 왼엄지 ──

  @THB-01-성공-1
  Scenario: 왼엄지 맨 바깥은 Ctrl
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 첫째를 누른다
    Then "Ctrl" 이 나간다

  # @THB-01-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-01-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-02-성공-1
  Scenario: 왼엄지 둘째는 Shift
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 둘째를 누른다
    Then "Shift" 가 나간다

  # @THB-02-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-02-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-03-성공-1
  Scenario: 왼엄지 셋째는 Cmd
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 셋째를 누른다
    Then "Cmd" 가 나간다

  # @THB-03-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-03-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-23-성공-1
  Scenario: 왼엄지 넷째(엄지 쉼 자리)는 Backspace
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 넷째를 누른다
    Then "Backspace" 가 나간다

  @THB-23-실패-1
  Scenario: 왼엄지 넷째는 앞으로 지우기(Delete)가 아니다
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 넷째를 누른다
    Then "Delete" 는 나가지 않는다

  # @THB-23-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다

  @THB-05-성공-1
  Scenario: 왼엄지 맨 안쪽은 누르는 동안 SYMBOL 레이어를 켠다
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 다섯째를 누른다
    Then 누르는 동안 "SYMBOL" 레이어가 켜진다

  @THB-05-실패-1
  Scenario: 왼엄지 맨 안쪽을 떼면 SYMBOL 레이어가 남지 않는다
    Given 아무 레이어도 누르지 않았다
    When 왼엄지 다섯째를 눌렀다 뗀다
    Then "SYMBOL" 레이어는 꺼져 있다

  # @THB-05-경계 없음: 누름 · 뗌 두 상태뿐이고 둘 다 성공 · 실패에서 본다

  # ── 기본 레이어 — 오른엄지 ──

  @THB-06-성공-1
  Scenario: 오른엄지 맨 바깥은 Ctrl
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 첫째를 누른다
    Then "Ctrl" 이 나간다

  # @THB-06-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-06-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-07-성공-1
  Scenario: 오른엄지 둘째는 Shift
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 둘째를 누른다
    Then "Shift" 가 나간다

  # @THB-07-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-07-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-08-성공-1
  Scenario: 오른엄지 셋째는 한/영 키
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 누른다
    Then 그 자리는 한/영 키다

  # @THB-08-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-08-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-09-성공-1
  Scenario: 오른엄지 넷째는 Space
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 넷째를 누른다
    Then "Space" 가 나간다

  # @THB-09-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-09-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-24-성공-1
  Scenario: 오른엄지 맨 안쪽은 Enter
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 다섯째를 누른다
    Then "Enter" 가 나간다

  # @THB-24-경계 없음: 자리 하나에 키 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-24-실패 없음: 조건이 없는 배치 규칙 — 조건이 안 맞는 경우가 없다

  @THB-11-성공-1
  Scenario Outline: 양손 같은 자리는 같은 키
    Given 아무 레이어도 누르지 않았다
    When 양손 엄지 <자리>를 누른다
    Then 두 손에서 같은 키가 나간다

    Examples:
      | 자리 |
      | 첫째 |
      | 둘째 |

  # @THB-11-경계 없음: 자리 둘을 짝지을 뿐 — 숫자나 상태로 갈리지 않는다
  # @THB-11-실패 없음: 셋째부터는 이 규칙이 다루지 않는다(THB-03 · THB-08 이 따로 정함)

  # ── 한/영 키 ──

  @THB-12-성공-1
  Scenario: 한/영 키를 짧게 누르면 F18
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 짧게 누른다
    Then "F18" 이 나간다

  @THB-12-실패-1
  Scenario: 한/영 키를 길게 누르면 F18 이 나가지 않는다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 길게 누른다
    Then "F18" 은 나가지 않는다

  # @THB-12-경계 없음: 짧게와 길게를 가르는 선은 THB-15 가 정한다

  @THB-13-성공-1
  Scenario: 한/영 키를 길게 누르면 Cmd
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 길게 누른다
    Then "Cmd" 가 나간다

  @THB-13-실패-1
  Scenario: 한/영 키를 짧게 누르면 Cmd 가 나가지 않는다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 짧게 누른다
    Then "Cmd" 는 나가지 않는다

  # @THB-13-경계 없음: 짧게와 길게를 가르는 선은 THB-15 가 정한다

  @THB-14-성공-1
  Scenario: 한/영 키를 길게 누를 때 Cmd 는 왼쪽 Cmd
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 길게 누른다
    Then 정확히 "LGUI" 가 나간다

  @THB-14-실패-1
  Scenario: 한/영 키를 길게 눌러도 오른쪽 Cmd 는 나가지 않는다(Karabiner 가 한/영으로 바꿈)
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 길게 누른다
    Then 정확히 "RGUI" 는 나가지 않는다

  # @THB-14-경계 없음: 왼쪽 · 오른쪽 둘 중 하나 — 숫자나 상태로 갈리지 않는다

  @THB-15-성공-1
  Scenario: 짧게와 길게를 가르는 시간은 200ms
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 본다
    Then 짧게와 길게를 가르는 시간은 200ms 다

  # @THB-15-경계 없음: 199 · 200 · 201ms 판정은 ZMK 펌웨어가 한다(명세가 값만 정함) — 키맵 시험은 시간을 돌리지 못한다
  # @THB-15-실패 없음: 값 하나를 정하는 규칙 — 조건이 안 맞는 경우가 없다

  @THB-16-성공-1
  Scenario: 한/영 키는 다른 키와 겹쳐도 시간 안에 떼면 짧게로 친다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 본다
    Then 한/영 키는 겹친 키보다 뗀 시각을 먼저 본다

  # @THB-16-경계 없음: 겹친 채 200ms 안팎의 판정은 ZMK 펌웨어가 한다 — 키맵 시험은 시간을 돌리지 못한다
  # @THB-16-실패 없음: 방식 하나를 정하는 규칙 — 조건이 안 맞는 경우가 없다

  # ── SYMBOL 을 누른 채 오른엄지 ──

  @THB-25-성공-1
  Scenario: SYMBOL 을 누른 채 오른엄지 맨 안쪽은 Delete
    Given SYMBOL 을 누르고 있다
    When 오른엄지 다섯째를 누른다
    Then "Delete" 가 나간다

  @THB-25-실패-1
  Scenario: SYMBOL 없이 오른엄지 맨 안쪽은 Delete 가 아니다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 다섯째를 누른다
    Then "Delete" 는 나가지 않는다

  # @THB-25-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐이고 둘 다 성공 · 실패에서 본다

  @THB-18-성공-1
  Scenario: SYMBOL 을 누른 채 Space 자리는 Option
    Given SYMBOL 을 누르고 있다
    When 오른엄지 넷째를 누른다
    Then "Option" 이 나간다

  @THB-18-실패-1
  Scenario: SYMBOL 없이 Space 자리는 Option 이 아니다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 넷째를 누른다
    Then "Option" 은 나가지 않는다

  # @THB-18-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐이고 둘 다 성공 · 실패에서 본다

  @THB-19-성공-1
  Scenario: SYMBOL 을 누른 채 한/영 자리는 누르는 동안 WIN 레이어
    Given SYMBOL 을 누르고 있다
    When 오른엄지 셋째를 누른다
    Then 누르는 동안 "WIN" 레이어가 켜진다

  @THB-19-실패-1
  Scenario: SYMBOL 없이 한/영 자리는 WIN 레이어를 켜지 않는다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 셋째를 누른다
    Then "WIN" 레이어는 켜지지 않는다

  # @THB-19-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐이고 둘 다 성공 · 실패에서 본다

  @THB-20-성공-1
  Scenario: SYMBOL 을 누른 채 오른엄지 Ctrl 자리는 누르는 동안 SYSTEM 레이어
    Given SYMBOL 을 누르고 있다
    When 오른엄지 첫째를 누른다
    Then 누르는 동안 "SYSTEM" 레이어가 켜진다

  @THB-20-실패-1
  Scenario: SYMBOL 없이 오른엄지 Ctrl 자리는 SYSTEM 레이어를 켜지 않는다
    Given 아무 레이어도 누르지 않았다
    When 오른엄지 첫째를 누른다
    Then "SYSTEM" 레이어는 켜지지 않는다

  # @THB-20-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐이고 둘 다 성공 · 실패에서 본다

  @THB-21-성공-1
  Scenario: SYMBOL 을 누른 채 오른엄지 Shift 자리는 Shift 그대로
    Given SYMBOL 을 누르고 있다
    When 오른엄지 둘째를 누른다
    Then 기본 레이어의 키가 그대로 나간다
    And "Shift" 가 나간다

  # @THB-21-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐 — 안 누름은 THB-07 이 정한다
  # @THB-21-실패 없음: SYMBOL 을 안 누른 경우는 THB-07 이 정한다

  @THB-22-성공-1
  Scenario Outline: SYMBOL 을 누른 채 왼엄지 첫째 ~ 넷째는 기본 키 그대로
    Given SYMBOL 을 누르고 있다
    When 왼엄지 <자리>를 누른다
    Then 기본 레이어의 키가 그대로 나간다
    And "<키>" 가 나간다

    Examples:
      | 자리 | 키    |
      | 첫째 | Ctrl  |
      | 둘째 | Shift |
      | 셋째 | Cmd   |
      | 넷째 | Backspace |

  # @THB-22-경계 없음: SYMBOL 누름 · 안 누름 두 상태뿐 — 안 누름은 THB-01 ~ THB-03 · THB-23 이 정한다
  # @THB-22-실패 없음: SYMBOL 을 안 누른 경우는 THB-01 ~ THB-03 · THB-23 이 정한다
