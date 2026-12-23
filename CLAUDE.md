# zmk-eyelash-sofle

동작을 바꿀 때는 `spec-driven` 스킬을 따른다 — 명세 → 시나리오 → Red → 구현 → 깨뜨려 보기.

## 이 저장소의 것

- **명세**: `docs/spec/` — 영역 코드 `THB` 엄지 줄 · `KEY` 기본 배열 · `SYM` SYMBOL · `SYS` SYSTEM과 위험 키 · `LYR` WIN · NAV · `CFG` 설정값. 색인 `00-index.md`.
- **시험**: `uv run pytest -q` — 키맵 · conf 파일을 읽어 대조한다(펌웨어를 돌리지 않음). 짝 검사 · 시나리오 목록 다시 쓰기는 `uv run python -m tools.spectrace`.
  Red · 깨뜨려 보기는 임시 사본으로: `SOFLE_KEYMAP=<사본.keymap> SOFLE_CONF=<사본.conf> uv run pytest -q`. 변이는 반드시 그 레이어 안에서만 바꾼다(다른 레이어를 바꿔 「놓침」처럼 보인 일이 두 번 있었다).
- **커밋 전 시험**: `ln -sf ../../scripts/pre-commit .git/hooks/pre-commit`(클론마다 한 번).
- **빌드 · 굽기**: 로컬 빌드 없음 — push 하면 GitHub Actions 가 uf2 를 만든다. 키맵만 바뀌면 왼쪽만 굽는다(새 오른쪽 uf2 가 이전과 바이트로 같으면).
  한 세션에 여러 번 구웠으면 마지막에 양쪽 `settings_reset` 뒤 다시 굽는다(07-04 · 07-12 짝 정보 꼬임).
- **안전**: ZMK Studio 는 데스크톱 앱만 쓴다(브라우저 연결은 블루투스 · 시리얼을 잡고 놓지 않았다, 07-02 · 07-05). Studio 로 바꾼 것은 키맵 소스로 옮긴다.
