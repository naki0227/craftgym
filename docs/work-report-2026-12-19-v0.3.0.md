# 作業報告 v0.3.0

実測日時: 2026年12月19日 16時00分50秒 JST

## 目的
試遊指摘を基に、練習価値・難度・成否・ナビゲーションを見直す。種目数より有用性を優先し、実際に技が成立することを公式1.21.1サーバーで確認する。

## 変更
- courses.py、docs/course-audit-v0.3.md: 全77種目を棚卸し。28種目を保留し49種目を公開（IDは維持、旧世界は別ZIP）。高さ、空白、フォーム、難度ラベルを再評価。
- world_ui.py、geometry.py、game.py、scripts/build_world.py: ロビー45×45→17×17、練習室47×55→最大23×25。類似条件を隣接させ、選択時に練習方法を表示。全55メニューボタンを実ブロック述語で検査。無効な保留IDをチャットの予備選択でも拒否。
- clutch_layout.py、arena_clutch.py、arena_fall.py、fall_layout.py、arenas.py: 壁クラッチを高さ20/26/34と空白6/7/8、段階的に狭い壁へ再設計。落下中に実際のアイテム使用が増え、壁面の足場で止まることを成功条件にする。接触だけ、事前設置、地上・誤った足場着地は失敗。ハシゴクラッチは落下中設置と壁側面での捕捉。結果直後の転移なし。
- arena_bridge.py、game.py、stats.py: 全シフト・半シフト・ノーシフトを同一距離で分離し、スニーク統計の差分、非スニークtick、解除回数、設置と目的地を評価。正確な生入力・クリック時機の認定ではない。斜め・階段はフォーム自由。
- arena_pearl.py: 距離や高さの異なる6箇所から非連続で1つ表示。3×3/1×1の条件、1パール・1投。
- arena_courses.py: 氷の短い幅1マス足場を横にずらして3マスの空白を4回。総合は2マス・精密2〜3マス・4マス連続へ分離。頭打ち地形を維持。
- integration/training-smoke.cjs、integration/smoke.cjs、integration/fall-smoke.cjs、tests: 旧実技テストを疎なID・新メニュー対応にし、正常入力と誤った入力を追加。CI構文検査は別コミットで全cjs対象にした。新規依存なし。
- README、TODO、ADR-003、世界生成版名を更新。配布ワールドのスキーマを3に変更、新規世界のみ。

## 検証（実測）
- python -m ruff format --check .、python -m ruff check .、python -m mypy src scripts、全integration/*.cjsのnode --check、PYTHONPATH=src python -m unittest discover -s tests -v（22件）: 成功。
- PYTHONPATH=src python -m craftgym.build --version 1.21.1 --output build/datapack-v030-final: 成功。配布ZIP内のデータパックと生成結果を全ファイル比較、ZIP整合とJAR除外: 成功。
- PYTHONPATH=src python scripts/build_world.py --server-jar ../.runtime/server.jar --work build/world-v030-final --output dist/CraftGym-1.21.1-v0.3.0.zip --accept-eula: 公式JARハッシュ照合、全49地形・55メニューと結果ボタン、ZIP生成成功。
- 最終ワールドコピー: 実入力で壁クラッチ3難度・ハシゴ、橋3フォーム各12個、頭打ち6跳、氷4跳、パール1投を成功。c04は空振り・事前設置が失敗、落下中設置のみ成功(3回/1成功)。c12は全シフトで到達した試行が失敗(2回/1成功)。水・ボート・アスレタイマーの既存代表検証も通過。
- 当初の統合実行はパール投擲直後にスコアを一度読み、成功前の0を取得してテストがタイムアウト。実サーバー保存NBTはc58 1/1成功。隔離コピーの再起動で14コースの勝数及び2コースの試行数（16項目）を確認。修正テストは結果確定後の読み取りと投擲のばらつきを許容する実投擲再試行に変更、別の最終ワールドコピーでPEARL_RECHECK_DONE（再起動後c58成功1）。修正後の全統合テスト一括の再実行は未実施、分割確認済み。全49コースの人間実機プレイと全面的な難度評価は未実施。
- 斜め壁クラッチ試作は実際設置が繰り返し失敗したので採用せず、実技成功の正面8マスを採用した。パールの全6条件・1×1実投擲は未確認。旧版の30マスボート全高度クリック未確認も継続。
- GitHub Qualityは新HEADのpush後に確認。世界生成手動Workflowは未実行（EULA同意が必要）。

## 影響・rollback
49種目へ整理した意思決定はレビュー可能な棚卸しに残した。過去世界の記録は自動移行しない。サーバー・MODなしのJava 1.21.1ワールド。保留種目は過去版で利用可能。必要ならv0.3.0機能コミットをrevertし旧ZIPを使う。

## 次回
README、TODO、docs/course-audit-v0.3.md、ADR-003、integration/training-smoke.cjsを確認し、品質コマンドと全統合スモークを実行。全49の人間試遊を段階別に進め、未確認種目の復帰/保留を判断。クラッチの連続・ノックバックは技の再現性がある設計を作ってから復帰。
