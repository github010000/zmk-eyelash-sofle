# 명세: docs/spec/06-config.md
# 키맵 시험 — 키맵 머리(동작 정의 · 덮어쓴 설정 · #define)와 conf 파일의 값을 글자 그대로 읽어 대조한다.
# 800ms · 30ms · 1시간 같은 시간 판정은 ZMK 펌웨어가 한다 — 시험은 값만 본다. 그래서 「그 값 안팎」 경계 사례는 두지 않는다.
Feature: 동작 설정값 — 커서 가속 · 스크롤 양과 대기열 · 슬롯 바꿀 때 연결 끊기 · 2M PHY · 전원 끄기 · 잠자기

  Background:
    Given 키맵 파일과 conf 파일을 읽었다

  # ── 조이스틱 커서 ──

  @CFG-01-성공-1
  Scenario: 조이스틱 커서는 누른 지 800ms 에 최고 속도
    When "mmv" 설정을 본다
    Then "time-to-max-speed-ms" 는 800 이다

  # @CFG-01-경계 없음: 800ms 안팎의 시간 판정은 펌웨어 몫 — 키맵 시험은 값만 본다
  # @CFG-01-실패 없음: 값이 다르면(ZMK 기본 300) 성공 사례가 실패한다

  @CFG-02-성공-1
  Scenario: 커서 가속은 곡선(지수 2)
    When "mmv" 설정을 본다
    Then "acceleration-exponent" 는 2 다

  # @CFG-02-경계 없음: 지수 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-02-실패 없음: 직선(지수 1)이면 성공 사례가 실패한다

  @CFG-03-성공-1
  Scenario: 커서 이동에 확대 배율을 걸지 않는다(1 배)
    When "mmv_input_listener" 설정을 본다
    Then "input-processors" 는 "<&zip_xy_scaler 1 1>" 이다

  # @CFG-03-경계 없음: 배율 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-03-실패 없음: 원저자의 2 배면 성공 사례가 실패한다

  @CFG-04-성공-1
  Scenario: 커서 최고 속도는 1200
    When 키맵의 정의 값을 본다
    Then "ZMK_POINTING_DEFAULT_MOVE_VAL" 은 "1200" 이다

  # @CFG-04-경계 없음: 속도 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-04-실패 없음: 값이 다르면 성공 사례가 실패한다

  # ── 스크롤 — 롤러와 조이스틱 (12-21 롤러 대기열 사고) ──

  @CFG-05-성공-1
  Scenario Outline: 롤러 한 칸의 「뗌」은 30ms 뒤 — 세로 · 가로 롤러 둘 다
    When "<롤러>" 설정을 본다
    Then "tap-ms" 는 30 이다

    Examples:
      | 롤러             |
      | scroll_encoder   |
      | scroll_h_encoder |

  @CFG-05-실패-1
  Scenario: 「뗌」을 30ms 보다 늦게 보내는 롤러 동작은 없다(12-21 사고 — 100ms 면 대기열이 찼다)
    When 모든 롤러 동작 정의를 본다
    Then 「뗌」까지의 시간이 30ms 를 넘는 것은 없다

  # @CFG-05-경계 없음: 30ms 안팎의 시간 판정은 펌웨어 몫 — 키맵 시험은 값만 본다

  @CFG-06-성공-1
  Scenario: 동작 대기열은 256칸(12-21 사고 — 기본 64칸이 차면 「뗌」이 버려진다)
    When conf 를 본다
    Then "CONFIG_ZMK_BEHAVIORS_QUEUE_SIZE" 는 "256" 이다

  # @CFG-06-경계 없음: 칸 수 하나를 정할 뿐 — 대기열이 차는 순간은 펌웨어 안의 일이다
  # @CFG-06-실패 없음: 줄이 없으면(기본 64) 성공 사례가 실패한다

  @CFG-07-성공-1
  Scenario Outline: 스크롤에는 가속이 없다(12-21 사고 — 멈춘 뒤 몇 초 더 흐름)
    When "msc" 설정을 본다
    Then "<설정>" 는 0 이다

    Examples:
      | 설정                 |
      | time-to-max-speed-ms |
      | delay-ms             |

  # @CFG-07-경계 없음: 0 하나를 정할 뿐 — 시간 판정은 펌웨어 몫
  # @CFG-07-실패 없음: 값이 0 이 아니면 성공 사례가 실패한다

  @CFG-08-성공-1
  Scenario: 스크롤에 확대 배율을 걸지 않는다(1 배)
    When "msc_input_listener" 설정을 본다
    Then "input-processors" 는 "<&zip_scroll_scaler 1 1>" 이다

  # @CFG-08-경계 없음: 배율 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-08-실패 없음: 옛 3 배면 성공 사례가 실패한다

  @CFG-09-성공-1
  Scenario Outline: 롤러 한 칸 스크롤 속도는 100 — 세로 · 가로 · 두 방향 모두
    When "<롤러>" 설정을 본다
    Then 그 롤러가 보내는 스크롤 속도는 모두 100 이다

    Examples:
      | 롤러             |
      | scroll_encoder   |
      | scroll_h_encoder |

  # @CFG-09-경계 없음: 속도 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-09-실패 없음: 한 방향이라도 값이 다르면 성공 사례가 실패한다

  @CFG-10-성공-1
  Scenario: NAV 조이스틱 스크롤 속도는 네 방향 모두 15
    When NAV 의 조이스틱 네 방향을 본다
    Then 스크롤 속도는 모두 15 다

  # @CFG-10-경계 없음: 속도 값 하나를 정할 뿐 — 판정이 갈리는 선이 없다
  # @CFG-10-실패 없음: 한 방향이라도 값이 다르면 성공 사례가 실패한다

  # ── 블루투스 · 전원 ──

  @CFG-11-성공-1
  Scenario: 슬롯을 바꾸며 끊는 동작은 새 슬롯을 먼저 고르고 그다음 mbp15(슬롯 0) 연결을 끊는다
    When "bt_away" 설정을 본다
    Then 슬롯 고르기가 먼저, 슬롯 0 연결 끊기가 그다음이다

  # @CFG-11-경계 없음: 순서 하나를 정할 뿐 — 숫자나 상태로 갈리지 않는다
  # @CFG-11-실패 없음: 슬롯 0 으로 가는 키가 이 동작을 쓰지 않는 것은 SYS-02-실패-1 이 본다

  @CFG-12-성공-1
  Scenario: 블루투스 2M PHY 를 끈다(07-04 재연결 불안정 사고 · zmk#3158)
    When conf 를 본다
    Then "CONFIG_BT_CTLR_PHY_2M" 는 "n" 이다

  # @CFG-12-경계 없음: 켜짐/꺼짐 하나 — 판정이 갈리는 선이 없다
  # @CFG-12-실패 없음: 줄이 없으면(v0.3.0 기본 켜짐) 성공 사례가 실패한다

  @CFG-13-성공-1
  Scenario: 전원 끄기(soft off) 기능을 켜 둔다
    When conf 를 본다
    Then "CONFIG_ZMK_PM_SOFT_OFF" 는 "y" 다

  # @CFG-13-경계 없음: 켜짐/꺼짐 하나 — 판정이 갈리는 선이 없다
  # @CFG-13-실패 없음: 꺼지면 성공 사례가 실패한다

  @CFG-14-성공-1
  Scenario Outline: 키를 1시간 안 누르면 잠든다
    When conf 를 본다
    Then "<설정>" 는 "<값>" 이다

    Examples:
      | 설정                           | 값      |
      | CONFIG_ZMK_SLEEP               | y       |
      | CONFIG_ZMK_IDLE_SLEEP_TIMEOUT  | 3600000 |

  # @CFG-14-경계 없음: 1시간 안팎의 시간 판정은 펌웨어 몫 — 키맵 시험은 값만 본다
  # @CFG-14-실패 없음: 값이 다르거나 잠자기가 꺼지면 성공 사례가 실패한다
