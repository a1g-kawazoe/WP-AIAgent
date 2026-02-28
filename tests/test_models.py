"""Pydanticモデルのユニットテスト（APIキー不要）."""

import pytest
from pydantic import ValidationError

from wp_agent.models.common import (
    CompanySize,
    DecisionMakerRole,
    IndustryCategory,
    MaturityLevel,
)
from wp_agent.models.target_analysis import (
    Challenge,
    ChallengeRelationship,
    RecommendedAngle,
    ResearchCoverage,
    TargetChallengeAnalysis,
    TargetProfile,
)


# ---------------------------------------------------------------------------
# Enum テスト
# ---------------------------------------------------------------------------


class TestEnums:
    def test_industry_category_values(self):
        assert IndustryCategory.MANUFACTURING == "製造業"
        assert IndustryCategory.IT_TELECOM == "IT・通信"

    def test_company_size_values(self):
        assert CompanySize.STARTUP == "スタートアップ（〜50名）"
        assert CompanySize.ENTERPRISE == "エンタープライズ（5001名〜）"

    def test_decision_maker_role_values(self):
        assert DecisionMakerRole.C_LEVEL == "経営層（CxO）"
        assert DecisionMakerRole.MANAGER == "課長・マネージャー"

    def test_maturity_level_values(self):
        assert MaturityLevel.UNAWARE == "未認知"
        assert MaturityLevel.READY == "導入準備中"

    def test_enum_from_string(self):
        assert IndustryCategory("製造業") == IndustryCategory.MANUFACTURING
        assert CompanySize("中堅企業（301〜1000名）") == CompanySize.MEDIUM


# ---------------------------------------------------------------------------
# TargetProfile テスト
# ---------------------------------------------------------------------------


def _make_target_profile(**overrides) -> dict:
    """有効な TargetProfile データを生成するヘルパー."""
    base = {
        "industry": IndustryCategory.MANUFACTURING,
        "company_size": CompanySize.MEDIUM,
        "decision_maker_role": DecisionMakerRole.MANAGER,
        "maturity_level": MaturityLevel.EXPLORING,
        "persona_description": (
            "製造業の中堅企業（従業員500名規模）で品質管理部門の課長を務める40代男性。"
            "DX推進の必要性を強く感じているが、具体的な進め方や投資対効果の算出方法に悩んでおり、"
            "業界メディアや展示会を通じて積極的に情報収集を行っている段階である。"
        ),
        "key_motivations": ["コスト削減", "品質向上", "DX推進"],
        "information_sources": ["業界メディア", "展示会"],
    }
    base.update(overrides)
    return base


class TestTargetProfile:
    def test_valid_profile(self):
        profile = TargetProfile(**_make_target_profile())
        assert profile.industry == IndustryCategory.MANUFACTURING
        assert len(profile.key_motivations) == 3

    def test_persona_description_min_length(self):
        with pytest.raises(ValidationError, match="persona_description"):
            TargetProfile(**_make_target_profile(persona_description="短すぎる"))

    def test_key_motivations_min_count(self):
        with pytest.raises(ValidationError, match="key_motivations"):
            TargetProfile(**_make_target_profile(key_motivations=["1つだけ"]))

    def test_key_motivations_max_count(self):
        with pytest.raises(ValidationError, match="key_motivations"):
            TargetProfile(
                **_make_target_profile(
                    key_motivations=["1", "2", "3", "4", "5", "6"]
                )
            )

    def test_information_sources_required(self):
        with pytest.raises(ValidationError, match="information_sources"):
            TargetProfile(**_make_target_profile(information_sources=[]))


# ---------------------------------------------------------------------------
# Challenge テスト
# ---------------------------------------------------------------------------


def _make_challenge(**overrides) -> dict:
    """有効な Challenge データを生成するヘルパー."""
    base = {
        "challenge_id": "CH-001",
        "title": "品質管理データのサイロ化",
        "description": "各工場・拠点で異なる品質管理システムを使用しており、データの統合が困難な状況が続いている。手作業でのExcel集計に依存し、品質不良の早期発見が遅れている。",
        "impact_level": 8,
        "urgency_level": 6,
        "root_causes": ["レガシーシステムの乱立", "標準化の遅れ"],
        "evidence": ["手作業でのExcel集計に依存している企業が65%を超える"],
        "priority_score": 7.5,
        "affected_stakeholders": ["品質管理部門", "IT部門"],
    }
    base.update(overrides)
    return base


class TestChallenge:
    def test_valid_challenge(self):
        ch = Challenge(**_make_challenge())
        assert ch.challenge_id == "CH-001"
        assert ch.priority_score == 7.5

    def test_challenge_id_pattern(self):
        with pytest.raises(ValidationError, match="challenge_id"):
            Challenge(**_make_challenge(challenge_id="INVALID"))

    def test_challenge_id_pattern_valid_formats(self):
        for cid in ["CH-001", "CH-010", "CH-999"]:
            ch = Challenge(**_make_challenge(challenge_id=cid))
            assert ch.challenge_id == cid

    def test_challenge_id_pattern_invalid_formats(self):
        for cid in ["CH-01", "CH-0001", "ch-001", "CH001", ""]:
            with pytest.raises(ValidationError):
                Challenge(**_make_challenge(challenge_id=cid))

    def test_description_min_length(self):
        with pytest.raises(ValidationError, match="description"):
            Challenge(**_make_challenge(description="短い"))

    def test_impact_level_range(self):
        with pytest.raises(ValidationError, match="impact_level"):
            Challenge(**_make_challenge(impact_level=0))
        with pytest.raises(ValidationError, match="impact_level"):
            Challenge(**_make_challenge(impact_level=11))

    def test_urgency_level_range(self):
        with pytest.raises(ValidationError, match="urgency_level"):
            Challenge(**_make_challenge(urgency_level=0))

    def test_priority_score_range(self):
        with pytest.raises(ValidationError, match="priority_score"):
            Challenge(**_make_challenge(priority_score=0.5))
        with pytest.raises(ValidationError, match="priority_score"):
            Challenge(**_make_challenge(priority_score=10.1))

    def test_evidence_required(self):
        with pytest.raises(ValidationError, match="evidence"):
            Challenge(**_make_challenge(evidence=[]))

    def test_root_causes_max(self):
        with pytest.raises(ValidationError, match="root_causes"):
            Challenge(
                **_make_challenge(root_causes=["1", "2", "3", "4", "5", "6"])
            )

    def test_affected_stakeholders_default_empty(self):
        data = _make_challenge()
        del data["affected_stakeholders"]
        ch = Challenge(**data)
        assert ch.affected_stakeholders == []


# ---------------------------------------------------------------------------
# ChallengeRelationship テスト
# ---------------------------------------------------------------------------


class TestChallengeRelationship:
    def test_valid_relationship(self):
        rel = ChallengeRelationship(
            source_id="CH-001",
            target_id="CH-003",
            relationship_type="因果関係",
            description="データのサイロ化が品質レポートの遅延を引き起こしている",
        )
        assert rel.source_id == "CH-001"
        assert rel.target_id == "CH-003"

    def test_invalid_id_pattern(self):
        with pytest.raises(ValidationError):
            ChallengeRelationship(
                source_id="INVALID",
                target_id="CH-001",
                relationship_type="因果関係",
                description="テスト",
            )


# ---------------------------------------------------------------------------
# RecommendedAngle テスト
# ---------------------------------------------------------------------------


class TestRecommendedAngle:
    def test_valid_angle(self):
        angle = RecommendedAngle(
            angle_title="データ統合による品質管理革新",
            rationale="最も影響度の高い課題群をカバーできるため",
            target_challenges=["CH-001", "CH-003"],
            expected_appeal="コスト削減と品質向上の両立",
        )
        assert len(angle.target_challenges) == 2

    def test_target_challenges_required(self):
        with pytest.raises(ValidationError, match="target_challenges"):
            RecommendedAngle(
                angle_title="テスト",
                rationale="テスト",
                target_challenges=[],
                expected_appeal="テスト",
            )


# ---------------------------------------------------------------------------
# ResearchCoverage テスト
# ---------------------------------------------------------------------------


class TestResearchCoverage:
    def test_valid_coverage(self):
        cov = ResearchCoverage(
            coverage_score=0.75,
            well_covered_areas=["品質管理", "技能伝承"],
            gaps=["海外市場動向"],
            recommendations=["海外競合の事例を追加調査"],
        )
        assert cov.coverage_score == 0.75

    def test_coverage_score_range(self):
        with pytest.raises(ValidationError, match="coverage_score"):
            ResearchCoverage(coverage_score=1.5)
        with pytest.raises(ValidationError, match="coverage_score"):
            ResearchCoverage(coverage_score=-0.1)

    def test_defaults_to_empty_lists(self):
        cov = ResearchCoverage(coverage_score=0.5)
        assert cov.well_covered_areas == []
        assert cov.gaps == []
        assert cov.recommendations == []


# ---------------------------------------------------------------------------
# TargetChallengeAnalysis（最終出力）テスト
# ---------------------------------------------------------------------------


def _make_full_analysis(**overrides) -> dict:
    """有効な TargetChallengeAnalysis データを生成するヘルパー."""
    base = {
        "target_profile": _make_target_profile(),
        "challenges": [_make_challenge()],
        "challenge_relationships": [],
        "recommended_angles": [
            {
                "angle_title": "データ統合による品質管理革新",
                "rationale": "最も影響度の高い課題をカバー",
                "target_challenges": ["CH-001"],
                "expected_appeal": "コスト削減と品質向上の両立",
            }
        ],
        "research_coverage": {
            "coverage_score": 0.75,
            "well_covered_areas": ["品質管理"],
            "gaps": ["海外事例"],
            "recommendations": ["海外事例の追加リサーチ"],
        },
        "executive_summary": (
            "本リサーチ結果の分析により、製造業中堅企業（従業員300〜1000名規模）の品質管理部門をターゲットとした"
            "ホワイトペーパーの作成が最も効果的と判断される。主要課題として品質管理データのサイロ化（影響度8）、"
            "熟練技術者の技能伝承（緊急度9）、生産計画の最適化不足（影響度7）が特定された。"
            "特にデータ統合による品質管理革新をメインアングルとすることで、"
            "ターゲット層の情報収集ニーズに応え、高い訴求力とリード獲得効果が期待できる。"
        ),
    }
    base.update(overrides)
    return base


class TestTargetChallengeAnalysis:
    def test_valid_full_analysis(self):
        analysis = TargetChallengeAnalysis(**_make_full_analysis())
        assert analysis.target_profile.industry == IndustryCategory.MANUFACTURING
        assert len(analysis.challenges) == 1
        assert len(analysis.recommended_angles) == 1
        assert analysis.research_coverage.coverage_score == 0.75

    def test_challenges_required(self):
        with pytest.raises(ValidationError, match="challenges"):
            TargetChallengeAnalysis(**_make_full_analysis(challenges=[]))

    def test_recommended_angles_max(self):
        angles = [
            {
                "angle_title": f"アングル{i}",
                "rationale": "理由",
                "target_challenges": ["CH-001"],
                "expected_appeal": "訴求",
            }
            for i in range(4)
        ]
        with pytest.raises(ValidationError, match="recommended_angles"):
            TargetChallengeAnalysis(**_make_full_analysis(recommended_angles=angles))

    def test_executive_summary_min_length(self):
        with pytest.raises(ValidationError, match="executive_summary"):
            TargetChallengeAnalysis(
                **_make_full_analysis(executive_summary="短すぎるサマリー")
            )

    def test_json_serialization_roundtrip(self):
        analysis = TargetChallengeAnalysis(**_make_full_analysis())
        json_str = analysis.model_dump_json()
        restored = TargetChallengeAnalysis.model_validate_json(json_str)
        assert restored.target_profile.industry == analysis.target_profile.industry
        assert len(restored.challenges) == len(analysis.challenges)
        assert restored.executive_summary == analysis.executive_summary
