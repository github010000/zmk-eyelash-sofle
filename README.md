# Sofle

- [中文](README.md)
- [English](README_EN.md)

## 更新列表

- 2024/12/21
  1. 增加zmk-studio支持（只需要刷新左手即可使用）。
- 2024/10/24
  1. 修改供电模式，功耗降低。
  2. 修正RGB供电自动关闭的功能。
- 2025/3/30 增加睡眠进入时间1小时  增加防抖时间 优化睡眠后功耗 
- 2025/8/22
  1. 更新了soft off。当您同时按下 Q、S 和 Z 键并按住 2 秒钟时，键盘将进入深度睡眠状态，无法通过按键唤醒。携带外出时可以使用此功能。激活方式为按一次复位开关。
  2. 这个月，我还更新了矮轴版本sofle和corne的外壳。框架和底板加厚了，复位开关的开口也进行了调整，可以轻松按下复位开关。目前，我们仍在构思如何设计带有倾斜支架的外壳。如果您仔细检查过 PCB，您会注意到有用于扩展 IO 的预留接口。不知道有没有人能够使用它们，我会尝试一下！
  3. 右侧键盘屏幕上的GIF动画被移除，这将显著降低右侧键盘的功耗。

> 如果您的键盘于2025年8月22之前更新，请更新最新的固件。
>

## 联系我

如需3D打印的模型文件或者键盘有任何异常和故障，请联系380465425@qq.com

## Sofle键位图

![Sofle键位图](keymap-drawer/eyelash_sofle.svg)


## 키맵 그림을 내 Mac 에서 그리기 (2026-12-22)

push 하면 GitHub Actions(`draw.yml`)가 `keymap-drawer/eyelash_sofle.svg` 를 다시 그린다. 일부 레이어만 따로 그리거나 push 전에 보고 싶을 때는 이 Mac 에서 직접 그린다.

```sh
# 도구 설치 — 가상환경(venv)에 keymap-drawer 를 깐다(brew 쓰지 않음). 버전 고정이 필요하다(아래 설명)
python3 -m venv ~/.local/kd && ~/.local/kd/bin/pip install keymap-drawer "tree-sitter<0.25" "tree-sitter-devicetree<0.15"

# 1) 키맵 → 레이어별 키 배치(yaml). push 전 키맵 수정을 반영할 때만
~/.local/kd/bin/keymap -c keymap_drawer.config.yaml parse -c 10 -z config/eyelash_sofle.keymap > keymap-drawer/eyelash_sofle.yaml

# 2) 그리기 — 리포 최상위에서
~/.local/kd/bin/keymap -c keymap_drawer.config.yaml draw keymap-drawer/eyelash_sofle.yaml \
  -j config/eyelash_sofle.json -s QWERTY SYMBOL SYSTEM > 그림.svg
```

- **`-j config/eyelash_sofle.json` 을 꼭 넣는다** — 키의 물리 위치. 빼면 키보드 이름(`eyelash_sofle`)으로 ZMK 공식 목록에서 찾는데, 이 키보드는 거기 없어 「physical layout … could not be found」 로 실패한다. `-d boards/arm/eyelash_sofle/eyelash_sofle-layouts.dtsi` 로 줘도 된다(같은 정보).
- **버전 고정 이유**(12-22 실측 · keymap-drawer 0.21.0): 그냥 깔면 tree-sitter 0.27 이 들어와 parse 와 `-d` 가 `'tree_sitter.Language' object has no attribute 'query'` 로 실패한다. tree-sitter 만 0.24 이하로 내리면 이번엔 `Incompatible Language version 15` — tree-sitter-devicetree 도 0.14 로 내려야 한다. 고정한 뒤 parse 결과가 커밋된 yaml 과 6개 레이어·콤보 모두 같았다(줄 모양만 다름 — `-c 10` 은 줄마다 묶는다).
- `-s` 뒤에 그릴 레이어 이름(QWERTY · SYMBOL · SYSTEM · WIN · NAV · STUDIO3). 빼면 전부.
- PNG 가 필요하면 Brave 헤드리스로 svg 를 감싼 html 을 캡처했다(`--headless=new --force-device-scale-factor=2 --window-size=1004,1221 --screenshot=그림.png`). cairosvg 는 libcairo 가 없어 실패.
