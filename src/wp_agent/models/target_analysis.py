"""ターゲット・課題精査の出力スキーマ."""

from __future__ import annotations

from pydantic import BaseModel, Field

from wp_agent.models.common import (
    CompanySize,
    DecisionMakerRole,
    IndustryCategory,
    MaturityLevel,
)


class TargetProfile(BaseModel):
    """ターゲットオーディエンスのプロファイル."""

    industry: IndustryCategory = Field(description="対象業界")
    company_size: CompanySize = Field(description="企業規模")
    decision_maker_role: DecisionMakerRole = Field(description="主要な読者の役職レベル")
    maturity_level: MaturityLevel = Field(description="課題に対する成熟度")
    persona_description: str = Field(
        description="ターゲットペルソナの詳細記述（100文字以上）",
        min_length=100,
    )
    key_motivations: list[str] = Field(
        description="主要な動機・関心事（3〜5項目）",
        min_length=3,
        max_length=5,
    )
    information_sources: list[str] = Field(
        description="情報収集チャネル（例: 業界メディア、展示会）",
        min_length=1,
    )


class Challenge(BaseModel):
    """個別の課題."""

    challenge_id: str = Field(
        description="課題の一意識別子（例: CH-001）",
        pattern=r"^CH-\d{3}$",
    )
    title: str = Field(description="課題タイトル（簡潔に）")
    description: str = Field(
        description="課題の詳細説明",
        min_length=50,
    )
    impact_level: int = Field(
        description="ビジネスへの影響度（1-10）",
        ge=1,
        le=10,
    )
    urgency_level: int = Field(
        description="緊急度（1-10）",
        ge=1,
        le=10,
    )
    root_causes: list[str] = Field(
        description="根本原因（1〜5項目）",
        min_length=1,
        max_length=5,
    )
    evidence: list[str] = Field(
        description="リサーチからのエビデンス・裏付け",
        min_length=1,
    )
    priority_score: float = Field(
        description="優先度スコア（1.0-10.0、影響度×緊急度ベース）",
        ge=1.0,
        le=10.0,
    )
    affected_stakeholders: list[str] = Field(
        description="影響を受けるステークホルダー",
        default_factory=list,
    )


class ChallengeRelationship(BaseModel):
    """課題間の関係性."""

    source_id: str = Field(
        description="起点の課題ID",
        pattern=r"^CH-\d{3}$",
    )
    target_id: str = Field(
        description="終点の課題ID",
        pattern=r"^CH-\d{3}$",
    )
    relationship_type: str = Field(
        description="関係の種類（例: 因果関係、依存関係、相互強化）",
    )
    description: str = Field(description="関係性の説明")


class RecommendedAngle(BaseModel):
    """ホワイトペーパーの推奨アングル."""

    angle_title: str = Field(description="アングルのタイトル")
    rationale: str = Field(description="このアングルを推奨する理由")
    target_challenges: list[str] = Field(
        description="このアングルでカバーする課題IDリスト",
        min_length=1,
    )
    expected_appeal: str = Field(description="期待される訴求ポイント")


class ResearchCoverage(BaseModel):
    """リサーチカバレッジ評価."""

    coverage_score: float = Field(
        description="リサーチの網羅度スコア（0.0-1.0）",
        ge=0.0,
        le=1.0,
    )
    well_covered_areas: list[str] = Field(
        description="十分にカバーされている領域",
        default_factory=list,
    )
    gaps: list[str] = Field(
        description="不足している情報・追加リサーチが必要な領域",
        default_factory=list,
    )
    recommendations: list[str] = Field(
        description="追加リサーチの推奨事項",
        default_factory=list,
    )


class TargetChallengeAnalysis(BaseModel):
    """ターゲット・課題精査の最終出力モデル."""

    target_profile: TargetProfile = Field(description="ターゲットプロファイル")
    challenges: list[Challenge] = Field(
        description="特定された課題リスト（優先度順）",
        min_length=1,
    )
    challenge_relationships: list[ChallengeRelationship] = Field(
        description="課題間の関係性",
        default_factory=list,
    )
    recommended_angles: list[RecommendedAngle] = Field(
        description="ホワイトペーパーの推奨アングル（1〜3つ）",
        min_length=1,
        max_length=3,
    )
    research_coverage: ResearchCoverage = Field(description="リサーチカバレッジ評価")
    executive_summary: str = Field(
        description="エグゼクティブサマリー（分析結果の要約、200文字以上）",
        min_length=200,
    )
