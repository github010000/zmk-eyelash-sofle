"""features/thumb.feature 를 돌린다 — 명세 docs/spec/01-thumb.md(THB).

키맵 파일은 환경변수 SOFLE_KEYMAP 으로 바꿀 수 있다(Red · 깨뜨려 보기를 임시 사본으로 돌릴 때).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tools.keymap import KEYMAP, Binding, Keymap, describe, key_name

ROOT = Path(__file__).parent.parent
scenarios(str(ROOT / "features/thumb.feature"))

BASE, SYMBOL = "QWERTY", "SYMBOL"
NTH = {"첫째": 1, "둘째": 2, "셋째": 3, "넷째": 4, "다섯째": 5}
LAYER_BEHAVIORS = {"mo", "tog", "to", "lt", "sl"}
EMPTY = {"none", "trans"}  # 아무것도 하지 않는 자리
SENDS = {"kp", "sk"}  # 키 하나를 보내는 동작(sk = 원샷 · 보내는 키는 kp 와 같다)


@dataclass
class World:
    keymap: Keymap
    active: list[str] = field(default_factory=lambda: [BASE])
    spot: tuple[str, int] | None = None  # (손, 자리)
    binding: Binding | None = None  # 누른 결과
    pair: tuple[Binding, Binding] | None = None
    after: list[str] = field(default_factory=list)  # 뗀 뒤 켜진 레이어

    def sent(self) -> str | None:
        """나간 키 코드. 키를 보내지 않는 바인딩(레이어 등)이면 None."""
        assert self.binding is not None
        return self.binding.params[0] if self.binding.behavior in SENDS else None

    def layer_number(self, name: str) -> str:
        return str(self.keymap.order.index(name))


@pytest.fixture
def world() -> World:
    path = Path(os.environ.get("SOFLE_KEYMAP", KEYMAP))
    return World(Keymap.read(path))


# ── Given ──


@given("아무 레이어도 누르지 않았다")
def _no_layer(world: World) -> None:
    world.active = [BASE]


@given("SYMBOL 을 누르고 있다")
def _symbol(world: World) -> None:
    world.active = [BASE, SYMBOL]


# ── When ──

SPOT = r"(?P<hand>왼|오른)엄지 (?P<nth>첫째|둘째|셋째|넷째|다섯째)를"


def _press(world: World, hand: str, nth: str) -> Binding:
    world.spot = (hand, NTH[nth])
    world.binding = world.keymap.press(world.active, hand, NTH[nth])
    return world.binding


@when(parsers.re(SPOT + r" (?:누른다|본다)$"))
def _press_step(world: World, hand: str, nth: str) -> None:
    _press(world, hand, nth)


@when(parsers.re(SPOT + r" 눌렀다 뗀다$"))
def _press_release(world: World, hand: str, nth: str) -> None:
    binding = _press(world, hand, nth)
    after = list(world.active)
    if binding.behavior in {"tog", "to"}:  # 떼도 남는 레이어
        after.append(world.keymap.order[int(binding.params[0])])
    world.after = after


@when(parsers.re(SPOT + r" (?P<how>짧게|길게) 누른다$"))
def _press_tap_hold(world: World, hand: str, nth: str, how: str) -> None:
    binding = _press(world, hand, nth)
    try:
        hold, tap, _ = world.keymap.hold_tap(binding)
    except ValueError:
        return  # hold-tap 이 아니면 짧게든 길게든 같은 키
    world.binding = tap if how == "짧게" else hold


@when(parsers.re(r"양손 엄지 (?P<nth>첫째|둘째|셋째|넷째|다섯째)를 누른다$"))
def _press_both(world: World, nth: str) -> None:
    world.pair = (
        world.keymap.press(world.active, "왼", NTH[nth]),
        world.keymap.press(world.active, "오른", NTH[nth]),
    )


# ── Then ──


def _hold_tap(world: World) -> tuple[Binding, Binding, dict[str, str]]:
    """그 자리가 hold-tap(짧게 · 길게가 다른 키)이 아니면 실패."""
    assert world.binding is not None
    try:
        return world.keymap.hold_tap(world.binding)
    except ValueError as e:
        pytest.fail(str(e))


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


@then(parsers.re(r'조합 "(?P<combo>[^"]+)" (?:이|가) 나간다$'))
def _sends_combo(world: World, combo: str) -> None:
    assert world.binding is not None
    assert describe(world.binding) == combo, f"{world.binding} — {combo} 아님"


@then(parsers.re(r'조합 "(?P<combo>[^"]+)" (?:은|는) 나가지 않는다$'))
def _not_sends_combo(world: World, combo: str) -> None:
    b = _filled(world)
    assert describe(b) != combo, f"{b} — {combo} 가 나감"


@then("그 자리는 원샷이다")
def _is_sticky(world: World) -> None:
    assert world.binding is not None
    assert world.binding.behavior == "sk", f"{world.binding} — 원샷(&sk) 아님"


@then("그 자리는 원샷이 아니다")
def _not_sticky(world: World) -> None:
    b = _filled(world)
    assert b.behavior != "sk", f"{b} — 원샷(&sk)"


def _sticky_props(world: World) -> dict[str, str]:
    """원샷 Shift 자리의 동작 설정(키맵의 `&sk { … };`). 그 자리가 원샷이 아니면 실패."""
    _is_sticky(world)
    return world.keymap.overrides.get("sk", {})


@then("원샷은 다음 키를 누르자마자 풀린다")
def _quick_release(world: World) -> None:
    props = _sticky_props(world)
    assert "quick-release" in props, f"&sk 설정 {props} — quick-release 없음"


@then(parsers.re(r"원샷이 저절로 풀리는 시간은 (?P<ms>\d+)ms 다$"))
def _release_after(world: World, ms: str) -> None:
    props = _sticky_props(world)
    assert props.get("release-after-ms") == f"<{ms}>", props.get("release-after-ms")


@then("원샷은 수정자를 눌러도 남는다")
def _ignore_mods(world: World) -> None:
    props = _sticky_props(world)
    assert "ignore-modifiers" in props, f"&sk 설정 {props} — ignore-modifiers 없음"


@then("그 자리는 한/영 키다")
def _is_han(world: World) -> None:
    assert world.binding is not None
    hold, tap, _ = _hold_tap(world)
    assert tap.behavior == "kp" and tap.params[0] == "F18", f"짧게 = {tap}"
    assert (
        hold.behavior == "kp" and key_name(hold.params[0]) == "Ctrl"
    ), f"길게 = {hold}"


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


@then(parsers.re(r'"(?P<layer>[A-Z]+)" 레이어는 켜지지 않는다$'))
def _no_layer_on(world: World, layer: str) -> None:
    b = _filled(world)
    turns_on = b.behavior in LAYER_BEHAVIORS and b.params[:1] == (
        world.layer_number(layer),
    )
    assert not turns_on, f"{b} — {layer} 를 켬"


@then(parsers.re(r"짧게와 길게를 가르는 시간은 (?P<ms>\d+)ms 다$"))
def _term(world: World, ms: str) -> None:
    assert world.binding is not None
    _, _, props = _hold_tap(world)
    assert props.get("tapping-term-ms") == f"<{ms}>", props.get("tapping-term-ms")


@then("한/영 키는 겹친 키보다 뗀 시각을 먼저 본다")
def _tap_preferred(world: World) -> None:
    assert world.binding is not None
    _, _, props = _hold_tap(world)
    assert props.get("flavor") == '"tap-preferred"', props.get("flavor")


@then("누른 채 다른 키를 눌렀다 떼면 길게로 친다")
def _balanced(world: World) -> None:
    assert world.binding is not None
    _, _, props = _hold_tap(world)
    assert props.get("flavor") == '"balanced"', props.get("flavor")


@then("기본 레이어의 키가 그대로 나간다")
def _transparent(world: World) -> None:
    assert world.spot is not None
    hand, nth = world.spot
    top = world.active[-1]
    own = world.keymap.thumb(top)[world.keymap.thumb_index(hand, nth)]
    assert own.transparent, f"{top} 레이어가 덮음: {own}"


@then("두 손에서 같은 키가 나간다")
def _same_both(world: World) -> None:
    assert world.pair is not None
    left, right = world.pair
    names = [
        key_name(b.params[0]) if b.behavior in SENDS else None for b in (left, right)
    ]
    assert names[0] is not None and names[0] == names[1], f"왼 {left} · 오른 {right}"
