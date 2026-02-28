"""CrewAI コールバック - 処理の進捗をログに記録."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


def on_task_start(task_output: Any) -> None:
    """タスク開始時のコールバック."""
    logger.info("タスク開始: %s", getattr(task_output, "description", "")[:80])


def on_task_completion(task_output: Any) -> None:
    """タスク完了時のコールバック."""
    raw = getattr(task_output, "raw", "")
    length = len(raw) if raw else 0
    logger.info("タスク完了: 出力 %d 文字", length)


def setup_logging(level: str = "INFO") -> None:
    """ロギングを設定する.

    Args:
        level: ログレベル（DEBUG, INFO, WARNING, ERROR）
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
