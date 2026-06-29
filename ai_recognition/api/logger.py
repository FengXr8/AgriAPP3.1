"""
结构化日志（JSON 格式，便于 ELK / Loki 采集）
  每次推理必打一条 INFO，包含：img_bytes / latency_ms / pred_idx / conf / device 等
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, Optional

from config import LOG_DIR, settings


def setup_logger() -> logging.Logger:
    log = logging.getLogger("agri_ai")
    if log.handlers:
        return log
    log.setLevel(getattr(logging, settings.LOG_LEVEL, logging.INFO))
    log.propagate = False

    fmt_fields = (
        "%(asctime)s %(levelname)s %(module)s %(message)s "
        "%(event)s %(req_id)s %(model_ver)s %(img_bytes)s %(latency_ms)s "
        "%(pred_idx)s %(pred_cn)s %(conf)s %(device)s"
    )
    stream_handler = logging.StreamHandler()
    try:
        from pythonjsonlogger import jsonlogger

        stream_handler.setFormatter(jsonlogger.JsonFormatter(fmt_fields, rename_fields={"levelname": "level"}))
    except Exception:  # noqa: BLE001
        stream_handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(event)s | %(message)s | req=%(req_id)s")
        )

    log.addHandler(stream_handler)

    try:
        file_handler = logging.FileHandler(LOG_DIR / "inference.log", encoding="utf-8")
        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s\t%(levelname)s\t%(event)s\t%(req_id)s\t%(img_bytes)s\t%(latency_ms)s\t"
            "%(pred_idx)s\t%(pred_cn)s\t%(conf)s\t%(device)s\t%(message)s"
        ))
        log.addHandler(file_handler)
    except Exception:  # noqa: BLE001
        pass
    return log


ai_logger = setup_logger()


_EXTRA_DEFAULTS = {
    "event": "-",
    "req_id": "-",
    "model_ver": settings.MODEL_VERSION,
    "img_bytes": 0,
    "latency_ms": 0,
    "pred_idx": -1,
    "pred_cn": "-",
    "conf": 0.0,
    "device": "-",
}


def _merge_extra(user_extra: Optional[dict] = None) -> dict:
    merged = dict(_EXTRA_DEFAULTS)
    if user_extra:
        merged.update({k: v for k, v in user_extra.items() if k in merged})
        for k, v in user_extra.items():
            if k not in merged:
                merged[k] = v
    return merged


def log_event(level: int, msg: str, **extra: Any) -> None:
    ai_logger.log(level, msg, extra=_merge_extra(extra))


def log_inference(fn: Callable[..., Any]) -> Callable[..., Any]:
    """
    装饰器：套在 recognize() 方法上，自动打结构化日志。
    被装饰函数必须返回 dict，且至少包含 id/diseaseId/diseaseName/confidence 字段。
    """

    def wrapper(self: Any, image_bytes: bytes, user_id: Optional[str] = None, **kw: Any) -> Any:
        t0 = time.perf_counter()
        device = getattr(self, "device", "-")
        model_ver = getattr(self, "model_version", settings.MODEL_VERSION)
        try:
            result = fn(self, image_bytes, user_id=user_id, **kw)
            latency_ms = int((time.perf_counter() - t0) * 1000)
            if isinstance(result, dict):
                log_event(
                    logging.INFO,
                    "inference ok",
                    event="inference",
                    req_id=str(result.get("id", "-")),
                    model_ver=model_ver,
                    img_bytes=len(image_bytes),
                    latency_ms=latency_ms,
                    pred_idx=int(result.get("diseaseId", -1)),
                    pred_cn=str(result.get("diseaseName", "-")),
                    conf=float(result.get("confidence", 0.0)),
                    device=device,
                )
            else:
                log_event(logging.INFO, "inference ok (no dict result)", latency_ms=latency_ms, img_bytes=len(image_bytes), device=device, model_ver=model_ver)
            return result
        except Exception as e:  # noqa: BLE001
            latency_ms = int((time.perf_counter() - t0) * 1000)
            log_event(
                logging.ERROR,
                f"inference error: {e}",
                event="inference_error",
                img_bytes=len(image_bytes),
                latency_ms=latency_ms,
                device=device,
                model_ver=model_ver,
            )
            raise

    wrapper.__name__ = getattr(fn, "__name__", "wrapper")
    wrapper.__doc__ = fn.__doc__
    return wrapper
