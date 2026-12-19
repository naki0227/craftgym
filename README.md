# CraftGym

Minecraftのテクニックを何度も練習し、上達を確かめるための非公式・オリジナル練習ワールド。

**対象: Minecraft Java Edition 1.21.1 / シングルプレイ / MOD・サーバー不要**

## 遊び方

1. 配布ZIPを展開する。
2. `CraftGym` フォルダ（直下に `level.dat` がある）をMinecraftの `saves` に入れる。
3. ランチャーでJava版 **1.21.1** を起動し、「シングルプレイ」からCraftGymを開く。
4. チャット（Tキー）の練習メニューで難易度を選ぶか、ロビーの色付きパッドに乗る（初級）。
5. 成否が判定されると短い間隔で自動リトライ。道具と設置ブロックが自動でリセットされる。

チャットコマンド（チートやOP不要）:

| コマンド | 動作 |
|---|---|
| `/trigger cg_menu` | 練習メニュー |
| `/trigger cg_stats` | 選択中／最後に選んだ条件の成績 |
| `/trigger cg_retry` | 練習を失敗として終了して再挑戦 |
| `/trigger cg_exit` | ロビーに戻る（途中の試行は記録しない） |

## v0.1.0 — prototype

| 種目 | 初級 / 中級 / 上級 |
|---|---|
| 水バケツMLG | 落下高度 12 / 30 / 55ブロック |
| 壁クラッチ | 壁からの初期距離を3段階 |
| アスレチック | 空白 1 / 2 / 3ブロック、3連続ジャンプ |
| ブリッジ | 空白 8 / 12 / 16ブロック |

成績は種目・難易度ごとにワールド内のscoreboardに保存。累計、直近20回の成功率、最初の10回との差、連続成功、最高連続、成功時の最短時間を記録する。20回以上で暫定ランクを付ける。ランク基準は今後の実プレイで調整する。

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
  --output dist/CraftGym-1.21.1-v0.1.0.zip --accept-eula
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
- `arenas.py`: 地形、アイテム、成功・失敗判定
- `game.py`: ロビー、選択、試行の状態遷移
- `stats.py`: 条件別記録・直近20回の計算
- `versions.py`: 確認済み対象バージョン
- `scripts/build_world.py`: 実サーバーによる世界の生成と検証

現在は1.21.1だけをサポートする。バージョンごとにコマンド、データパック仕様、物理挙動を検証し、別々のZIPを作る。別のバージョンで開かないこと。

## 制限

- v0.1.0はソロ用。マルチプレイ、ノックバッククラッチ、PvP、特殊移動、詳細な失敗原因、グラフ、世界ランキングは未実装。
- 落下死亡を防ぐため落下ダメージを無効化した独立練習環境。水や配置ブロックへの着地を判定する。落下ダメージ自体を評価するモードは未実装。
- 練習用のサバイバル領域は通常操作を前提にする。意図的な破壊やチートに対する競技用防止機構は実装していない。
- 手作業による全難易度のプレイフィール、見栄え、成功率の妥当性は要確認。

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.
