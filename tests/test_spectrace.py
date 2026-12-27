"""명세 ↔ 시나리오 짝 검사기의 시험. 반드시 실패해야 하는 표본부터 넣는다.

원본: spec-driven 스킬 kit. 맨 끝 시험 하나만 이 저장소의 것이다.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.spectrace import check, rewrite

ROOT = Path(__file__).parent.parent
LIST = "<!-- 시나리오 목록 -->\n<!-- /시나리오 목록 -->\n"
INDEX = "# 색인\n\n## 문서 목록\n\n| 파일 | 코드 | 다루는 것 |\n|---|---|---|\n| [01.md](01.md) | `ORD` | 주문 |\n| [90.md](90.md) |  | 판정 모음 |\n"
RULE = "- **ORD-01 [사고규칙] 우리가 번호를 만든다.** 설명\n"
GWT = "    Given 가\n    When 나\n    Then 다\n"
LINK = 'from pytest_bdd import scenarios\n\nscenarios("../features/{}.feature")\n'
FULL = """Feature: 주문
  @ORD-01-성공-1
  Scenario: 된다
    Given 가
    When 나
    Then 다
  @ORD-01-경계-1
  Scenario: 선 위
    Given 가
    When 나
    Then 다
  @ORD-01-실패-1
  Scenario: 안 된다
    Given 가
    When 나
    Then 다
"""


@pytest.fixture
def repo(tmp_path: Path):
    """명세 한 장과 시나리오 한 파일로 된 작은 리포를 만들고 검사한다."""

    def run(
        rules: str = RULE,
        feature: str = FULL,
        status: str = "확정",
        fill: bool = True,
        index: str | None = INDEX,
        link: bool = True,
    ) -> list[str]:
        spec, feat = tmp_path / "spec", tmp_path / "features"
        spec.mkdir(exist_ok=True)
        feat.mkdir(exist_ok=True)
        text = f"# 장\n\n> 상태: **{status}**\n\n{rules}\n{LIST}"
        (spec / "01.md").write_text(text)
        (feat / "a.feature").write_text(feature)
        if link:
            tests = tmp_path / "tests"
            tests.mkdir(exist_ok=True)
            (tests / "test_a.py").write_text(LINK.format("a"))
        if index is not None:
            (spec / "00-index.md").write_text(index)
        if fill:
            rewrite(spec, feat)
        return check(spec, feat)

    return run


def test_짝이_맞으면_통과한다(repo) -> None:
    assert repo() == []


@pytest.mark.parametrize("kind", ["성공", "경계", "실패"])
def test_세_종류_중_하나가_빠지면_잡는다(repo, kind: str) -> None:
    feature = FULL.replace(f"  @ORD-01-{kind}-1\n", "  @ORD-01-나머지\n")
    assert any(f"ORD-01 에 {kind}" in p for p in repo(feature=feature))


def test_없는_이유를_적으면_통과한다(repo) -> None:
    head, tail = FULL.split("  @ORD-01-경계-1\n")
    rest = tail[tail.index("  @ORD-01-실패-1") :]
    feature = head + "  # @ORD-01-경계 없음: 숫자로 갈리지 않는다\n" + rest
    assert repo(feature=feature) == []


def test_이유가_비었으면_잡는다(repo) -> None:
    feature = FULL.replace("@ORD-01-경계-1", "@ORD-01-성공-2")
    feature += "  # @ORD-01-경계 없음:\n"
    assert any("ORD-01 에 경계" in p for p in repo(feature=feature))


def test_명세에_없는_번호를_잡는다(repo) -> None:
    feature = FULL + "  @ORD-99-성공-1\n  Scenario: 유령\n" + GWT
    assert any("ORD-99" in p and "명세에 없는" in p for p in repo(feature=feature))


def test_번호_없는_시나리오를_잡는다(repo) -> None:
    feature = FULL + "  Scenario: 이름표 없음\n" + GWT
    assert any("사례 번호가 없음" in p for p in repo(feature=feature))


def test_엣지_같은_다른_낱말을_잡는다(repo) -> None:
    feature = FULL.replace("@ORD-01-경계-1", "@ORD-01-엣지-1")
    assert any("꼴이 어긋난 태그" in p for p in repo(feature=feature))


def test_사례_번호가_겹치면_잡는다(repo) -> None:
    feature = FULL + "  @ORD-01-성공-1\n  Scenario: 또\n" + GWT
    assert any("겹침" in p for p in repo(feature=feature))


def test_todo_는_시나리오로_세지_않는다(repo) -> None:
    feature = FULL.replace("@ORD-01-실패-1", "@todo @ORD-01-실패-1")
    assert any("ORD-01 에 실패" in p for p in repo(feature=feature))


def test_규칙_번호가_겹치면_잡는다(repo) -> None:
    assert any("겹침" in p for p in repo(rules=RULE + RULE))


def test_규칙_표시_꼴이_어긋나면_잡는다(repo) -> None:
    rules = RULE + "- **ORD-02 꼬리표 없음.** 설명\n"
    assert any("규칙 표시 꼴" in p for p in repo(rules=rules))


def test_없는_규칙을_가리키는_글을_잡는다(repo) -> None:
    assert any("ORD-77" in p for p in repo(rules=RULE + "  (→ ORD-77)\n"))


def test_확정한_장에_결정필요가_남으면_잡는다(repo) -> None:
    rules = RULE + "- **ORD-02 [결정필요] 상한.** 설명\n"
    assert any("ORD-02" in p and "결정필요" in p for p in repo(rules=rules))


def test_기각한_규칙은_시나리오를_요구하지_않는다(repo) -> None:
    assert repo(rules=RULE + "- **ORD-02 [기각→꺼짐] 버린 것.** 설명\n") == []


def test_손으로_규칙은_확인_방법만_요구한다(repo) -> None:
    rule = "- **ORD-02 [문서확인 · 손으로] 실계좌.**\n  {}\n"
    assert repo(rules=RULE + rule.format("확인: 대장이 토스 앱에서 본다")) == []
    assert any("확인:" in p for p in repo(rules=RULE + rule.format("설명")))


def test_초안_장은_시나리오가_없어도_된다(repo) -> None:
    empty = "Feature: 빈 것\n"
    assert repo(feature=empty, status="초안") == []
    assert repo(feature=empty, status="확정") != []


def test_모르는_상태_낱말을_잡는다(repo) -> None:
    assert any("상태" in p for p in repo(status="거의확정"))


def test_목록이_낡으면_잡고_다시_쓰면_풀린다(repo) -> None:
    assert any("목록" in p for p in repo(fill=False))
    assert repo() == []


def test_색인이_없으면_잡는다(repo) -> None:
    assert any("00-index.md 가 없음" in p for p in repo(index=None))


def test_코드_칸이_없으면_잡는다(repo) -> None:
    index = INDEX.replace("| 코드 |", "| 영역 |")
    assert any("「코드」 칸이 없음" in p for p in repo(index=index))


def test_코드가_하나도_없으면_잡는다(repo) -> None:
    index = INDEX.replace("`ORD`", "")
    assert any("모두 비었음" in p for p in repo(index=index))


def test_표에_없는_코드의_규칙을_잡는다(repo) -> None:
    rules = RULE + "- **ENT-01 [대장결정] 표에 없는 영역.** 설명\n"
    assert any("ENT" in p and "문서 목록" in p for p in repo(rules=rules))


def test_표에_없는_코드의_태그를_잡는다(repo) -> None:
    feature = FULL + "  @ENT-01-성공-1\n  Scenario: 다른 영역\n" + GWT
    assert any("ENT" in p and "문서 목록" in p for p in repo(feature=feature))


def test_한국어_키워드_파일을_잡는다(repo) -> None:
    feature = "# language: ko\n기능: 주문\n  @ORD-01-성공-1\n  시나리오: 된다\n    조건 가\n    만약 나\n    그러면 다\n"
    assert any("영어가 아님" in p for p in repo(feature=feature))


@pytest.mark.parametrize("kind", ["Given", "When", "Then"])
def test_Given_When_Then_중_하나가_빠지면_잡는다(repo, kind: str) -> None:
    feature = FULL.replace(f"    {kind} ", "    And ", 1)
    assert any(f"{kind} 가 없음" in p for p in repo(feature=feature))


def test_Given_이_Background_에_있으면_통과한다(repo) -> None:
    body = FULL.replace("    Given 가\n", "").replace(
        "Feature: 주문\n", "Feature: 주문\n  Background:\n    Given 가\n"
    )
    assert repo(feature=body) == []


def test_한_파일에_제목이_같은_시나리오를_잡는다(repo) -> None:
    feature = FULL.replace("Scenario: 선 위", "Scenario: 된다")
    assert any("제목이" in p and "같음" in p for p in repo(feature=feature))


def test_다른_파일이면_제목이_같아도_된다(repo, tmp_path: Path) -> None:
    other = FULL.replace("ORD-01-", "ORD-02-")
    (tmp_path / "features").mkdir(exist_ok=True)
    (tmp_path / "features" / "b.feature").write_text(other)
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_b.py").write_text(LINK.format("b"))
    rules = RULE + "- **ORD-02 [사고규칙] 둘째.** 설명\n"
    assert not any("제목이" in p for p in repo(rules=rules))


def test_시험에_잇지_않은_시나리오_파일을_잡는다(repo) -> None:
    assert any("부르는 시험이 없음" in p for p in repo(link=False))


def test_폴더째_부르면_이은_것으로_본다(repo, tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_all.py").write_text(
        'from pytest_bdd import scenarios\n\nscenarios("../features")\n'
    )
    assert repo(link=False) == []


def test_파일_이름이_든_문자열이어도_pytest_bdd_밖이면_이은_것이_아니다(
    repo, tmp_path: Path
) -> None:
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_x.py").write_text('NAME = "a.feature"\n')
    assert any("부르는 시험이 없음" in p for p in repo(link=False))


@pytest.mark.parametrize(
    "call",
    [
        'scenarios(str(Path(__file__).parent.parent / "features/a.feature"))',
        'scenarios(str(ROOT / "features/a.feature"))',
        "scenario('../features/a.feature', '된다')",
    ],
)
def test_흔한_부르기_꼴을_알아본다(repo, tmp_path: Path, call: str) -> None:
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_y.py").write_text(
        f"from pytest_bdd import scenario, scenarios\n\n{call}\n"
    )
    assert repo(link=False) == []


def test_검사기_자신의_시험_파일은_부르기로_세지_않는다(repo, tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_spectrace.py").write_text(Path(__file__).read_text())
    assert any("부르는 시험이 없음" in p for p in repo(link=False))


def test_주석_처리한_부르기는_이은_것이_아니다(repo, tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests" / "test_z.py").write_text(
        'from pytest_bdd import scenarios\n\n    # scenarios("../features/a.feature")\n'
    )
    assert any("부르는 시험이 없음" in p for p in repo(link=False))


# ── 이 저장소의 것 ──
def test_이_리포의_명세와_시나리오가_짝이_맞는다() -> None:
    assert check(ROOT / "docs/spec", ROOT / "features") == []
