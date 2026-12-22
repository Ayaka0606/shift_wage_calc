cat << 'EOF' > ~/ros2_ws/src/shift_wage_calc/README.md
# shift_wage_calc
![test](https://github.com/Ayaka0606/shift_wage_calc/actions/workflows/test.yml/badge.svg)

アルバイトのシフト開始時刻, 終了時刻, 時給から, 休憩時間と深夜割増を考慮した給与を計算する ROS 2 パッケージです.

## 機能・トピック
- ノード名: `wage_calculator`
- Subscribe: `/shift_input` (`std_msgs/msg/String`)
  - 入力形式: `"開始時刻 終了時刻 時給"` (例: `"18:00 23:00 1200"`)
- Publish: `/wage_result` (`std_msgs/msg/String`)
  - 出力形式: `"normal=X.XXh, night=X.XXh, break=XXm, total=XXXXJPY"`

## 計算ルール
- 開始時刻より終了時刻が前, または同じ場合は日跨ぎとして扱います (`18:00 18:00` は 24 時間).
- 法定休憩: 拘束時間が 6 時間超で 45 分, 8 時間超で 60 分を通常時間から差し引きます.
- 深夜割増: 22:00 から翌 05:00 の時間帯を 1.25 倍で計算します.

## 動作環境
- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Python 3.12.3

## インストール
```bash
$ cd ~/ros2_ws/src
$ git clone [https://github.com/Ayaka0606/shift_wage_calc.git](https://github.com/Ayaka0606/shift_wage_calc.git)
$ cd ~/ros2_ws
$ colcon build --packages-select shift_wage_calc
$ source install/setup.bash

## 使い方
2 つの端末を開いて操作します.

### 1. ノードを起動する (端末 1)
```bash
$ ros2 run shift_wage_calc wage_calculator
```

### 2. シフト情報を送信する (端末 2)
```bash
$ ros2 topic pub --once /shift_input std_msgs/msg/String "{data: '18:00 23:00 1200'}"
```

### 実行例
端末 2 で上記コマンドを送信すると, 端末 1 に以下のように表示されます.
```text
[INFO] [1797957573.856379488] [wage_calculator]: wage_calculator node started.
[INFO] [1797957592.483360835] [wage_calculator]: Input: "18:00 23:00 1200" -> Output: "normal=4.00h, night=1.00h, break=0m, total=6300JPY"
```

## テスト
GitHub Actions (`ros:jazzy-ros-base-noble`) およびローカル環境で以下を確認しています.
- 計算ロジックの単体テスト (6 件)
- トピック通信テスト (1 件)
- `flake8`, `pep257`, `copyright` のチェック (3 件)

## ライセンス・謝辞
- このソフトウェアパッケージは, 3 条項 BSD ライセンスの下, 再頒布および使用が許可されます.
- `test/` ディレクトリ内の自動生成ファイル (`test_copyright.py`, `test_flake8.py`, `test_pep257.py`) は Apache-2.0 です.
- このパッケージの構成は, 下記の講義資料を参考に作成しました.
  - [https://github.com/tarolab-cit/lectures/tree/main/robosys2026](https://github.com/tarolab-cit/lectures/tree/main/robosys2026)
- 著作権: © 2026 Ayaka Wakida
