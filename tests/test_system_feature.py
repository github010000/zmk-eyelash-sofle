"""features/system.feature 를 돌린다 — 명세 docs/spec/04-system.md(SYS).

키맵 파일은 환경변수 SOFLE_KEYMAP 으로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
SYSTEM 은 SYMBOL 위에서만 켜진다(THB-20) — 켜진 레이어는 QWERTY · SYMBOL · SYSTEM 이다.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import (
    KEYMAP,
    ROW_WIDTH,
    SPOTS,
    Binding,
    Combo,
    Keymap,
    _bindings,
    bt_slot,
    describe,
)

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/system.feature"))

BASE, SYMBOL, SYSTEM = "QWERTY", "SYMBOL", "SYSTEM"
# 다른 키가 끼어들어도 시간 전에는 「길게」로 판정하지 않는 방식(ZMK v0.3.0 behavior_hold_tap.c)
WAITING_FLAVORS = {'"tap-preferred"', '"tap-unless-interrupted"'}


@dataclass
class World:
    keymap: Keymap
    active: list[str] = field(default_factory=lambda: [BASE])
    spot: str | None = None
    binding: Binding | None = None
    rolled: list[Binding] | None = None
    combo: Combo | None = None
    pressed: frozenset[int] = frozenset()
    seen: list[Binding] = field(default_factory=list)


@pytest.fixture
def world() -> World:
    path = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    return World(Keymap.read(path))


def _position(spot: str) -> int:
    row, col = SPOTS[spot]
    return row * ROW_WIDTH + col


# ── Given ──


@given("SYSTEM 을 누르고 있다")
def _system(world: World) -> None:
    world.active = [BASE, SYMBOL, SYSTEM]


# ── When ──


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 (?:누른다|본다)$'))
def _press(world: World, spot: str) -> None:
    world.spot = spot
    world.binding = world.keymap.resolve(world.active, *SPOTS[spot])


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 (?P<how>길게|짧게) 누른다$'))
def _hold_or_tap(world: World, spot: str, how: str) -> None:
    _press(world, spot)
    assert world.binding is not None
    hold, tap, _ = world.keymap.hold_tap(world.binding)
    world.binding = hold if how == "길게" else tap


@when("롤러를 돌린다")
def _roll(world: World) -> None:
    world.rolled = world.keymap.roller(world.active[-1])


@when(parsers.re(r'"(?P<spots>[^"]+)" 자리를 함께 누른다$'))
def _together(world: World, spots: str) -> None:
    world.pressed = frozenset(_position(s.strip()) for s in spots.split("·"))
    world.combo = next(
        (c for c in world.keymap.combos if c.positions == world.pressed), None
    )


@when("모든 레이어의 모든 자리를 본다")
def _all_layers(world: World) -> None:
    k = world.keymap
    world.seen = [b for cells in k.layers.values() for b in cells]


@when("모든 레이어 · 롤러 · 동작 정의 · 콤보를 본다")
def _everything(world: World) -> None:
    k = world.keymap
    seen = [b for cells in k.layers.values() for b in cells]
    seen += [b for layer in k.order for b in k.roller(layer)]
    for props in k.behaviors.values():
        text = props.get("bindings", "")
        seen += _bindings(text.replace("<", " ").replace(">", " ").replace(",", " "))
    seen += [c.binding for c in k.combos]
    world.seen = seen


# ── Then ──


@then(parsers.re(r'"(?P<name>[^"]+)" (?:이|가) 나간다$'))
def _sends(world: World, name: str) -> None:
    assert world.binding is not None
    assert describe(world.binding) == name, f"{world.binding} — {name} 아님"


@then("아무 일도 없다")
def _nothing(world: World) -> None:
    assert world.binding is not None
    assert world.binding.behavior == "none", f"{world.binding} — 빈 자리 아님"


@then(parsers.re(r'블루투스 슬롯 "(?P<slot>\d+)" 으로 바뀐다$'))
def _slot(world: World, slot: str) -> None:
    assert world.binding is not None
    assert bt_slot(world.binding) == slot, f"{world.binding} — 슬롯 {slot} 아님"


@then("mbp15 연결을 끊는다")
def _disconnects(world: World) -> None:
    assert world.binding is not None
    assert world.keymap.disconnects_slot0(world.binding), f"{world.binding} — 안 끊음"


@then("mbp15 연결은 끊지 않는다")
def _keeps(world: World) -> None:
    b = world.binding
    # 빈 자리도 「안 끊는다」가 참이 된다 — 슬롯을 바꾸는 키일 때만 뜻이 있다
    assert b is not None and bt_slot(b) is not None, f"{b} — 슬롯 키 아님"
    assert not world.keymap.disconnects_slot0(b), f"{b} — 끊음"


@then(parsers.re(r"길게 누름으로 치는 시간은 (?P<ms>\d+)ms 다$"))
def _term(world: World, ms: str) -> None:
    assert world.binding is not None
    _, _, props = world.keymap.hold_tap(world.binding)
    assert props.get("tapping-term-ms") == f"<{ms}>", props.get("tapping-term-ms")


@then("다른 키가 끼어들어도 시간이 지나기 전에는 길게 누름으로 치지 않는다")
def _waits(world: World) -> None:
    assert world.binding is not None
    _, _, props = world.keymap.hold_tap(world.binding)
    # flavor 를 적지 않으면 ZMK 기본값 hold-preferred — 다른 키가 눌리는 순간 길게 누름
    flavor = props.get("flavor", '"hold-preferred"(기본값)')
    assert flavor in WAITING_FLAVORS, f"{world.binding} — flavor {flavor}"


@then(parsers.re(r'"(?P<name>[^"]+)" (?:은|는) 어디에도 없다$'))
def _nowhere(world: World, name: str) -> None:
    assert world.seen, "본 것이 없음"
    found = [b for b in world.seen if describe(b) == name]
    assert not found, f"{name} 가 있음: {found}"


@then("전원이 꺼진다")
def _off(world: World) -> None:
    assert world.combo is not None, "그 자리들의 콤보가 없음"
    assert describe(world.combo.binding) == "전원 끄기", f"{world.combo}"


@then("그 콤보는 모든 레이어에서 켜진다")
def _all_layer_combo(world: World) -> None:
    assert world.combo is not None, "그 자리들의 콤보가 없음"
    assert world.combo.layers is None, f"레이어를 가림: {world.combo.layers}"


@then("전원은 꺼지지 않는다")
def _not_off(world: World) -> None:
    # 누른 자리 중 일부만으로 끄는 콤보가 없어야 한다
    assert world.keymap.combos, "콤보가 하나도 없음 — 본 것이 없음"
    bad = [
        c
        for c in world.keymap.combos
        if c.positions <= world.pressed and describe(c.binding) == "전원 끄기"
    ]
    assert not bad, f"끄는 콤보: {bad}"


@then(
    parsers.re(
        r'한 방향은 정확히 "(?P<one>\w+)", 반대 방향은 정확히 "(?P<other>\w+)" 가 나간다$'
    )
)
def _two_ways(world: World, one: str, other: str) -> None:
    assert world.rolled is not None
    sent = [b.params[0] for b in world.rolled if b.behavior == "kp"]
    assert sent == [one, other], f"{world.rolled}"


@then("SYMBOL 위 동작이 그대로 나간다")
def _symbol_below(world: World) -> None:
    assert world.spot is not None and world.binding is not None
    below = world.keymap.resolve([BASE, SYMBOL], *SPOTS[world.spot])
    assert world.binding == below, f"{world.binding} — SYMBOL 위는 {below}"
