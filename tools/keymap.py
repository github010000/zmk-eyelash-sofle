"""ZMK 키맵 파일(.keymap)을 읽어 레이어 · 동작 정의를 꺼낸다 — 키맵 시험용.

펌웨어를 돌리지 않는다. 파일에 적힌 바인딩만 읽는다. 시간 동작(200ms 판정 등)은
ZMK 펌웨어가 하므로 여기서는 값(tapping-term-ms · flavor)만 꺼낸다.

자리 번호는 키맵 파일 순서(0부터)다. Eyelash Sofle 은 윗줄 넷이 13칸, 엄지 줄이 12칸이다.
윗줄 넷(줄 0–3)의 칸 0–5 는 왼손, 6 은 가운데(조이스틱 기울임), 7–12 는 오른손이다.
엄지 줄 12칸(파일 순서): 왼쪽 롤러 누름 · 왼엄지 맨 바깥 … 맨 안쪽 · 조이스틱 누름 ·
오른엄지 맨 안쪽 … 맨 바깥.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

KEYMAP = Path(__file__).parent.parent / "config/eyelash_sofle.keymap"
CONF = Path(__file__).parent.parent / "config/eyelash_sofle.conf"

THUMB_ROW = 12  # 엄지 줄 칸 수
THUMB_SIDE = 5  # 손마다 엄지 키 수
ROWS, ROW_WIDTH = 4, 13  # 엄지 줄 위 네 줄 · 줄마다 칸 수

_COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)
_LAYER = re.compile(
    r"(\w+)\s*\{\s*display-name\s*=\s*\"([^\"]+)\"\s*;\s*bindings\s*=\s*<(.*?)>\s*;"
    r"\s*(?:sensor-bindings\s*=\s*<(.*?)>\s*;)?",
    re.DOTALL,
)
_NODE = re.compile(r"(\w+)\s*:\s*\w+\s*\{(.*?)\};", re.DOTALL)
_PROP = re.compile(r"([\w-]+)\s*=\s*(.*?);", re.DOTALL)
_OVERRIDE = re.compile(r"^&(\w+)\s*\{(.*?)\};", re.DOTALL | re.MULTILINE)
_DEFINE = re.compile(r"^#define\s+(\w+)\s+(\S+)", re.MULTILINE)
_FLAG = re.compile(r"(?:^|(?<=[;{]))\s*([\w-]+)\s*(?=;)")  # 값 없는 속성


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


@dataclass(frozen=True)
class Combo:
    """콤보 하나 — 함께 누르는 자리(키맵 파일 순서 번호)와 그때의 동작 · 켜지는 레이어."""

    positions: frozenset[int]
    binding: Binding
    layers: tuple[str, ...] | None  # None 이면 모든 레이어


@dataclass
class Keymap:
    layers: dict[str, list[Binding]] = field(default_factory=dict)  # 표시 이름 → 칸
    behaviors: dict[str, dict[str, str]] = field(default_factory=dict)  # 이름 → 속성
    sensors: dict[str, list[Binding]] = field(default_factory=dict)  # 레이어 → 롤러
    combos: list[Combo] = field(default_factory=list)
    overrides: dict[str, dict[str, str]] = field(default_factory=dict)  # &mmv { … }
    defines: dict[str, str] = field(default_factory=dict)  # #define 이름 → 값

    @classmethod
    def read(cls, path: Path = KEYMAP) -> Keymap:
        text = _COMMENT.sub("", path.read_text())
        keymap = cls()
        for _node, name, body, sensor in _LAYER.findall(text):
            keymap.layers[name] = _bindings(body)
            keymap.sensors[name] = _bindings(sensor)
        keymap.combos = _combos(text)
        keymap.defines = dict(_DEFINE.findall(text))
        for label, body in _OVERRIDE.findall(text):
            props = {k: " ".join(v.split()) for k, v in _PROP.findall(body)}
            # 값 없는 속성(`quick-release;`)은 빈 값으로 — 있느냐 없느냐만 본다
            props |= {f: "" for f in _FLAG.findall(body)}
            keymap.overrides[label] = props
        for label, body in _NODE.findall(text):
            props = {k: " ".join(v.split()) for k, v in _PROP.findall(body)}
            if "compatible" in props:
                keymap.behaviors[label] = props
        return keymap

    @property
    def order(self) -> list[str]:
        """레이어 이름을 번호 순서로."""
        return list(self.layers)

    def at(self, layer: str, row: int, col: int) -> Binding:
        """줄(0–3 · 4 = 엄지 줄) · 칸(왼쪽부터 0)의 바인딩."""
        cells = self.layers[layer]
        if len(cells) != ROWS * ROW_WIDTH + THUMB_ROW:
            raise ValueError(
                f"{layer} 칸 수가 {ROWS * ROW_WIDTH + THUMB_ROW} 아님: {len(cells)}"
            )
        width = THUMB_ROW if row == ROWS else ROW_WIDTH
        if not (0 <= row <= ROWS and 0 <= col < width):
            raise ValueError(f"없는 자리: 줄 {row} · 칸 {col}")
        return cells[row * ROW_WIDTH + col]

    def resolve(self, active: list[str], row: int, col: int) -> Binding:
        """켜진 레이어들에서 그 자리(줄 · 칸)를 누를 때의 바인딩.

        ZMK 처럼 번호가 높은 켜진 레이어부터 보고, 투명(&trans)이면 아래로 내려간다.
        """
        for layer in sorted(active, key=self.order.index, reverse=True):
            binding = self.at(layer, row, col)
            if not binding.transparent:
                return binding
        raise ValueError(f"켜진 레이어 {active} 모두 투명: 줄 {row} · 칸 {col}")

    def disconnects_slot0(self, binding: Binding) -> bool:
        """그 바인딩이 매크로로 슬롯 0(mbp15) 연결을 끊는가(BT_DISC 0)."""
        props = self.behaviors.get(binding.behavior, {})
        return "BT_DISC 0" in props.get("bindings", "")

    def roller(self, layer: str) -> list[Binding]:
        """그 레이어에서 롤러를 돌릴 때 나가는 동작들(두 방향). 롤러가 없으면 빈 목록."""
        sent: list[Binding] = []
        for b in self.sensors.get(layer, []):
            props = self.behaviors.get(b.behavior, {})
            if props.get("compatible") == '"zmk,behavior-sensor-rotate"':
                sent += _bindings(
                    props["bindings"]
                    .replace(">", " ")
                    .replace("<", " ")
                    .replace(",", " ")
                )
            elif b.behavior == "inc_dec_kp":  # ZMK 기본 동작: 두 방향 각각 &kp
                sent += [Binding("kp", (p,)) for p in b.params]
            else:
                raise ValueError(f"모르는 롤러 동작: &{b.behavior}")
        return sent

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


# 명세의 키 이름 → ZMK 키 코드(왼쪽 · 오른쪽 · 별칭을 모두 같은 키로 본다)
KEYS: dict[str, set[str]] = {
    "Ctrl": {"LCTRL", "RCTRL", "LCTL", "RCTL", "LEFT_CONTROL", "RIGHT_CONTROL"},
    "Shift": {"LSHFT", "RSHFT", "LSHIFT", "RSHIFT", "LEFT_SHIFT", "RIGHT_SHIFT"},
    "Cmd": {"LGUI", "RGUI", "LCMD", "RCMD", "LWIN", "RWIN", "LEFT_GUI", "RIGHT_GUI"},
    "Option": {"LALT", "RALT", "LOPT", "ROPT", "LEFT_ALT", "RIGHT_ALT"},
    "Enter": {"ENTER", "RET", "RETURN"},
    "Space": {"SPACE", "SPC"},
    "Backspace": {"BSPC", "BACKSPACE"},
    "Delete": {"DEL", "DELETE"},
    "F18": {"F18"},
    "Esc": {"ESC", "ESCAPE"},
    "Tab": {"TAB"},
    "`": {"GRAVE"},
    "\\": {"BSLH", "BACKSLASH"},
    ";": {"SEMI", "SEMICOLON"},
    "'": {"SQT", "APOS", "SINGLE_QUOTE", "APOSTROPHE"},
    ",": {"COMMA"},
    ".": {"DOT", "PERIOD"},
    "/": {"FSLH", "SLASH"},
    "↑": {"UP", "UP_ARROW"},
    "↓": {"DOWN", "DOWN_ARROW"},
    "←": {"LEFT", "LEFT_ARROW"},
    "→": {"RIGHT", "RIGHT_ARROW"},
    "~": {"TILDE"},
    "-": {"MINUS"},
    "=": {"EQUAL"},
    "[": {"LBKT", "LEFT_BRACKET"},
    "]": {"RBKT", "RIGHT_BRACKET"},
    "_": {"UNDER", "UNDERSCORE"},
    "+": {"PLUS"},
    "{": {"LBRC", "LEFT_BRACE"},
    "}": {"RBRC", "RIGHT_BRACE"},
    "Home": {"HOME"},
    "End": {"END"},
    "PgUp": {"PG_UP", "PAGE_UP"},
    "PgDn": {"PG_DN", "PAGE_DOWN"},
    "Insert": {"INSERT", "INS"},
    "CapsLock": {"CAPS", "CAPSLOCK", "CLCK"},
    "음소거": {"C_MUTE", "K_MUTE"},
    "재생/정지": {"C_PP", "C_PLAY_PAUSE"},
    "이전 곡": {"C_PREV", "C_PREVIOUS"},
    "다음 곡": {"C_NEXT"},
    "볼륨": {
        "C_VOL_UP",
        "C_VOL_DN",
        "C_VOLUME_UP",
        "C_VOLUME_DOWN",
        "K_VOL_UP",
        "K_VOL_DN",
    },
    **{f"F{n}": {f"F{n}"} for n in range(1, 25)},
    **{c: {c} for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"},
    **{d: {f"N{d}", f"NUMBER_{d}"} for d in "0123456789"},
}
MODIFIERS = KEYS["Ctrl"] | KEYS["Shift"] | KEYS["Cmd"] | KEYS["Option"]
_WRAPPED = re.compile(r"^[LR][CSAG]\(")  # LG(EQUAL) 처럼 수식키를 씌운 코드


def key_name(code: str) -> str | None:
    """ZMK 키 코드를 명세의 키 이름으로. 모르면 None."""
    return next((name for name, codes in KEYS.items() if code in codes), None)


# 수식키를 씌운 코드의 앞 글자(LA · LG …) → 명세의 수식키 이름
_WRAP_NAMES = {"C": "Ctrl", "S": "Shift", "A": "Option", "G": "Cmd"}
_WRAP = re.compile(r"^[LR]([CSAG])\((.+)\)$")

# 키가 아닌 동작 → 명세의 이름
ACTIONS: dict[tuple[str, str], str] = {
    ("mkp", "LCLK"): "마우스 왼 클릭",
    ("mkp", "MCLK"): "마우스 가운데 클릭",
    ("mkp", "RCLK"): "마우스 오른 클릭",
    ("mkp", "MB4"): "마우스 뒤로",
    ("mkp", "MB5"): "마우스 앞으로",
    ("mmv", "MOVE_UP"): "커서 위",
    ("mmv", "MOVE_DOWN"): "커서 아래",
    ("mmv", "MOVE_LEFT"): "커서 왼쪽",
    ("mmv", "MOVE_RIGHT"): "커서 오른쪽",
    ("rgb_ug", "RGB_EFR"): "RGB 효과 뒤로",
    ("rgb_ug", "RGB_OFF"): "RGB 끄기",
    ("rgb_ug", "RGB_ON"): "RGB 켜기",
    ("rgb_ug", "RGB_EFF"): "RGB 효과",
    ("rgb_ug", "RGB_BRI"): "RGB 밝게",
    ("rgb_ug", "RGB_BRD"): "RGB 어둡게",
    ("bt", "BT_CLR"): "지금 슬롯 짝 지우기",
    ("bt", "BT_CLR_ALL"): "모든 슬롯 짝 지우기",
    ("out", "OUT_BLE"): "블루투스 출력",
    ("out", "OUT_USB"): "USB 출력",
    ("out", "OUT_TOG"): "출력 바꾸기",
    ("sys_reset", ""): "리셋",
    ("bootloader", ""): "굽기 모드",
    ("soft_off", ""): "전원 끄기",
    ("rgb_ug", "RGB_SPI"): "RGB 속도 올리기",
}


def describe(binding: Binding) -> str | None:
    """바인딩을 명세의 동작 이름으로. 예: `&kp LA(LEFT)` → "Option+←". 모르면 None."""
    if binding.behavior == "kp" and binding.params:
        code = binding.params[0]
        mods: list[str] = []
        while m := _WRAP.match(code):
            mods.append(_WRAP_NAMES[m.group(1)])
            code = m.group(2)
        inner = key_name(code)
        return "+".join([*mods, inner]) if inner else None
    first = binding.params[0] if binding.params else ""
    return ACTIONS.get((binding.behavior, first)) or ACTIONS.get((binding.behavior, ""))


def bt_slot(binding: Binding) -> str | None:
    """블루투스 슬롯을 바꾸는 바인딩이면 그 슬롯 번호. `&bt BT_SEL 0` · `&bt_away 1`."""
    if binding.behavior == "bt" and binding.params[:1] == ("BT_SEL",):
        return binding.params[1]
    if binding.behavior == "bt_away" and binding.params:
        return binding.params[0]
    return None


def has_modifier(binding: Binding) -> bool:
    """수식키를 보내거나 씌운 &kp 바인딩인가."""
    if binding.behavior != "kp" or not binding.params:
        return False
    code = binding.params[0]
    return code in MODIFIERS or bool(_WRAPPED.match(code))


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
    for n, nth in enumerate(["첫째", "둘째", "셋째", "넷째", "다섯째"], 1):
        spots[f"왼엄지 {nth}"] = (4, n)
        spots[f"오른엄지 {nth}"] = (4, THUMB_ROW - n)
    spots["조이스틱 누름"] = (4, 6)
    return spots


SPOTS = _spots()


_COMBO = re.compile(r"\w+\s*\{([^{}]*)\}", re.DOTALL)


def _block(text: str, start: int) -> str:
    """start 뒤 첫 `{` 부터 짝이 맞는 `}` 까지의 안쪽."""
    i = text.index("{", start)
    depth = 0
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i + 1 : j]
    raise ValueError("닫는 } 가 없음")


def _combos(text: str) -> list[Combo]:
    found: list[Combo] = []
    for m in re.finditer(r"\bcombos\s*\{", text):
        for body in _COMBO.findall(_block(text, m.start())):
            props = {k: " ".join(v.split()) for k, v in _PROP.findall(body)}
            positions = frozenset(
                int(n) for n in props["key-positions"].strip("<>").split()
            )
            layers = props.get("layers")
            found.append(
                Combo(
                    positions,
                    Binding.parse(props["bindings"].strip("<>")),
                    tuple(layers.strip("<>").split()) if layers else None,
                )
            )
    return found


def _bindings(text: str) -> list[Binding]:
    parts = [p.strip() for p in (text or "").split("&") if p.strip()]
    return [Binding.parse("&" + p) for p in parts]


_MOVE = re.compile(r"^MOVE_([XY])\((-?)(\w+)\)$")


def scroll(keymap: Keymap, binding: Binding) -> tuple[str, int] | None:
    """스크롤(&msc MOVE_Y(-ROLL_SCRL))이면 (방향, 속도). 방향은 위 · 아래 · 왼쪽 · 오른쪽.

    ZMK dt-bindings/zmk/pointing.h: SCRL_UP = MOVE_Y(+) · SCRL_DOWN = MOVE_Y(−) ·
    SCRL_LEFT = MOVE_X(−) · SCRL_RIGHT = MOVE_X(+). 속도 이름은 #define 값으로 푼다.
    """
    if binding.behavior != "msc" or len(binding.params) != 1:
        return None
    m = _MOVE.match(binding.params[0])
    if not m:
        return None
    axis, minus, value = m.groups()
    value = keymap.defines.get(value, value)
    way = {("Y", ""): "위", ("Y", "-"): "아래", ("X", "-"): "왼쪽", ("X", ""): "오른쪽"}
    return way[(axis, minus)], int(value)


def read_conf(path: Path = CONF) -> dict[str, str]:
    """conf 파일의 CONFIG_이름=값 줄을 읽는다(주석 줄은 건너뜀). 같은 이름이 또 나오면 뒤가 이긴다."""
    found: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            name, value = line.split("=", 1)
            found[name.strip()] = value.strip()
    return found
