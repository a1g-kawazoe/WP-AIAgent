"""ターゲット・課題精査Crewの構造テスト（APIキー不要）."""

from pathlib import Path

import yaml

from wp_agent.crews.target_analysis_crew import validate_analysis

# YAML設定ファイルのパス
_CONFIG_DIR = Path(__file__).resolve().parents[1] / "src" / "wp_agent" / "config"
_AGENTS_YAML = _CONFIG_DIR / "agents.yaml"
_TASKS_YAML = _CONFIG_DIR / "tasks.yaml"


# ---------------------------------------------------------------------------
# ガードレール関数テスト
# ---------------------------------------------------------------------------


class _MockTaskOutput:
    """TaskOutput のモック."""

    def __init__(self, raw: str):
        self.raw = raw


class TestValidateAnalysis:
    def test_valid_output(self):
        text = "CH-001 の課題について分析しました。" + "あ" * 200
        ok, msg = validate_analysis(_MockTaskOutput(text))
        assert ok is True
        assert msg == ""

    def test_too_short(self):
        ok, msg = validate_analysis(_MockTaskOutput("CH-001 短い"))
        assert ok is False
        assert "200文字未満" in msg

    def test_missing_challenge_id(self):
        text = "課題について分析しました。" + "あ" * 200
        ok, msg = validate_analysis(_MockTaskOutput(text))
        assert ok is False
        assert "課題ID" in msg

    def test_empty_output(self):
        ok, msg = validate_analysis(_MockTaskOutput(""))
        assert ok is False

    def test_none_raw(self):
        output = _MockTaskOutput("")
        output.raw = None
        ok, msg = validate_analysis(output)
        assert ok is False


# ---------------------------------------------------------------------------
# YAML設定ファイル構造テスト（APIキー不要）
# ---------------------------------------------------------------------------


class TestYamlConfigs:
    def test_agents_yaml_exists(self):
        """agents.yaml が存在するか."""
        assert _AGENTS_YAML.exists(), f"{_AGENTS_YAML} が見つかりません"

    def test_tasks_yaml_exists(self):
        """tasks.yaml が存在するか."""
        assert _TASKS_YAML.exists(), f"{_TASKS_YAML} が見つかりません"

    def test_agents_config_loaded(self):
        """agents.yaml が正しく読み込めるか."""
        with open(_AGENTS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)
        assert isinstance(config, dict)
        assert "target_analysis_specialist" in config

    def test_tasks_config_loaded(self):
        """tasks.yaml が正しく読み込めるか."""
        with open(_TASKS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)
        assert isinstance(config, dict)
        assert "identify_target_audience" in config
        assert "extract_challenges" in config
        assert "prioritize_and_validate" in config

    def test_agent_config_has_required_fields(self):
        """エージェント設定に必須フィールドがあるか."""
        with open(_AGENTS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)
        agent_cfg = config["target_analysis_specialist"]
        assert "role" in agent_cfg
        assert "goal" in agent_cfg
        assert "backstory" in agent_cfg

    def test_task_configs_have_required_fields(self):
        """タスク設定に必須フィールドがあるか."""
        with open(_TASKS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)
        for task_name in [
            "identify_target_audience",
            "extract_challenges",
            "prioritize_and_validate",
        ]:
            task_cfg = config[task_name]
            assert "description" in task_cfg, f"{task_name} に description がない"
            assert "expected_output" in task_cfg, f"{task_name} に expected_output がない"
            assert "agent" in task_cfg, f"{task_name} に agent がない"

    def test_task_context_chain(self):
        """タスクのコンテキスト連鎖が正しいか."""
        with open(_TASKS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        # タスク1はコンテキストなし
        assert "context" not in config["identify_target_audience"]

        # タスク2はタスク1を参照
        assert "identify_target_audience" in config["extract_challenges"]["context"]

        # タスク3はタスク1,2を参照
        ctx3 = config["prioritize_and_validate"]["context"]
        assert "identify_target_audience" in ctx3
        assert "extract_challenges" in ctx3

    def test_all_tasks_reference_valid_agent(self):
        """すべてのタスクが存在するエージェントを参照しているか."""
        with open(_AGENTS_YAML, encoding="utf-8") as f:
            agents = yaml.safe_load(f)
        with open(_TASKS_YAML, encoding="utf-8") as f:
            tasks = yaml.safe_load(f)

        for task_name, task_cfg in tasks.items():
            agent_name = task_cfg["agent"]
            assert agent_name in agents, (
                f"タスク '{task_name}' が参照するエージェント '{agent_name}' が agents.yaml にない"
            )

    def test_task_descriptions_contain_placeholder(self):
        """タスクのdescriptionに {research_text} プレースホルダがあるか."""
        with open(_TASKS_YAML, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        # タスク1,2は直接リサーチテキストを受け取る
        for task_name in ["identify_target_audience", "extract_challenges"]:
            desc = config[task_name]["description"]
            assert "{research_text}" in desc, (
                f"タスク '{task_name}' に {{research_text}} プレースホルダがない"
            )


# ---------------------------------------------------------------------------
# Crewクラスのインポートテスト
# ---------------------------------------------------------------------------


class TestCrewImport:
    def test_crew_class_importable(self):
        """TargetAnalysisCrew がインポートできるか."""
        from wp_agent.crews.target_analysis_crew import TargetAnalysisCrew
        assert TargetAnalysisCrew is not None

    def test_validate_analysis_importable(self):
        """validate_analysis がインポートできるか."""
        from wp_agent.crews.target_analysis_crew import validate_analysis
        assert callable(validate_analysis)
