"""features/key.feature 를 돌린다 — 명세 docs/spec/02-key.md(KEY).

키맵 파일은 환경변수 SOFLE_KEYMAP 으로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import KEYMAP, Binding, Keymap, has_modifier, key_name

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/key.feature"))

BASE = "QWERTY"
LAYER_BEHAVIORS = {"mo", "tog", "to", "lt", "sl"}
EMPTY = {"none", "trans"}


def _spots() -> dict[str, tuple[int, int]]:
    """실물 자리 이름 → (줄, 칸). 키맵이 아니라 키보드 모양에서 정한 표 — 시험의 기준."""
    rows = [
        ["1 왼쪽", "1", "2", "3", "4", "5", "조이스틱 위", "6", "7", "8", "9", "0"]
        + ["0 오른쪽"],
        ["Q 왼쪽", "Q", "W", "E", "R", "T", "조이스틱 아래", "Y", "U", "I", "O", "P"]
        + ["P 오른쪽"],
        ["A 왼쪽", "A", "S", "D", "F", "G", "조이스틱 왼쪽", "H", "J", "K", "L", ";"]
        + ["'"],
        ["Z 왼쪽", "Z", "X", "C", "V", "B", "조이스틱 오른쪽", "N", "M", ",", "."]
        + ["/", "/ 오른쪽"],
    ]
    spots = {name: (r, c) for r, row in enumerate(rows) for c, name in enumerate(row)}
    spots["롤러 누름"] = (4, 0)
    spots["조이스틱 누름"] = (4, 6)
    return spots


SPOTS = _spots()


@dataclass
class World:
    keymap: Keymap
    active: list[str] = field(default_factory=lambda: [BASE])
    binding: Binding | None = None
    after: list[str] = field(default_factory=list)
    rolled: list[Binding] = field(default_factory=list)

    def sent(self) -> str | None:
        assert self.binding is not None
        return self.binding.params[0] if self.binding.behavior == "kp" else None

    def layer_number(self, name: str) -> str:
        return str(self.keymap.order.index(name))


@pytest.fixture
def world() -> World:
    path = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    return World(Keymap.read(path))


# ── 조건 ──


@given("아무 레이어도 누르지 않았다")
def _no_layer(world: World) -> None:
    world.active = [BASE]


# ── 만일 ──


def _press(world: World, spot: str) -> Binding:
    row, col = SPOTS[spot]
    world.binding = world.keymap.at(world.active[-1], row, col)
    return world.binding


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 누른다$'))
def _press_step(world: World, spot: str) -> None:
    _press(world, spot)


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 눌렀다 뗀다$'))
def _press_release(world: World, spot: str) -> None:
    binding = _press(world, spot)
    after = list(world.active)
    if binding.behavior in {"tog", "to"}:
        after.append(world.keymap.order[int(binding.params[0])])
    world.after = after


@when("롤러를 돌린다")
def _roll(world: World) -> None:
    world.rolled = world.keymap.roller(world.active[-1])


@when("모든 레이어에서 롤러를 돌린다")
def _roll_all(world: World) -> None:
    world.rolled = [
        b for layer in world.keymap.order for b in world.keymap.roller(layer)
    ]


# ── 그러면 ──


def _filled(world: World) -> Binding:
    """「X 가 아니다」 류는 그 자리에 무언가 있을 때만 뜻이 있다 — 빈 자리면 실패."""
    b = world.binding
    assert b is not None and b.behavior not in EMPTY, f"{b} — 빈 자리"
    return b


@then(parsers.re(r'"(?P<key>[^"]+)" (?:이|가) 나간다$'))
def _sends(world: World, key: str) -> None:
    code = world.sent()
    assert code is not None and key_name(code) == key, f"{world.binding} — {key} 아님"


@then(parsers.re(r'"(?P<key>[^"]+)" (?:은|는) 나가지 않는다$'))
def _not_sends(world: World, key: str) -> None:
    if world.rolled:  # 롤러
        names = [key_name(b.params[0]) for b in world.rolled if b.behavior == "kp"]
        assert key not in names, f"{world.rolled} — {key} 가 나감"
        return
    if world.binding is None:
        pytest.fail("누른 자리도 돌린 롤러도 없음 — 확인할 것이 없음")
    _filled(world)
    code = world.sent()
    assert code is None or key_name(code) != key, f"{world.binding} — {key} 가 나감"


@then(parsers.re(r'정확히 "(?P<code>[A-Z0-9_]+)" (?:이|가) 나간다$'))
def _sends_exactly(world: World, code: str) -> None:
    assert world.sent() == code, f"{world.binding} — {code} 아님"


@then(parsers.re(r'정확히 "(?P<code>[A-Z0-9_]+)" (?:은|는) 나가지 않는다$'))
def _not_sends_exactly(world: World, code: str) -> None:
    _filled(world)
    assert world.sent() != code, f"{world.binding} — {code} 가 나감"


@then(parsers.re(r'누르는 동안 "(?P<layer>[A-Z]+)" 레이어가 켜진다$'))
def _momentary(world: World, layer: str) -> None:
    b = world.binding
    assert b is not None and b.behavior == "mo", f"{b} — 누르는 동안(mo) 아님"
    assert b.params[0] == world.layer_number(layer), f"{b} — {layer} 아님"


@then(parsers.re(r'"(?P<layer>[A-Z]+)" 레이어는 꺼져 있다$'))
def _off_after(world: World, layer: str) -> None:
    assert world.binding is not None
    assert (
        world.binding.behavior in LAYER_BEHAVIORS
    ), f"{world.binding} — 레이어 키 아님"
    assert layer not in world.after, f"{world.binding} — 떼도 {layer} 가 남음"


@then("세로 스크롤이 나간다")
def _vertical_scroll(world: World) -> None:
    assert world.rolled, "롤러 동작이 없음"
    for b in world.rolled:
        assert b.behavior == "msc" and b.params[0].startswith("MOVE_Y("), f"{b}"


@then("수식키는 나가지 않는다")
def _no_modifier(world: World) -> None:
    # 롤러 동작이 하나도 없으면 아무것도 본 것이 아니다 — 통과로 치지 않는다
    assert world.rolled, "본 롤러 동작이 없음"
    bad = [b for b in world.rolled if has_modifier(b)]
    assert not bad, f"수식키가 나감: {bad}"
