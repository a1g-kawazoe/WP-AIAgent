"""ターゲット・課題精査 Crew定義."""

from __future__ import annotations

import logging
from typing import Any, Tuple

from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.tasks.task_output import TaskOutput

from wp_agent.config.settings import settings
from wp_agent.models.target_analysis import TargetChallengeAnalysis

logger = logging.getLogger(__name__)


def validate_analysis(output: TaskOutput) -> Tuple[bool, Any]:
    """最終出力のガードレール関数.

    最低限の品質チェックを行い、不合格の場合は理由を返す。
    """
    text = output.raw if output.raw else ""

    if len(text) < 200:
        return (False, "出力が短すぎます（200文字未満）。すべての分析項目を含めてください。")

    if "CH-" not in text:
        return (False, "課題IDが見つかりません。CH-001形式の課題IDを含めてください。")

    return (True, "")


@CrewBase
class TargetAnalysisCrew:
    """ターゲット・課題精査を行うCrew."""

    agents_config = "../config/agents.yaml"
    tasks_config = "../config/tasks.yaml"

    @agent
    def target_analysis_specialist(self) -> Agent:
        """ターゲット・課題分析スペシャリストエージェントを作成."""
        llm = LLM(
            model=settings.anthropic_model,
            max_tokens=8192,
        )
        return Agent(
            config=self.agents_config["target_analysis_specialist"],  # type: ignore[index]
            llm=llm,
        )

    @task
    def identify_target_audience(self) -> Task:
        """タスク1: ターゲットオーディエンス特定."""
        return Task(
            config=self.tasks_config["identify_target_audience"],  # type: ignore[index]
        )

    @task
    def extract_challenges(self) -> Task:
        """タスク2: 課題抽出・分析."""
        return Task(
            config=self.tasks_config["extract_challenges"],  # type: ignore[index]
        )

    @task
    def prioritize_and_validate(self) -> Task:
        """タスク3: 優先順位付け・検証（最終出力）."""
        return Task(
            config=self.tasks_config["prioritize_and_validate"],  # type: ignore[index]
            output_pydantic=TargetChallengeAnalysis,
            # guardrail=validate_analysis,  # TODO: Re-enable after fixing type compatibility
        )

    @crew
    def crew(self) -> Crew:
        """Crewを組み立てる."""
        return Crew(
            agents=self.agents,  # type: ignore[attr-defined]
            tasks=self.tasks,  # type: ignore[attr-defined]
            process=Process.sequential,
            verbose=True,
        )
