# 作業報告 v0.1.0

実測日時: 2026年12月19日 13時52分30秒 JST

## 目的
Java版の通常の配布マップで、反復練習と成長の確認を可能にする。初期対象は1.21.1。

## 変更
- CI初期コミットと機能コミットを分離。Python 3.12、Ruff、mypy、unittest、ビルド。
- `src/craftgym/`: 4種目×3条件、共通状態機械、ロビー、失敗・成功時のリトライ、条件別成績。
- `scripts/build_world.py`: 公式JARのハッシュ確認、隔離したワールド生成、12コースの地形検査、ZIP検査。
- `integration/`: Mineflayerによるテストプレイヤーを使用したローカル検証。生成物と分離。
- `.github/workflows/world.yml`: EULA同意を入力した手動実行のみで配布世界生成とスモーク検証。
- `README.md`、ADR-001、TODO: 導入、設計、未解決範囲を明示。

## 検証
- `python -m ruff format --check .`、`python -m ruff check .`、`python -m mypy src scripts`、`node --check integration/smoke.cjs`: ローカル成功。
- `PYTHONPATH=src python -m unittest discover -s tests -v`: 7テスト成功（直近20回計算、境界、参照整合等）。
- `PYTHONPATH=src python -m craftgym.build --version 1.21.1 --output build/craftgym`: 成功。生成した129ファイルを配布ZIPと照合。
- 公式1.21.1サーバー起動、全データパック関数読み込み、ロビー・12条件の実ブロック検査、セーブ、ZIP整合性: 成功。
- 実サーバーにローカルテストプレイヤーを接続: ロビー初期化、MLG失敗と自動リトライ、4種目の成功判定、ロビー復帰、成績の保存、サーバー再起動後の4種目の成功数確認: 成功。
- 成功判定のテストには水やブロックの配置およびプレイヤーの移動をテスト用コマンドで行ったフィクスチャを使用。人間の操作・全12条件の実プレイ・描画までは検証していない。
- 認証公開鍵の取得はローカル環境の名前解決で失敗したが、シングルプレイ用ワールド生成と隔離されたローカルテストには影響しなかった。
- 初期CIはGitHub Actionsで成功。機能CIもGitHub Actions run 50445675694で成功。手動World workflowは未実行（利用者の明示的EULA同意が必要）。

- `npm audit --prefix integration --omit=dev --audit-level=high`: moderate 6件、high/critical 0件。開発専用のMineflayer依存に限定し、localhostでのみ使用。配布物には同梱しない。依存更新時に再確認する。

## 影響・制限
既存世界に上書きせず独立した配布世界。成績はワールド内に保存する。1.21.1以外、マルチプレイ、精密な診断は未対応。サーバーJARとテストプレイヤーデータは配布へ含めない。

## 次回
最初に README.md、TODO.md、docs/adr-001-versioned-vanilla-worlds.md を読む。CIのコマンドを実行した上で、実クライアントから12条件を評価し、難易度・表示・着地判定・リセットを調整。世界の更新では成績保存と互換性を優先する。
