# 作業報告 v0.2.2

実測日時: 2026年12月19日 15時31分29秒 JST

## 目的・再現
連続頭打ちジャンプ（c44）の想定直進ルートが成立するようにする。v0.2.1は初段の空白が2ブロック、後続は1ブロックで、初段のジャンプ中に天井の手前側の垂直面に衝突して前進速度が落ちた。公式1.21.1サーバーで通常入力を使い、10通りの踏み切りを試して全て初段失敗。全ての操作・経路が数学的に不可能という意味ではない。

## 変更と設計
- src/craftgym/arena_courses.py: 初段空白も1ブロックにそろえ、天井を助走区間まで3ブロック延長。天井下から踏み切れる状態にする。他のコース、成否判定、ゲーム物理、既存IDは変更なし。
- tests/test_parkour_layout.py: 6個の1ブロック空白と連続天井を検証。修正前に再現失敗、修正後に成功。
- integration/smoke.cjs: 物理ボタンでc44を選択し、感圧板から通常の前進・ダッシュ・ジャンプ入力だけで6区間を走破。成績1回/1成功と再起動後の保存を検査。進行中の転移やブロック変更はなし。
- README.md、TODO.md、世界生成Workflow: 配布版名と検証内容を更新。依存追加なし。

## 検証
- python -m ruff format --check . / python -m ruff check . / python -m mypy src scripts / node --check integration/smoke.cjs / node --check integration/fall-smoke.cjs: 成功。
- PYTHONPATH=src python -m unittest discover -s tests -v: 15件成功。PYTHONPATH=src python -m craftgym.build --version 1.21.1 --output build/craftgym-v022: 成功。
- PYTHONPATH=src python scripts/build_world.py --server-jar ../.runtime/server.jar --work build/world-v022 --output dist/CraftGym-1.21.1-v0.2.2.zip --accept-eula: 全77コース生成・確認、ZIP構造・整合性チェック成功。
- NODE_PATH=（開発用Node依存ディレクトリ） node integration/smoke.cjs ../.runtime/server.jar build/world-v022/CraftGym build/smoke-v022 --accept-eula: SMOKE_DONE。c44の6回のジャンプ・1回/1成功と再起動後の記録確認。既存の落下系・アスレチックの代表検査も通過。
- 旧版コピー上の修正候補も通常移動入力で4回成功。人間による実クライアント操作および他全コースの実技は未確認。
- GitHub Actions: 旧HEADのQualityは成功。新HEADのQualityはpush後に確認する。手動世界生成Workflowは未実行（EULA同意が必要）。

## 影響・rollback
修正はc44の初段地形と説明のみ。別ZIPとして配布し、旧版の成績は移行しない。必要なら修正コミットをrevertし、旧ZIPを使用できる。

## 次回
README.md・TODO.md・tests/test_parkour_layout.py・integration/smoke.cjsを確認し、上記の品質チェックを実行。頭打ちを人間の操作で試遊し、他のコースを含む全77コースの初段・連続移動も実技で確認する。高高度ボート・上級クラッチなどの既存要確認項目はTODO参照。
