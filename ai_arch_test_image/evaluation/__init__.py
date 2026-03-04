from .metrics import compute_map, compute_iou_np

__all__ = ["Evaluator", "compute_map", "compute_iou_np"]


def __getattr__(name):
    if name == "Evaluator":
        from .evaluator import Evaluator
        return Evaluator
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
