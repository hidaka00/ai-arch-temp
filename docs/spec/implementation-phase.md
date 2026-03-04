# Implementation Phase Tracker

Phase: Phase 1
Owner: -
Timeframe: TBD
Last-Updated: 2026-03-03

---

## 1. Usage / Update Rules

- 仕様や plan ドキュメントを追加・削除したら、Implementation Map の対応行も必ず更新する。
- `Spec / Plan` 列には、対象となる仕様ドキュメントのパスを記載する。
- `Status` は `Not Started / In Progress / Testing / Done` で統一する。
- 進捗更新のタイミング: タスク着手時・完了時に更新する。

---

## 2. Phase Overview

- Phase 1 で達成するゴール:
  - COCO2017 + 自前 DataLoader で BBox Object Detection の学習・評価が一通り動く
  - ViT・ResNet ベースライン自前実装が YAML で切り替えられる
  - mAP・FPS・最高精度エポック数が出力でき、アーキテクチャ間の定量比較ができる
- 成功条件:
  - `python scripts/train.py --config configs/vit_bbox.yaml` が完走してチェックポイントが保存される
  - `python scripts/evaluate.py --config configs/vit_bbox.yaml --checkpoint ...` で mAP・FPS が出力される
  - ViT と ResNet の mAP・FPS が比較できる表が得られる
- 非ゴール: Instance Segmentation、pretrained weights、分散学習

---

## 3. Implementation Map

| Spec / Plan | Feature / Deliverable | Implementation Artifacts | Test Artifacts | Status | Notes |
|---|---|---|---|---|---|
| `docs/spec/plan/config.md` | YAML 設定読み込み・バリデーション | `ai_arch_test_image/config/` | `tests/test_config.py` ✅ 6/6 | Done | |
| `docs/spec/plan/data-pipeline.md` | COCO2017 自前 DataLoader (BBox) | `ai_arch_test_image/data/` | `tests/test_data_pipeline.py` | In Progress | COCO データ環境依存のためローカル確認が必要 |
| `docs/spec/plan/backbone.md` | ViT 自前実装 | `ai_arch_test_image/models/backbone/vit.py` | `tests/test_backbone.py` ✅ 8/8 | Done | |
| `docs/spec/plan/backbone.md` | ResNet 自前実装 | `ai_arch_test_image/models/backbone/resnet.py` | `tests/test_backbone.py` ✅ 8/8 | Done | |
| `docs/spec/plan/detection-head.md` | Anchor-free BBox Head + 自前 NMS | `ai_arch_test_image/models/head/` | `tests/test_detection_head.py` ✅ 9/9 | Done | Anchor-free (FCOS スタイル) に決定 |
| `docs/spec/plan/training.md` | 学習ループ・チェックポイント保存 | `ai_arch_test_image/training/`, `scripts/train.py` | `tests/test_trainer.py` | In Progress | COCO データ環境依存 |
| `docs/spec/plan/evaluation.md` | mAP・FPS 自前実装 + 評価スクリプト | `ai_arch_test_image/evaluation/`, `scripts/evaluate.py` | `tests/test_evaluation.py` ✅ 7/7 | Done | |
| （configs）| vit_bbox.yaml, resnet_bbox.yaml | `configs/` | - | Done | dataset.root を実環境パスに変更すること |

---

## 4. Progress Notes / Milestones

- 2026-03-03: 仕様書一式（Phase 1 分）の初版作成。
- 2026-03-04: Phase 1 実装完了（Config / ViT / ResNet / Head / Evaluator / scripts）。tests/ 30 テスト全パス確認。

---

## 5. Risks / Issues

- [ ] Detection Head のアーキテクチャ選択（Anchor-based vs Anchor-free）が未確定 – `docs/spec/plan/detection-head.md` Open Issues 参照
- [ ] ViT 出力 `[B, N, D]` を Head に渡す前の reshape / Neck の設計が未確定 – `docs/spec/plan/backbone.md` + `docs/spec/plan/detection-head.md` の調整が必要
- [ ] mAP 自前実装の pycocotools との一致検証が必要（既知サンプルによるテスト）

---

## 6. References

- `docs/spec/specdoc-index-map.md`
- `docs/spec/overview-req.md`
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`
- `docs/spec/plan/data-pipeline.md`
- `docs/spec/plan/backbone.md`
- `docs/spec/plan/detection-head.md`
- `docs/spec/plan/training.md`
- `docs/spec/plan/evaluation.md`
