"""エントリーポイント - CLIからの実行."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from wp_agent.callbacks.logging_callbacks import setup_logging
from wp_agent.config.settings import settings
from wp_agent.crews.target_analysis_crew import TargetAnalysisCrew


def main() -> None:
    """CLIエントリーポイント.

    使い方:
        wp-agent <リサーチ結果テキストファイル>
        cat research.txt | wp-agent
    """
    setup_logging(settings.log_level)

    # 入力テキストの取得
    if len(sys.argv) > 1:
        input_path = Path(sys.argv[1])
        if not input_path.exists():
            print(f"エラー: ファイルが見つかりません: {input_path}", file=sys.stderr)
            sys.exit(1)
        research_text = input_path.read_text(encoding="utf-8")
    elif not sys.stdin.isatty():
        research_text = sys.stdin.read()
    else:
        print("使い方: wp-agent <テキストファイル>", file=sys.stderr)
        print("  または: cat research.txt | wp-agent", file=sys.stderr)
        sys.exit(1)

    if not research_text.strip():
        print("エラー: 入力テキストが空です。", file=sys.stderr)
        sys.exit(1)

    # Crew実行
    crew_instance = TargetAnalysisCrew()
    result = crew_instance.crew().kickoff(inputs={"research_text": research_text})

    # 結果出力
    output_dir = settings.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "target_analysis.json"

    if result.pydantic:
        output_data = result.pydantic.model_dump(mode="json")
    else:
        output_data = {"raw": result.raw}

    output_path.write_text(
        json.dumps(output_data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"分析完了: {output_path}")


if __name__ == "__main__":
    main()
