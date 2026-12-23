"""ZMK 키맵 파일(.keymap)을 읽어 레이어 · 동작 정의를 꺼낸다 — 키맵 시험용.

펌웨어를 돌리지 않는다. 파일에 적힌 바인딩만 읽는다. 시간 동작(200ms 판정 등)은
ZMK 펌웨어가 하므로 여기서는 값(tapping-term-ms · flavor)만 꺼낸다.

자리 번호는 키맵 파일 순서(0부터)다. Eyelash Sofle 은 윗줄 넷이 13칸, 엄지 줄이 12칸이다.
엄지 줄 12칸(파일 순서): 왼쪽 롤러 누름 · 왼엄지 맨 바깥 … 맨 안쪽 · 조이스틱 누름 ·
오른엄지 맨 안쪽 … 맨 바깥.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

KEYMAP = Path(__file__).parent.parent / "config/eyelash_sofle.keymap"

THUMB_ROW = 12  # 엄지 줄 칸 수
THUMB_SIDE = 5  # 손마다 엄지 키 수

_COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)
_LAYER = re.compile(
    r"(\w+)\s*\{\s*display-name\s*=\s*\"([^\"]+)\"\s*;\s*bindings\s*=\s*<(.*?)>\s*;",
    re.DOTALL,
)
_NODE = re.compile(r"(\w+)\s*:\s*\w+\s*\{(.*?)\};", re.DOTALL)
_PROP = re.compile(r"([\w-]+)\s*=\s*(.*?);", re.DOTALL)


@dataclass(frozen=True)
class Binding:
    """자리 하나의 바인딩. 예: `&kp LCTRL` → behavior="kp", params=("LCTRL",)."""

    behavior: str
    params: tuple[str, ...] = ()

    @classmethod
    def parse(cls, text: str) -> Binding:
        name, *params = text.split()
        return cls(name.lstrip("&"), tuple(params))

    @property
    def transparent(self) -> bool:
        return self.behavior == "trans"


@dataclass
class Keymap:
    layers: dict[str, list[Binding]] = field(default_factory=dict)  # 표시 이름 → 칸
    behaviors: dict[str, dict[str, str]] = field(default_factory=dict)  # 이름 → 속성

    @classmethod
    def read(cls, path: Path = KEYMAP) -> Keymap:
        text = _COMMENT.sub("", path.read_text())
        keymap = cls()
        for _node, name, body in _LAYER.findall(text):
            parts = [p.strip() for p in body.split("&") if p.strip()]
            keymap.layers[name] = [Binding.parse("&" + p) for p in parts]
        for label, body in _NODE.findall(text):
            props = {k: " ".join(v.split()) for k, v in _PROP.findall(body)}
            if "compatible" in props:
                keymap.behaviors[label] = props
        return keymap

    @property
    def order(self) -> list[str]:
        """레이어 이름을 번호 순서로."""
        return list(self.layers)

    def thumb(self, layer: str) -> list[Binding]:
        """그 레이어의 엄지 줄 12칸(파일 순서)."""
        row = self.layers[layer][-THUMB_ROW:]
        if len(row) != THUMB_ROW:
            raise ValueError(f"{layer} 엄지 줄이 {THUMB_ROW}칸이 아님: {len(row)}")
        return row

    @staticmethod
    def thumb_index(hand: str, nth: int) -> int:
        """엄지 자리(손 · 바깥에서 안으로 1–5)를 엄지 줄 칸 번호로."""
        if not 1 <= nth <= THUMB_SIDE:
            raise ValueError(f"엄지 자리는 1–{THUMB_SIDE}: {nth}")
        if hand == "왼":
            return nth  # 0 은 롤러 누름
        if hand == "오른":
            return THUMB_ROW - nth  # 11 이 맨 바깥
        raise ValueError(f"손은 왼 · 오른: {hand}")

    def press(self, active: list[str], hand: str, nth: int) -> Binding:
        """켜진 레이어들(기본 레이어 포함)에서 그 엄지 자리를 누를 때의 바인딩.

        ZMK 처럼 번호가 높은 켜진 레이어부터 보고, 투명(&trans)이면 아래로 내려간다.
        """
        i = self.thumb_index(hand, nth)
        for layer in sorted(active, key=self.order.index, reverse=True):
            binding = self.thumb(layer)[i]
            if not binding.transparent:
                return binding
        raise ValueError(f"켜진 레이어 {active} 모두 투명: {hand}엄지 {nth}")

    def hold_tap(self, binding: Binding) -> tuple[Binding, Binding, dict[str, str]]:
        """hold-tap 바인딩을 (길게, 짧게, 속성)으로 푼다. 아니면 ValueError."""
        props = self.behaviors.get(binding.behavior)
        if not props or props.get("compatible") != '"zmk,behavior-hold-tap"':
            raise ValueError(f"hold-tap 이 아님: &{binding.behavior}")
        hold_b, tap_b = [
            b.strip().strip("<>").strip() for b in props["bindings"].split(",")
        ]
        hold_p, tap_p = binding.params
        return (
            Binding.parse(f"{hold_b} {hold_p}"),
            Binding.parse(f"{tap_b} {tap_p}"),
            props,
        )
