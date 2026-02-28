"""パイプライン定義 - 複数Crewの連結（将来用スタブ）.

将来的にリサーチAgent → ターゲット・課題精査Agent → 構成設計Agent を
連結するパイプラインをここに実装する。
"""

from __future__ import annotations


def run_pipeline(research_text: str) -> dict:
    """パイプライン全体を実行する（未実装スタブ）.

    Args:
        research_text: リサーチエージェントからのテキスト

    Returns:
        パイプライン全体の結果

    Raises:
        NotImplementedError: 未実装
    """
    raise NotImplementedError(
        "パイプラインは未実装です。現在は TargetAnalysisCrew を直接使用してください。"
    )
