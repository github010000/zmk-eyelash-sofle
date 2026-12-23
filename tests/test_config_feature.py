"""features/config.feature 를 돌린다 — 명세 docs/spec/06-config.md(CFG).

키맵 · conf 파일은 환경변수 SOFLE_KEYMAP · SOFLE_CONF 로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import (
    CONF,
    KEYMAP,
    SPOTS,
    Binding,
    Keymap,
    _bindings,
    read_conf,
    scroll,
)

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/config.feature"))

ROTATE = '"zmk,behavior-sensor-rotate"'


@dataclass
class World:
    keymap: Keymap
    conf: dict[str, str]
    props: dict[str, str] = field(default_factory=dict)
    values: dict[str, str] = field(default_factory=dict)
    rollers: dict[str, dict[str, str]] = field(default_factory=dict)
    sent: list[Binding] = field(default_factory=list)


@pytest.fixture
def world() -> World:
    keymap = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    conf = Path(os.environ.get("SOFLE_CONF", CONF))
    return World(Keymap.read(keymap), read_conf(conf))


def _list(text: str) -> list[Binding]:
    return _bindings(text.replace("<", " ").replace(">", " ").replace(",", " "))


# ── Given ──


@given("키맵 파일과 conf 파일을 읽었다")
def _read(world: World) -> None:
    assert world.keymap.layers, "키맵에서 레이어를 하나도 못 읽음"
    assert world.conf, "conf 에서 설정을 하나도 못 읽음"


# ── When ──


@when(parsers.re(r'"(?P<name>[^"]+)" 설정을 본다$'))
def _settings(world: World, name: str) -> None:
    k = world.keymap
    props = k.behaviors.get(name) or k.overrides.get(name)
    assert props is not None, f"{name} 설정이 없음"
    world.props = props


@when("키맵의 정의 값을 본다")
def _defines(world: World) -> None:
    world.values = world.keymap.defines


@when("conf 를 본다")
def _conf(world: World) -> None:
    world.values = world.conf


@when("모든 롤러 동작 정의를 본다")
def _all_rollers(world: World) -> None:
    world.rollers = {
        name: props
        for name, props in world.keymap.behaviors.items()
        if props.get("compatible") == ROTATE
    }


@when("NAV 의 조이스틱 네 방향을 본다")
def _nav_joystick(world: World) -> None:
    spots = ["조이스틱 위", "조이스틱 아래", "조이스틱 왼쪽", "조이스틱 오른쪽"]
    world.sent = [world.keymap.at("NAV", *SPOTS[s]) for s in spots]


# ── Then ──


@then(parsers.re(r'"(?P<prop>[^"]+)" 는 (?P<value>\d+) (?:이다|다)$'))
def _number(world: World, prop: str, value: str) -> None:
    assert world.props.get(prop) == f"<{value}>", f"{prop} = {world.props.get(prop)}"


@then(parsers.re(r'"(?P<name>[^"]+)" (?:은|는) "(?P<value>[^"]+)" (?:이다|다)$'))
def _text(world: World, name: str, value: str) -> None:
    # When 이 설정 블록을 봤으면 그 속성, conf · 정의를 봤으면 그 값
    got = world.props.get(name) if world.props else world.values.get(name)
    assert got == value, f"{name} = {got}"


@then("「뗌」까지의 시간이 30ms 를 넘는 것은 없다")
def _no_slow_release(world: World) -> None:
    assert world.rollers, "롤러 동작 정의가 없음 — 본 것이 없음"
    # tap-ms 를 적지 않은 롤러는 펌웨어 기본값을 따른다 — 정한 값이 아니므로 어긴 것으로 친다
    slow = {
        name: props.get("tap-ms", "(없음)")
        for name, props in world.rollers.items()
        if props.get("tap-ms") is None or int(props["tap-ms"].strip("<>")) > 30
    }
    assert not slow, f"30ms 를 넘거나 정하지 않음: {slow}"


@then(parsers.re(r"그 롤러가 보내는 스크롤 속도는 모두 (?P<speed>\d+) 이다$"))
def _roller_speed(world: World, speed: str) -> None:
    sent = _list(world.props.get("bindings", ""))
    speeds = [scroll(world.keymap, b) for b in sent]
    assert len(sent) == 2 and all(speeds), f"스크롤 두 방향이 아님: {sent}"
    assert all(s[1] == int(speed) for s in speeds if s), f"{speeds}"


@then(parsers.re(r"스크롤 속도는 모두 (?P<speed>\d+) 다$"))
def _joystick_speed(world: World, speed: str) -> None:
    speeds = [scroll(world.keymap, b) for b in world.sent]
    assert all(speeds), f"스크롤이 아닌 방향이 있음: {world.sent}"
    assert all(s[1] == int(speed) for s in speeds if s), f"{speeds}"


@then("슬롯 고르기가 먼저, 슬롯 0 연결 끊기가 그다음이다")
def _away_order(world: World) -> None:
    steps = _list(world.props.get("bindings", ""))
    kinds = [b.params[:2] for b in steps if b.behavior == "bt"]
    select = [i for i, p in enumerate(kinds) if p[:1] == ("BT_SEL",)]
    drop = [i for i, p in enumerate(kinds) if p == ("BT_DISC", "0")]
    assert select and drop, f"슬롯 고르기 · 슬롯 0 끊기가 다 있지 않음: {steps}"
    assert max(select) < min(drop), f"순서가 다름: {steps}"
