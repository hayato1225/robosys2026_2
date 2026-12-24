# robosys2026_2

[![test](https://github.com/hayato1225/robosys2026_2/actions/workflows/test.yml/badge.svg)](https://github.com/hayato1225/robosys2026_2/actions/workflows/test.yml)

センサーなどから受け取った数値（`Float64`）の直近10件を保持し、平均・分散・最大値・最小値を計算してログ出力およびトピック配信する ROS 2 パッケージです。

生のセンサー値をそのまま使うのではなく、移動区間のばらつきや異常値の把握、後続ノードでの簡易監視などに利用できます。

## ノードとトピック仕様

- **ノード名**: `sensor_stats`
- **実行ファイル名**: `sensor_stats`

### Subscribed Topics

| トピック名 | 型 | 説明 |
| --- | --- | --- |
| `sensor_value` | `std_msgs/msg/Float64` | 入力する数値データ（キューサイズ: 10） |

### Published Topics

| トピック名 | 型 | 説明 |
| --- | --- | --- |
| `sensor_mean` | `std_msgs/msg/Float64` | 直近データの平均値（キューサイズ: 10） |
| `sensor_variance` | `std_msgs/msg/Float64` | 直近データの分散（母分散・キューサイズ: 10） |
| `sensor_max` | `std_msgs/msg/Float64` | 直近データの最大値（キューサイズ: 10） |
| `sensor_min` | `std_msgs/msg/Float64` | 直近データの最小値（キューサイズ: 10） |

※ トピック名は相対名で定義されているため、デフォルト名前空間では `/sensor_value`・`/sensor_mean` などの名前になります。

### 動作仕様

- 直近 **10件**（`window_size = 10`）の値をスライディングウィンドウとして保持し、11件目以降は古い値から削除されます。
- `NaN`・`inf`・`-inf` などの非有限値は `math.isfinite()` により無視され、保持データの更新・ログ出力・配信は行われません。
- 分散は、保持しているデータ数 `N` で割る**母分散**で計算します。
- 極端に大きい値（例: `1.0e+200`）が入力された場合、例外で停止しませんが、分散の計算結果が `inf` になることがあります。
- 有効な値を受信するたびに、統計値を計算してログ（`INFO`）に出力し、各トピックへ配信します。

## 必要な環境・依存関係

- 動作確認環境: `Ubuntu 24.04.5 LTS` / `ROS 2 jazzy`
- Python 3
- ROS 2 パッケージ:
  - `rclpy`
  - `std_msgs`

## インストール

ROS 2 ワークスペースの `src` ディレクトリにクローンしてビルドします。

```bash
$ cd ~/ros2_ws/src
$ git clone [https://github.com/hayato1225/robosys2026_2.git](https://github.com/hayato1225/robosys2026_2.git)
$ cd ~/ros2_ws
$ colcon build --packages-select robosys2026_2
$ source install/setup.bash
```

## 使い方

### 1. ノードの起動

端末1でノードを起動します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run robosys2026_2 sensor_stats
```

### 2. 出力トピックの確認（任意）

別の端末（端末2）で、配信されるトピックを確認できます。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /sensor_mean
```

（同様に `/sensor_variance`・`/sensor_max`・`/sensor_min` も確認できます。）

### 3. 入力データの送信

別の端末（端末3）から数値を送信します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 10.0}"
$ ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 20.0}"
```

### 実行結果の例

上のコマンドで `10.0` と `20.0` を順番に送信すると、端末1に次のようなログが出力されます。

```text
[INFO] [...] [sensor_stats]: values: [10.0]
[INFO] [...] [sensor_stats]: mean: 10.0
[INFO] [...] [sensor_stats]: variance: 0.0
[INFO] [...] [sensor_stats]: max: 10.0
[INFO] [...] [sensor_stats]: min: 10.0
[INFO] [...] [sensor_stats]: values: [10.0, 20.0]
[INFO] [...] [sensor_stats]: mean: 15.0
[INFO] [...] [sensor_stats]: variance: 25.0
[INFO] [...] [sensor_stats]: max: 20.0
[INFO] [...] [sensor_stats]: min: 10.0
```

また、端末2の `/sensor_mean` には `data: 10.0`、`data: 15.0` が順番に配信されます。

## テスト

`test/test.bash` で以下の動作を検証できます。

- パッケージのビルドとノード起動
- 出力トピック（`/sensor_mean`・`/sensor_variance`・`/sensor_max`・`/sensor_min`）の受信確認
- ログ出力による統計値（`10.0`・`20.0`）の確認
- 非有限値（`.nan`・`.inf`・`-.inf`）の無視
- 直近10件のスライディングウィンドウの動作
- 極端に大きい値（`1.0e+200`）の入力後にノードが停止せず、`variance: inf` を出力して次の入力を処理できること

```bash
$ ~/ros2_ws/src/robosys2026_2/test/test.bash
```

最後に `OK` と表示され、終了ステータスが `0` になれば成功です。

## 参考

- パッケージ構成・テストスクリプト・GitHub Actions・ライセンス表記の形式は、講義資料（ロボットシステム学）を参考にしました。
- ノード本体（`robosys2026_2/status.py`）の統計計算・配信処理は自作です。

## 著作権・ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- 詳細は [LICENSE](./LICENSE) ファイルを参照してください。

© 2026 TSUKADA HAYATO
