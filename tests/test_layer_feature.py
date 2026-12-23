"""features/layer.feature 를 돌린다 — 명세 docs/spec/05-layer.md(LYR).

키맵 파일은 환경변수 SOFLE_KEYMAP 으로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
WIN 은 SYMBOL 위에서만 켜진다(THB-19) — 켜진 레이어는 QWERTY · SYMBOL · WIN 이다.
NAV 는 기본 레이어 위에서 켜진다(KEY-09) — 켜진 레이어는 QWERTY · NAV 다.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import KEYMAP, SPOTS, Binding, Keymap, _bindings, describe, scroll

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/layer.feature"))

BASE, SYMBOL, WIN, NAV = "QWERTY", "SYMBOL", "WIN", "NAV"
# 레이어를 켜는 ZMK 동작 — 첫 값이 레이어 번호다
LAYER_BEHAVIORS = {"mo", "to", "tog", "lt", "sl", "tt"}


@dataclass
class World:
    keymap: Keymap
    active: list[str] = field(default_factory=lambda: [BASE])
    spot: str | None = None
    binding: Binding | None = None
    rolled: list[Binding] | None = None
    spots: list[str] = field(default_factory=list)
    seen: list[Binding] = field(default_factory=list)


@pytest.fixture
def world() -> World:
    path = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    return World(Keymap.read(path))


# ── Given ──


@given("WIN 을 누르고 있다")
def _win(world: World) -> None:
    world.active = [BASE, SYMBOL, WIN]


@given("NAV 를 누르고 있다")
def _nav(world: World) -> None:
    world.active = [BASE, NAV]


@given("키맵 파일을 읽었다")
def _read(world: World) -> None:
    assert world.keymap.layers, "키맵에서 레이어를 하나도 못 읽음"


# ── When ──


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 누른다$'))
def _press(world: World, spot: str) -> None:
    world.spot = spot
    world.binding = world.keymap.resolve(world.active, *SPOTS[spot])


@when(parsers.re(r'"(?P<named>[^"]+)" 말고 모든 자리를 누른다$'))
def _press_rest(world: World, named: str) -> None:
    excluded = {s.strip() for s in named.split("·")}
    unknown = excluded - SPOTS.keys()
    assert not unknown, f"없는 자리 이름: {unknown}"
    world.spots = [s for s in SPOTS if s not in excluded]


@when("롤러를 돌린다")
def _roll(world: World) -> None:
    world.rolled = world.keymap.roller(world.active[-1])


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


@then(parsers.re(r'"(?P<way>[^"]+)" 스크롤이 나간다$'))
def _scrolls(world: World, way: str) -> None:
    assert world.binding is not None
    got = scroll(world.keymap, world.binding)
    assert got is not None and got[0] == way, f"{world.binding} — {way} 스크롤 아님"


@then(
    parsers.re(
        r'아래로 굴리면 "(?P<down>[^"]+)", 위로 굴리면 "(?P<up>[^"]+)" 스크롤이 나간다$'
    )
)
def _roll_ways(world: World, down: str, up: str) -> None:
    # 롤러 동작의 첫째가 아래로 굴림이다 — 기본 롤러(KEY-15)의 첫째가 아래 스크롤인 것과 같은 꼴
    assert world.rolled is not None and len(world.rolled) == 2, f"{world.rolled}"
    ways = [scroll(world.keymap, b) for b in world.rolled]
    assert [w and w[0] for w in ways] == [down, up], f"{world.rolled}"


@then(
    parsers.re(
        r'한 방향은 정확히 "(?P<one>\w+)", 반대 방향은 정확히 "(?P<other>\w+)" 가 나간다$'
    )
)
def _two_ways(world: World, one: str, other: str) -> None:
    assert world.rolled is not None
    sent = [b.params[0] for b in world.rolled if b.behavior == "kp"]
    assert sent == [one, other], f"{world.rolled}"


@then("키는 하나도 나가지 않는다")
def _no_keys(world: World) -> None:
    # 롤러가 비어 있어도 참이 된다 — 롤러 동작이 있을 때만 뜻이 있다
    assert world.rolled, "롤러 동작이 없음 — 본 것이 없음"
    keys = [b for b in world.rolled if b.behavior == "kp"]
    assert not keys, f"키가 나감: {keys}"


@then(parsers.re(r'"(?P<name>[^"]+)" 레이어를 켜는 것은 없다$'))
def _unreachable(world: World, name: str) -> None:
    assert world.seen, "본 것이 없음"
    assert name in world.keymap.order, f"{name} 레이어가 없음"
    number = str(world.keymap.order.index(name))
    found = [
        b
        for b in world.seen
        if b.behavior in LAYER_BEHAVIORS and b.params[:1] == (number,)
    ]
    assert not found, f"{name}({number}) 를 켬: {found}"


def _same_as_below(world: World, below: list[str]) -> None:
    # 자리를 하나도 안 봤으면 참이 된다 — 본 자리가 있을 때만 뜻이 있다
    assert world.spots, "본 자리가 없음"
    k = world.keymap
    wrong = {
        s: (k.resolve(world.active, *SPOTS[s]), k.resolve(below, *SPOTS[s]))
        for s in world.spots
        if k.resolve(world.active, *SPOTS[s]) != k.resolve(below, *SPOTS[s])
    }
    assert not wrong, f"아래 레이어와 다름(지금, 아래): {wrong}"


@then("모두 SYMBOL 위 동작이 그대로 나간다")
def _all_symbol_below(world: World) -> None:
    _same_as_below(world, [BASE, SYMBOL])


@then("모두 기본 레이어 동작이 그대로 나간다")
def _all_base_below(world: World) -> None:
    _same_as_below(world, [BASE])
