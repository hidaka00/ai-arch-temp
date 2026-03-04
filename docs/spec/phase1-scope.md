---
`docs/spec/overview-req.md` で定義した最終目標のうち、Phase 1 で実現すべき範囲と優先度をここで具体化する。
---

# Phase 1 Scope

## 1. 主要ゴール

- **G1**: COCO2017 を自前データローダーで読み込み、BBox Object Detection の学習・評価が一通り動く
- **G2**: ViT・ResNet のベースライン実装を自前コードで再現し、YAML で切り替えられる
- **G3**: mAP・FPS・最高精度エポック数を出力でき、アーキテクチャ間の定量比較が可能になる

## 2. スコープ詳細（Plan Modules 対応）

| ドキュメント | Phase 1 でのスコープ |
|---|---|
| `docs/spec/overview-architecture.md` | フレームワーク全体の境界・コンポーネント構成・依存方向を確定 |
| `docs/spec/plan/config.md` | YAML 設定スキーマの確定（model / task / dataset / training / seed） |
| `docs/spec/plan/data-pipeline.md` | COCO2017 BBox アノテーション読み込み・自前 DataLoader・Augmentation 最小セット |
| `docs/spec/plan/backbone.md` | ViT・ResNet の自前再現実装（外部の実装は使わない） |
| `docs/spec/plan/detection-head.md` | BBox Object Detection Head（Phase 1）。Segmentation Head は Phase 2 |
| `docs/spec/plan/training.md` | 学習ループ・損失関数・オプティマイザ・チェックポイント自動保存 |
| `docs/spec/plan/evaluation.md` | mAP（COCO 基準）・FPS・推論時間・最高精度エポック数の計算・出力 |

## 3. 必須 Deliverables

- **仕様**: `docs/spec/overview-architecture.md` と `docs/spec/plan/*.md` の確定（Phase 1 の受け入れ基準を含む）
- **実装**:
  - COCO2017 自前データローダー（BBox アノテーション対応）
  - ViT 自前実装（YAML でパラメータ変更可能）
  - ResNet 自前実装（YAML でパラメータ変更可能）
  - BBox Detection Head
  - 学習スクリプト（`scripts/train.py`）
  - 評価スクリプト（`scripts/evaluate.py`）
  - ベストモデルのチェックポイント自動保存
- **テスト**:
  - データローダーの出力形状・アノテーション読み込み確認
  - バックボーン forward pass の出力形状確認
  - 評価関数（mAP 計算）の既知サンプルによる正確性確認
- **設定ファイル**:
  - `configs/vit_bbox.yaml`（ViT + BBox Detection の比較用設定）
  - `configs/resnet_bbox.yaml`（ResNet + BBox Detection の比較用設定）

## 4. Out of Scope（Phase 2 以降）

- Instance Segmentation タスク（Segmentation Head の実装）
- 事前学習済み重みの読み込み（pretrained weights）
- バックボーン・Head の自由組み合わせモジュール化
- 新しく開発したアーキテクチャの組み込みと論文化
- マルチ GPU・分散学習
- 実験管理ツール（MLflow 等）との連携

## 5. マイルストーン

1. **M1**: YAML 設定 + COCO2017 データローダーが動作し、バッチ読み込みが確認できる
2. **M2**: ViT / ResNet バックボーン + BBox Head で学習ループが完走し、チェックポイントが保存される
3. **M3**: 評価スクリプトで mAP・FPS が出力され、ViT vs ResNet の比較結果が得られる
