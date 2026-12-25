"""features/symbol.feature 를 돌린다 — 명세 docs/spec/03-symbol.md(SYM).

키맵 파일은 환경변수 SOFLE_KEYMAP 으로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import KEYMAP, SPOTS, Binding, Keymap, bt_slot, describe

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/symbol.feature"))

BASE, SYMBOL = "QWERTY", "SYMBOL"
EMPTY = {"none", "trans"}


@dataclass
class World:
    keymap: Keymap
    active: list[str] = field(default_factory=lambda: [BASE])
    spot: str | None = None
    binding: Binding | None = None
    rolled: list[Binding] | None = None


@pytest.fixture
def world() -> World:
    path = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    return World(Keymap.read(path))


# ── Given ──


@given("SYMBOL 을 누르고 있다")
def _symbol(world: World) -> None:
    world.active = [BASE, SYMBOL]


# ── When ──


@when(parsers.re(r'"(?P<spot>[^"]+)" 자리를 누른다$'))
def _press(world: World, spot: str) -> None:
    world.spot = spot
    world.binding = world.keymap.resolve(world.active, *SPOTS[spot])


@when("롤러를 돌린다")
def _roll(world: World) -> None:
    world.rolled = world.keymap.roller(world.active[-1])


# ── Then ──


@then(parsers.re(r'"(?P<name>[^"]+)" (?:이|가) 나간다$'))
def _sends(world: World, name: str) -> None:
    assert world.binding is not None
    assert describe(world.binding) == name, f"{world.binding} — {name} 아님"


@then(parsers.re(r'"(?P<name>[^"]+)" (?:은|는) 나가지 않는다$'))
def _not_sends(world: World, name: str) -> None:
    # 롤러 동작이 하나도 없으면 아무것도 본 것이 아니다 — 통과로 치지 않는다
    assert world.rolled, "본 롤러 동작이 없음"
    sent = [describe(b) for b in world.rolled]
    assert name not in sent, f"{world.rolled} — {name} 가 나감"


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


@then(
    parsers.re(r'한 방향은 "(?P<one>[^"]+)", 반대 방향은 "(?P<other>[^"]+)" 가 나간다$')
)
def _two_ways(world: World, one: str, other: str) -> None:
    assert world.rolled is not None
    assert [describe(b) for b in world.rolled] == [one, other], f"{world.rolled}"


@then("기본 레이어와 같은 동작이 나가지 않는다")
def _not_base(world: World) -> None:
    assert world.spot is not None and world.binding is not None
    base = world.keymap.at(BASE, *SPOTS[world.spot])
    assert (
        world.binding.behavior not in EMPTY and world.binding != base
    ), f"{world.binding} — 기본 레이어와 같다"


@then("기본 레이어와 같은 동작이 나간다")
def _base(world: World) -> None:
    assert world.spot is not None and world.binding is not None
    base = world.keymap.at(BASE, *SPOTS[world.spot])
    assert (
        world.binding.behavior not in EMPTY and world.binding == base
    ), f"{world.binding} — 기본 레이어는 {base}"
