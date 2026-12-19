# CraftGym

Minecraftのテクニックを何度も練習し、上達を確かめるための非公式・オリジナル練習ワールド。

**対象: Minecraft Java Edition 1.21.1 / シングルプレイ / MOD・サーバー不要**

## 遊び方

1. 配布ZIPを展開する。
2. `CraftGym` フォルダ（直下に `level.dat` がある）をMinecraftの `saves` に入れる。
3. ランチャーでJava版 **1.21.1** を起動し、「シングルプレイ」からCraftGymを開く。
4. ロビーのボタンで6つの練習室を選び、各種目・難易度のボタンを押す。
5. 落下系は空中の1ブロックから自分のタイミングで降りる。移動・アスレ系は感圧板から計測開始。
6. MLG・クラッチ・ブリッジ・特殊移動・RTAは成否に応じて結果エリアへ。物理ボタンで再挑戦、種目一覧、成績、ロビーを選ぶ。アスレチックだけは落下失敗時に自動で開始位置に戻り、次の感圧板から再計測する。

チャット入力は不要（緊急時の予備操作として `/trigger cg_exit`、`/trigger cg_stats`、`/trigger cg_retry` を残す）。

## v0.2.0 — 76コース

| 種目 | 収録内容 |
|---|---|
| MLG (19) | 水バケツ3高度、粉雪、ボート、トロッコ、ハシゴ、クモの巣、スライム、足場、ツタ、ハチミツ、パール、ウィンドチャージ、メイス、エリトラ、騎乗、干草、ベッド |
| クラッチ (12) | ブロック3段階、連続、壁、ノックバック、連続ノックバック、ハシゴ、トラップドア、水壁、パール・風チャージ復帰 |
| アスレチック (18) | 総合3段階、4マス、左右シングルネオ、ダブル・トリプル・連続ネオ、頭打ち、ハシゴ、フェンス、鉄格子、トラップドア、チェーン、氷、スライム、短い助走 |
| 特殊移動 (11) | 溶岩ボート、溶岩風チャージ、高所風チャージ、スイレン、ストライダー、パール、氷上ボート、激流、水壁登り、エリトラ、Wind Burst |
| ブリッジ (11) | スピード3段階、ゴッド、テリー、ブリージリー、ムーンウォーク、斜め、上昇、ジャンプ、クラッチ |
| RTA (5) | 溶岩ネザーゲート、高速クラフト、剣・斧、ピグリン交易、パール精度 |

成績は種目・難易度ごとに保存。累計、直近20回成功率、最初の10回との差、連続成功、最高連続、自己ベストを記録。20回以上で暫定ランクを付ける。落下ダメージは有効で、結果に残HPを表示する。練習道具・設置ブロックは再挑戦時に復元する。

## 開発

- Python 3.12（実行時の外部依存なし）
- Java 21 + 公式1.21.1サーバーJAR（配布ワールドを生成する開発時のみ）
- Ruff / mypy / unittest / GitHub Actions

```sh
python -m pip install -r requirements-dev.txt
python -m ruff format --check .
python -m ruff check .
python -m mypy src scripts
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m craftgym.build --version 1.21.1 --output build/craftgym
```

配布ワールド生成（MinecraftのEULAを確認して同意できる場合のみ。公式JARは配布物に含めない）:

```sh
PYTHONPATH=src python scripts/build_world.py \
  --server-jar /path/to/server-1.21.1.jar \
  --version 1.21.1 --work build/world-runtime \
  --output dist/CraftGym-1.21.1-v0.2.0.zip --accept-eula
```

同じ作業ディレクトリの上書きを防ぐため `--work` は新規パスにする。JARのSHA-1は公式配布値と照合する。

実プレイヤー相当のスモークテスト（開発用・Node.js 24）:

```sh
npm ci --prefix integration --ignore-scripts
node integration/smoke.cjs /path/to/server-1.21.1.jar build/world-runtime/CraftGym build/smoke-runtime --accept-eula
```

この検証だけにmineflayerを用いる。公式サーバーだけではプレイヤーのテストができず、手動検証はCIで再現できないため採用。Node依存は独立した `integration/` 内でロックし、生成ワールドにもPythonのビルドにも含めない。サーバーはテスト用コピーをlocalhostに限定して起動し、成功条件のフィクスチャを使う。全ての手動操作を再現するものではない。

GitHub Actionsの **Build standalone world** は手動実行時にEULA同意を明示できる場合にのみ実行する。地形検証とプレイヤースモークテストに成功したZIPがArtifactに作成される。

## 構造・互換性

- `courses.py`: 種目、難易度、配置
- `arenas.py`, `arena_*.py`: 共通ライフサイクルと種目別地形・判定
- `geometry.py`, `world_ui.py`: 地形操作、物理ボタン、練習室
- `game.py`: ロビー、選択、試行の状態遷移
- `stats.py`: 条件別記録・直近20回の計算
- `versions.py`: 確認済み対象バージョン
- `scripts/build_world.py`: 実サーバーによる世界の生成と検証

現在は1.21.1だけをサポートする。バージョンごとにコマンド、データパック仕様、物理挙動を検証し、別々のZIPを作る。別のバージョンで開かないこと。

## 制限

- ソロ専用。バージョンアップは新しいワールドとして展開する。v0.1の記録は自動移行しない（測定条件が変更されたため）。
- バニラの観測可能なブロック・騎乗・アイテム使用・位置・体力を判定する。ブリッジのクリック/スニーク時機などのフォームを認定するものではない。ノックバック、ストライダー等の連続操作には今後さらに厳密な判定が必要。
- ベッド爆破・ドラゴンワンサイクルは別途、本物のエンドのドラゴンの止まり木と再戦リセットが必要なため未実装。
- 練習用サバイバル領域は通常操作を前提とし、競技用の不正防止は未実装。
- 全コースの地形・コマンド生成と代表ケースのサーバー検証を行う。人間による全難易度のプレイフィール、見栄え、成功率の妥当性は要確認。

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.
