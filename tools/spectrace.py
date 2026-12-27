"""명세(docs/spec)의 규칙과 시나리오(features)의 사례 번호가 짝이 맞는지 본다.

pytest-bdd 는 「시나리오 ↔ 코드」만 맞춘다. 이 검사기는 그 앞의 「명세 ↔ 시나리오」를 본다.
규칙은 docs/spec/00-index.md 「검증」 절에 있다. 원본: spec-driven 스킬 kit(2026-12-23).
본보기: nabee-media-server internal/spectrace → equity-trader tools/spectrace.py.

영역 코드(규칙 번호의 앞 글자)는 코드에 박지 않고 00-index.md 「문서 목록」 표의 「코드」 칸에서 읽는다.
표를 못 읽거나 코드가 하나도 없으면 실패한다. 표에 없는 코드의 규칙 · 사례 번호도 실패한다.

실행: python -m tools.spectrace           — 장 끝 시나리오 목록을 다시 쓰고 어긋난 곳을 알린다.
      python -m tools.spectrace --check   — 쓰지 않고 보기만 한다.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gherkin.parser import Parser

INDEX = "00-index.md"
INDEX_SECTION = "## 문서 목록"
CODE_COLUMN = "코드"
KINDS = ("성공", "경계", "실패")
DRAFT, FINAL = "초안", "확정"

STATUS = re.compile(r"^> 상태: \*\*([^*]+)\*\*", re.MULTILINE)
CODE = re.compile(r"`?([A-Z][A-Z0-9]{1,5})`?")
# 영역을 모를 때도 잡히는 꼴 — 표에 없는 코드를 찾는 데 쓴다.
ANY_RULE = re.compile(r"^- \*\*([A-Z][A-Z0-9]{1,5})-\d+")
ANY_CASE = re.compile(rf"^@([A-Z][A-Z0-9]{{1,5}})-\d+-(?:{'|'.join(KINDS)})-\d+$")
LIST_BEGIN, LIST_END = "<!-- 시나리오 목록", "<!-- /시나리오 목록 -->"
LIST_HEAD = (
    "<!-- 시나리오 목록: 기계가 만든다 — 손으로 고치지 말고 "
    "`uv run python -m tools.spectrace` -->"
)


class IndexError_(Exception):
    """00-index.md 에서 영역 코드를 읽지 못했다."""


def read_areas(spec_dir: Path) -> list[str]:
    """00-index.md 「문서 목록」 표의 「코드」 칸에서 영역 코드를 읽는다."""
    path = spec_dir / INDEX
    if not path.exists():
        raise IndexError_(f"{INDEX} 가 없음 — 영역 코드를 읽을 수 없음")
    text = path.read_text()
    if INDEX_SECTION not in text:
        raise IndexError_(f"{INDEX} 에 「{INDEX_SECTION}」 절이 없음")
    section = text.split(INDEX_SECTION, 1)[1].split("\n## ", 1)[0]
    rows = [r for r in section.splitlines() if r.strip().startswith("|")]
    if not rows:
        raise IndexError_(f"{INDEX} 「문서 목록」 에 표가 없음")
    head = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    if CODE_COLUMN not in head:
        raise IndexError_(f"{INDEX} 「문서 목록」 표에 「{CODE_COLUMN}」 칸이 없음")
    col = head.index(CODE_COLUMN)
    areas: list[str] = []
    for row in rows[2:]:  # 머리줄과 구분줄을 건너뛴다
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if col < len(cells):
            areas += [m[1] for m in CODE.finditer(cells[col]) if m[1] not in areas]
    if not areas:
        raise IndexError_(
            f"{INDEX} 「문서 목록」 표의 「{CODE_COLUMN}」 칸이 모두 비었음"
        )
    return areas


@dataclass(frozen=True)
class Patterns:
    """영역 코드로 만든 정규식 묶음."""

    areas: tuple[str, ...]

    @property
    def _a(self) -> str:
        return "|".join(self.areas)

    @property
    def rule(self) -> re.Pattern[str]:
        return re.compile(rf"^- \*\*((?:{self._a})-\d+) \[([^\]]+)\] (.*)")

    @property
    def rule_like(self) -> re.Pattern[str]:
        return re.compile(rf"^- \*\*(?:{self._a})-")

    @property
    def reference(self) -> re.Pattern[str]:
        return re.compile(rf"\b(?:{self._a})-\d+")

    @property
    def case(self) -> re.Pattern[str]:
        return re.compile(rf"^@((?:{self._a})-\d+)-({'|'.join(KINDS)})-\d+$")

    @property
    def case_like(self) -> re.Pattern[str]:
        return re.compile(rf"^@(?:{self._a})")

    @property
    def waiver(self) -> re.Pattern[str]:
        return re.compile(
            rf"^#\s*@((?:{self._a})-\d+)-({'|'.join(KINDS)}) 없음:\s*(\S.*)$"
        )


def patterns(spec_dir: Path) -> Patterns:
    return Patterns(tuple(read_areas(spec_dir)))


@dataclass(frozen=True)
class Rule:
    """명세의 규칙 하나."""

    id: str
    label: str  # 꼬리표(사고규칙 · 결정필요 …)
    title: str
    body: str  # 다음 규칙·제목 전까지의 글 전체
    file: str
    final: bool  # 확정한 장에 있는가

    @property
    def needs_cases(self) -> bool:
        """세 종류의 시나리오를 갖춰야 하는가."""
        return self.final and "손으로" not in self.label and "기각" not in self.label


@dataclass(frozen=True)
class Scenario:
    """시나리오 하나."""

    title: str
    tags: tuple[str, ...]
    where: str
    steps: frozenset[str] = (
        frozenset()
    )  # 갖춘 키워드: Given · When · Then (Background 포함)

    @property
    def todo(self) -> bool:
        return "@todo" in self.tags

    def cases(self, p: Patterns) -> list[tuple[str, str]]:
        """(규칙 번호, 종류) 목록."""
        found = (p.case.match(t) for t in self.tags)
        return [(m[1], m[2]) for m in found if m]


def read_rules(spec_dir: Path, p: Patterns) -> tuple[list[Rule], list[str]]:
    """모든 장에서 규칙을 읽는다. 장 끝 목록 안은 읽지 않는다."""
    rules: list[Rule] = []
    problems: list[str] = []
    for path in sorted(spec_dir.glob("*.md")):
        text = path.read_text()
        found = STATUS.search(text)
        status = found[1] if found else DRAFT
        if status not in (DRAFT, FINAL):
            problems.append(
                f"{path.name} 의 상태 「{status}」 는 초안·확정 중 하나여야 함"
            )
        lines = text.split(LIST_BEGIN)[0].splitlines()
        for i, line in enumerate(lines):
            if (m := ANY_RULE.match(line)) and m[1] not in p.areas:
                problems.append(
                    f"{path.name}:{i + 1} 규칙 코드 {m[1]} 가 {INDEX} 「문서 목록」 에 없음"
                )
                continue
            if not p.rule_like.match(line):
                continue
            m = p.rule.match(line)
            if not m:
                problems.append(f"{path.name}:{i + 1} 규칙 표시 꼴이 어긋남: {line}")
                continue
            end = i + 1
            while end < len(lines) and not re.match(r"- |#", lines[end]):
                end += 1
            rules.append(
                Rule(
                    id=m[1],
                    label=m[2],
                    title=m[3].split("**")[0].strip(),
                    body="\n".join(lines[i:end]),
                    file=path.name,
                    final=status == FINAL,
                )
            )
    return rules, problems


STEP = {
    "Context": "Given",
    "Action": "When",
    "Outcome": "Then",
}  # And · But 는 앞 키워드를 잇는다


def _kinds(steps: list[Any]) -> frozenset[str]:
    return frozenset(STEP[s["keywordType"]] for s in steps if s["keywordType"] in STEP)


def _walk(
    children: list[Any],
    inherited: tuple[str, ...],
    file: str,
    background: frozenset[str] = frozenset(),
) -> list[Scenario]:
    out: list[Scenario] = []
    for child in children:
        if "background" in child:
            background |= _kinds(child["background"]["steps"])
    for child in children:
        if "rule" in child:
            tags = inherited + tuple(t["name"] for t in child["rule"]["tags"])
            out += _walk(child["rule"]["children"], tags, file, background)
        elif "scenario" in child:
            s = child["scenario"]
            tags = inherited + tuple(t["name"] for t in s["tags"])
            steps = background | _kinds(s["steps"])
            out.append(
                Scenario(s["name"], tags, f"{file}:{s['location']['line']}", steps)
            )
    return out


def read_features(
    feature_dir: Path, p: Patterns
) -> tuple[list[Scenario], set[tuple[str, str]], list[str]]:
    """시나리오 전부와, 「없음: 이유」로 면제한 (규칙, 종류)와, 영어 키워드가 아닌 파일을 읽는다."""
    scenarios: list[Scenario] = []
    waived: set[tuple[str, str]] = set()
    problems: list[str] = []
    for path in sorted(feature_dir.glob("**/*.feature")):
        doc = Parser().parse(path.read_text())
        for comment in doc["comments"]:
            if m := p.waiver.match(comment["text"].strip()):
                waived.add((m[1], m[2]))
        if feature := doc.get("feature"):
            if feature["language"] != "en":
                problems.append(
                    f"{path.name} 키워드가 영어가 아님(language: {feature['language']}) — "
                    "Feature · Scenario · Given · When · Then 으로 쓰고 「# language:」 줄을 뺄 것"
                )
            tags = tuple(t["name"] for t in feature["tags"])
            found = _walk(feature["children"], tags, path.name)
            first: dict[str, str] = {}
            for s in found:
                # pytest-bdd 는 제목이 같은 시나리오를 하나만 돌리고 나머지를 말없이 버린다
                if s.title in first:
                    problems.append(
                        f"{s.where} 「{s.title}」 제목이 {first[s.title]} 와 같음 — pytest-bdd 가 하나만 돌린다"
                    )
                first.setdefault(s.title, s.where)
            scenarios += found
    return scenarios, waived, problems


def _render(text: str, file: str, rules: list[Rule], scenarios: list[Scenario]) -> str:
    """장 끝 목록만 새로 만든 글. 목록 자리가 없으면 그대로 돌려준다.

    목록 머리줄에 이미 적힌 실행 명령은 그대로 둔다(저장소마다 다를 수 있다).
    """
    if LIST_BEGIN not in text or LIST_END not in text:
        return text
    before, rest = text.split(LIST_BEGIN, 1)
    old_head = (LIST_BEGIN + rest).splitlines()[0]
    head = old_head if old_head.startswith(LIST_BEGIN + ":") else LIST_HEAD
    lines = [head, ""]
    for rule in (r for r in rules if r.file == file):
        manual = " · 손으로" if "손으로" in rule.label else ""
        lines.append(f"- **{rule.id}**{manual} {rule.title}")
        for s in scenarios:
            tags = [t[1:] for t in s.tags if t.startswith(f"@{rule.id}-")]
            if tags:
                todo = " (@todo — 돌지 않음)" if s.todo else ""
                lines.append(f"  - `{' '.join(tags)}` {s.title}{todo}")
    after = text.split(LIST_END)[1]
    return before + "\n".join(lines) + "\n\n" + LIST_END + after


def rewrite(spec_dir: Path, feature_dir: Path) -> list[str]:
    """장 끝 목록을 다시 쓰고, 바뀐 파일 이름을 돌려준다. 영역 코드를 못 읽으면 쓰지 않는다."""
    try:
        p = patterns(spec_dir)
    except IndexError_:
        return []
    rules, _ = read_rules(spec_dir, p)
    scenarios, _, _ = read_features(feature_dir, p)
    changed: list[str] = []
    for path in sorted(spec_dir.glob("*.md")):
        text = path.read_text()
        new = _render(text, path.name, rules, scenarios)
        if new != text:
            path.write_text(new)
            changed.append(path.name)
    return changed


# pytest-bdd 시험 파일에서 scenarios("…") · scenario("…") 의 첫 문자열. str(ROOT / "x") 꼴도 받는다
CALL = re.compile(r"""\bscenarios?\(\s*(?:str\()?[^"'\n]*?["']([^"']+)["']""")
# 줄 전체가 주석인 줄 — 주석 처리한 scenarios(…) 를 부른 것으로 세지 않는다
COMMENT = re.compile(r"^[ \t]*#.*$", re.MULTILINE)
SKIP_DIRS = {"node_modules", "site-packages", "__pycache__", "venv"}
SELF = {
    "spectrace.py",
    "test_spectrace.py",
}  # 검사기 자신의 시험은 표본 문자열에 scenarios(…) 를 담고 있다


def _calls(root: Path) -> list[str]:
    """root 아래 pytest-bdd 를 쓰는 .py 의 scenarios() 인자 문자열들. 숨은 폴더 · 설치 폴더는 건너뛴다."""
    found: list[str] = []
    for path in sorted(root.rglob("*.py")):
        parts = path.relative_to(root).parts[:-1]
        if any(x.startswith(".") or x in SKIP_DIRS for x in parts):
            continue
        if path.name in SELF:
            continue
        text = path.read_text(errors="ignore")
        if "pytest_bdd" in text:
            found += CALL.findall(COMMENT.sub("", text))
    return found


def unlinked(feature_dir: Path, root: Path) -> list[str]:
    """어느 시험도 부르지 않는 .feature 파일. 파일 이름으로 부르거나, 그 파일이 든 폴더를 부르면 이은 것으로 본다."""
    calls = [c.rstrip("/") for c in _calls(root)]
    problems: list[str] = []
    for path in sorted(feature_dir.glob("**/*.feature")):
        rel = path.relative_to(feature_dir.parent).as_posix()
        dirs = {
            d.as_posix()
            for d in path.relative_to(feature_dir.parent).parents
            if d.as_posix() != "."
        }
        hit = any(
            (c == path.name or c.endswith("/" + path.name) or c.endswith(rel))
            or (
                not c.endswith(".feature")
                and any(c == d or c.endswith("/" + d) for d in dirs)
            )
            for c in calls
        )
        if not hit:
            problems.append(
                f'{rel} 를 부르는 시험이 없음 — pytest-bdd 시험에서 scenarios("…/{path.name}") 로 이을 것'
                "(파일 이름을 문자열로 적어야 검사기가 알아본다)"
            )
    return problems


def check(spec_dir: Path, feature_dir: Path, root: Path | None = None) -> list[str]:
    """어긋난 곳을 모두 돌려준다. 비어 있으면 통과.

    root 는 시험 코드를 찾을 곳 — 주지 않으면 features 폴더의 부모(저장소 루트). 시험 폴더 이름은 정하지 않는다.
    """
    try:
        p = patterns(spec_dir)
    except IndexError_ as e:
        return [str(e)]
    rules, problems = read_rules(spec_dir, p)
    scenarios, waived, feature_problems = read_features(feature_dir, p)
    problems += feature_problems
    problems += unlinked(feature_dir, root or feature_dir.parent)
    by_id: dict[str, Rule] = {}
    for rule in rules:
        if rule.id in by_id:
            problems.append(f"{rule.file} 규칙 {rule.id} 가 겹침")
        by_id[rule.id] = rule

    covered: set[tuple[str, str]] = set()
    seen: dict[str, str] = {}
    for s in scenarios:
        if not s.cases(p):
            problems.append(f"{s.where} 「{s.title}」 에 사례 번호가 없음")
        if not s.todo and (missing := [k for k in STEP.values() if k not in s.steps]):
            problems.append(
                f"{s.where} 「{s.title}」 에 {' · '.join(missing)} 가 없음(Given 은 Background 에 있어도 된다)"
            )
        for tag in s.tags:
            if (m := ANY_CASE.match(tag)) and m[1] not in p.areas:
                problems.append(
                    f"{s.where} 태그 {tag} 의 코드 {m[1]} 가 {INDEX} 「문서 목록」 에 없음"
                )
            elif p.case_like.match(tag) and not p.case.match(tag):
                problems.append(f"{s.where} 꼴이 어긋난 태그 {tag}")
            elif p.case.match(tag):
                if tag in seen:
                    problems.append(f"{s.where} {tag} 가 {seen[tag]} 와 겹침")
                seen[tag] = s.where
        for rule_id, kind in s.cases(p):
            if rule_id not in by_id:
                problems.append(f"{s.where} {rule_id} 는 명세에 없는 번호")
            if not s.todo:
                covered.add((rule_id, kind))
    for rule_id, _ in sorted(waived):
        if rule_id not in by_id:
            problems.append(f"「없음」 표시의 {rule_id} 는 명세에 없는 번호")

    for rule in rules:
        if rule.final and "결정필요" in rule.label:
            problems.append(f"{rule.file} 확정한 장인데 {rule.id} 가 결정필요로 남음")
        if "손으로" in rule.label and "확인:" not in rule.body:
            problems.append(f"{rule.file} {rule.id} 는 손으로인데 「확인:」 이 없음")
        if rule.needs_cases:
            for kind in KINDS:
                if (rule.id, kind) not in covered | waived:
                    problems.append(
                        f"{rule.file} {rule.id} 에 {kind} 시나리오가 없고 이유도 없음"
                    )

    for path in sorted(spec_dir.glob("*.md")):
        text = path.read_text()
        for ref in sorted(set(p.reference.findall(text)) - set(by_id)):
            problems.append(f"{path.name} 가 가리키는 {ref} 는 명세에 없는 번호")
        final = any(r.final for r in rules if r.file == path.name)
        if final and (LIST_BEGIN not in text or LIST_END not in text):
            problems.append(f"{path.name} 확정한 장에 시나리오 목록 자리가 없음")
        if _render(text, path.name, rules, scenarios) != text:
            problems.append(f"{path.name} 시나리오 목록이 낡음 — 다시 쓸 것")
    return problems


def main() -> int:
    """목록을 다시 쓰고(--check 면 쓰지 않고) 어긋난 곳을 출력한다. 하나라도 있으면 1."""
    root = Path(__file__).parent.parent
    dirs = (root / "docs/spec", root / "features")
    if "--check" not in sys.argv:
        for name in rewrite(*dirs):
            print(f"다시 씀: {name}")
    problems = check(*dirs)
    for problem in problems:
        print(f"어긋남: {problem}")
    print(f"어긋난 곳 {len(problems)}건")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
