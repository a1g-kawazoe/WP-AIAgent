"""共有Enum定義 - 業界、企業規模、役職、成熟度."""

from enum import Enum


class IndustryCategory(str, Enum):
    """業界カテゴリ."""

    MANUFACTURING = "製造業"
    IT_TELECOM = "IT・通信"
    FINANCE = "金融・保険"
    RETAIL = "小売・流通"
    HEALTHCARE = "医療・ヘルスケア"
    CONSTRUCTION = "建設・不動産"
    EDUCATION = "教育"
    GOVERNMENT = "官公庁・自治体"
    ENERGY = "エネルギー"
    LOGISTICS = "物流・運輸"
    MEDIA = "メディア・広告"
    CONSULTING = "コンサルティング"
    OTHER = "その他"


class CompanySize(str, Enum):
    """企業規模."""

    STARTUP = "スタートアップ（〜50名）"
    SMALL = "中小企業（51〜300名）"
    MEDIUM = "中堅企業（301〜1000名）"
    LARGE = "大企業（1001〜5000名）"
    ENTERPRISE = "エンタープライズ（5001名〜）"


class DecisionMakerRole(str, Enum):
    """意思決定者の役職レベル."""

    C_LEVEL = "経営層（CxO）"
    VP_DIRECTOR = "本部長・部長"
    MANAGER = "課長・マネージャー"
    TEAM_LEAD = "チームリーダー"
    SPECIALIST = "専門職・担当者"


class MaturityLevel(str, Enum):
    """課題に対する成熟度."""

    UNAWARE = "未認知"
    AWARE = "課題認知"
    EXPLORING = "情報収集中"
    EVALUATING = "比較検討中"
    READY = "導入準備中"
