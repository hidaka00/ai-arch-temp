# Training Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

学習ループ・損失計算・オプティマイザ・チェックポイント管理の仕様。
再現性のある学習と、ベストモデルの自動保存を実現する。

---

## 1. Purpose / Scope

- 1 つの YAML 設定から学習を完走させる `Trainer` の仕様を定義する。
- epoch ごとの損失・mAP を記録し、ベストモデルのチェックポイントを自動保存する。
- 固定シードで再現可能な学習を保証する。
- 上位要求: `docs/spec/overview-req.md` F7, F9, F10 / `docs/spec/phase1-scope.md` G1〜G3

---

## 2. Requirements

### 2.1 Functional Requirements

- **TR-01**: YAML 設定（max_epochs, batch_size, lr, optimizer, lr_scheduler, seed）に従って学習を実行する
- **TR-02**: 学習開始時に PyTorch の乱数シードを固定する（`torch.manual_seed`, `numpy.random.seed`, `random.seed`）
- **TR-03**: 各 epoch で train loss を計算・記録する
- **TR-04**: 各 epoch（または指定間隔）で validation mAP を計算・記録する
- **TR-05**: validation mAP が過去最高を更新したとき、モデルの重みをチェックポイントとして保存する（best-only 保存）
- **TR-06**: 学習終了後、最終エポックの mAP・FPS・最高精度エポック番号を出力する
- **TR-07**: `scripts/train.py --config <path>` で呼び出せる CLI を提供する
- **TR-08**: サポートするオプティマイザ: `adam` / `adamw` / `sgd`
- **TR-09**: サポートする LR スケジューラ: `cosine` / `step` / `none`

### 2.2 Non-Functional Requirements

- **再現性**: 同一 YAML・同一シードで同一損失推移が再現されること
- **シンプルさ**: 大規模実験管理基盤（MLflow 等）は持たない。ログは標準出力とテキストファイルに出力。
- **チェックポイント形式**: PyTorch 標準の `.pth` 形式（`torch.save` / `torch.load`）

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **Trainer**: 学習ループ全体を管理するクラス。DataLoader・Model・Optimizer を保持する。
- **Checkpoint**: epoch 番号・モデル重み・オプティマイザ状態・メトリクスを保存したファイル（`.pth`）。
- **Best Model**: validation mAP が最高のエポックのチェックポイント。

### 3.2 Data Structures

```python
@dataclass
class TrainingMetrics:
    epoch: int
    train_loss: float
    val_map: float          # COCO mAP (IoU=0.50:0.95)
    fps: float | None       # val セット全体の推論速度

@dataclass
class Checkpoint:
    epoch: int
    model_state_dict: dict
    optimizer_state_dict: dict
    best_val_map: float
    config_path: str        # 再現性のため使用した YAML パスを記録
```

### 3.3 State Model / Lifecycle

```
初期化
  ↓ seed 固定
  ↓ DataLoader・Model・Optimizer・Scheduler 構築
学習ループ (epoch in range(max_epochs))
  ↓ train_one_epoch() → train_loss
  ↓ evaluate() → val_map, fps
  ↓ best_map 更新なら checkpoint 保存
  ↓ ログ出力
学習終了
  ↓ 最終サマリー出力（best epoch, best mAP, FPS）
```

### 3.4 API / Behavior Specification

```python
class Trainer:
    def __init__(self, config: Config): ...

    def train(self) -> TrainingMetrics: ...

    def train_one_epoch(
        self, loader: DataLoader, model: nn.Module, optimizer: Optimizer
    ) -> float:
        """1 epoch 分の学習を実行し、平均 train loss を返す"""

    def save_checkpoint(self, epoch: int, val_map: float): ...

    def load_checkpoint(self, path: str): ...
```

### 3.5 Validation / Error Handling

- YAML の `checkpoint_dir` が存在しない: 自動で作成する
- チェックポイントの読み込みファイルが存在しない: `FileNotFoundError`
- GPU が利用できない場合: CPU にフォールバックして学習を継続する（警告ログを出す）

### 3.6 Persistence / Serialization

チェックポイントファイル名: `best_model.pth`（`checkpoint_dir` 配下）

```python
# 保存
torch.save({
    "epoch": epoch,
    "model_state_dict": model.state_dict(),
    "optimizer_state_dict": optimizer.state_dict(),
    "best_val_map": best_val_map,
    "config_path": config_path,
}, checkpoint_path)

# 読み込み
ckpt = torch.load(checkpoint_path)
model.load_state_dict(ckpt["model_state_dict"])
```

### 3.7 Examples / Workflows

```python
# scripts/train.py
config = load_config(args.config)
trainer = Trainer(config)
trainer.train()
```

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- `train_one_epoch()` が平均 loss（float）を返す
- 学習が 2 epoch 走って損失が計算されること（小データで確認）
- `save_checkpoint()` が `.pth` ファイルを生成すること
- `load_checkpoint()` でモデル重みが復元できること
- シード固定で 2 回学習すると同一の loss 推移になること

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | 1 epoch 学習 | 小データ + 最小モデル | `train_one_epoch()` | float の loss が返る |
| T2 | チェックポイント保存 | val_map が best を更新 | `save_checkpoint()` | `.pth` ファイルが生成される |
| T3 | チェックポイント復元 | 保存済み `.pth` | `load_checkpoint()` | モデル重みが一致する |
| T4 | 再現性 | seed=42、同一データ | 2 回学習 | 同一 loss 推移 |
| T5 | CPU フォールバック | GPU なし環境 | `train()` | 警告ログ + CPU で学習継続 |

### 4.3 Traceability

- 実装予定: `src/training/` または `ai_arch_test_image/training/`
- テスト予定: `tests/test_trainer.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- チェックポイントは `best_model.pth` 1 ファイルのみ保存（全 epoch 保存はしない）
- 実験管理ツールは使わない。標準出力 + テキストログファイルで十分。

### 5.2 Open Issues

- validation を毎 epoch 行うか、一定間隔で行うか（デフォルト: 毎 epoch）
- LR Scheduler の `step` の詳細パラメータ（step_size, gamma）を YAML で設定するか
- 学習中断・再開（resume from checkpoint）機能を Phase 1 に含めるか

---

## 6. TODO List

- [ ] SPEC: validation 頻度の設定方法を確定（config.md との調整）
- [ ] IMPL: `Trainer` クラスの実装
- [ ] IMPL: `train_one_epoch()` の実装
- [ ] IMPL: `save_checkpoint()` / `load_checkpoint()` の実装
- [ ] IMPL: `scripts/train.py` CLI エントリポイントの実装
- [ ] IMPL: ログ出力（標準出力 + `logs/<timestamp>.txt`）の実装
- [ ] TEST: `tests/test_trainer.py` の作成

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F7, F9, F10）
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`（TrainingConfig）

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/data-pipeline.md`（DataLoader を使用）
- `docs/spec/plan/backbone.md`（モデル前半）
- `docs/spec/plan/detection-head.md`（モデル後半・損失計算）
- `docs/spec/plan/evaluation.md`（val mAP・FPS の計算）
