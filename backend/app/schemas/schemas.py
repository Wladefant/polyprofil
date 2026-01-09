from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
from uuid import UUID
from decimal import Decimal


# === Enums ===
ActivityType = Literal["TRADE", "REDEEM", "SPLIT", "MERGE", "REWARD", "CONVERSION"]
Side = Literal["BUY", "SELL"]
Outcome = Literal["YES", "NO"]
RiskSizeClassification = Literal["MICRO", "SMALL", "MEDIUM", "LARGE", "EXTREME"]
OutcomeStatus = Literal["RECOVERED_AND_WON", "RECOVERED_PARTIAL", "LOSS", "SEVERE_LOSS", "OPEN"]
ReportType = Literal["JSON", "CSV", "PDF"]
JobStatus = Literal["PENDING", "RUNNING", "COMPLETED", "FAILED"]
AnalysisType = Literal[
    "PORTFOLIO_HEAT", "WIN_LOSS", "DRAWDOWN_RECOVERY",
    "CATEGORY_PERFORMANCE", "POSITION_SIZING", "REDEEM_SELL_BEHAVIOR"
]


# === Base Schemas ===
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True


# === Wallet Schemas ===
class WalletBase(BaseSchema):
    address: str = Field(..., pattern=r"^0x[a-fA-F0-9]{40}$")
    proxy_wallet: Optional[str] = None
    name: Optional[str] = None
    pseudonym: Optional[str] = None
    bio: Optional[str] = None
    profile_image: Optional[str] = None


class WalletCreate(BaseSchema):
    address: str = Field(..., pattern=r"^0x[a-fA-F0-9]{40}$")


class WalletResponse(WalletBase):
    id: UUID
    first_seen_at: Optional[datetime] = None
    last_analyzed_at: Optional[datetime] = None
    created_at: datetime


# === Activity Schemas ===
class ActivityBase(BaseSchema):
    proxy_wallet: str
    timestamp: datetime
    condition_id: str
    activity_type: ActivityType
    size: Decimal
    usdc_size: Decimal
    transaction_hash: Optional[str] = None
    price: Optional[Decimal] = None
    asset: Optional[str] = None
    side: Optional[Side] = None
    outcome_index: Optional[int] = None
    outcome: Optional[Outcome] = None


class ActivityResponse(ActivityBase):
    id: UUID
    title: Optional[str] = None
    slug: Optional[str] = None
    primary_category: Optional[str] = None
    subcategory: Optional[str] = None
    position_pct_of_portfolio: Optional[Decimal] = None
    risk_size_classification: Optional[RiskSizeClassification] = None


class ActivityListResponse(BaseSchema):
    data: List[ActivityResponse]
    total: int
    offset: int
    limit: int


# === Market Schemas ===
class MarketBase(BaseSchema):
    condition_id: str
    title: str
    slug: Optional[str] = None
    event_slug: Optional[str] = None
    icon: Optional[str] = None
    primary_category: Optional[str] = None
    subcategory: Optional[str] = None


class MarketResponse(MarketBase):
    id: UUID
    keywords: List[str] = []


# === Position Schemas ===
class PositionBase(BaseSchema):
    condition_id: str
    outcome: Outcome
    avg_entry_price: Optional[Decimal] = None
    total_entry_usdc: Optional[Decimal] = None
    lowest_price: Optional[Decimal] = None
    exit_type: Optional[str] = None
    avg_exit_price: Optional[Decimal] = None
    total_exit_usdc: Optional[Decimal] = None
    drawdown_pct: Optional[Decimal] = None
    recovery_pct: Optional[Decimal] = None
    final_pnl_pct: Optional[Decimal] = None
    final_pnl_usdc: Optional[Decimal] = None
    outcome_status: Optional[OutcomeStatus] = None
    hold_days: Optional[Decimal] = None
    is_open: bool = True


class PositionResponse(PositionBase):
    id: UUID
    title: Optional[str] = None
    slug: Optional[str] = None
    primary_category: Optional[str] = None
    first_entry_at: Optional[datetime] = None
    exit_at: Optional[datetime] = None
    position_pct_of_portfolio: Optional[Decimal] = None
    risk_size_classification: Optional[RiskSizeClassification] = None


class PositionListResponse(BaseSchema):
    data: List[PositionResponse]
    total: int


# === Analysis Request/Response Schemas ===
class DateRangeRequest(BaseSchema):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    preset: Optional[Literal["3m", "6m", "1y", "2y", "all"]] = "1y"


class AnalyzeProfileRequest(BaseSchema):
    wallet_address: str = Field(..., pattern=r"^0x[a-fA-F0-9]{40}$")
    date_range: DateRangeRequest = DateRangeRequest()
    category_filter: Optional[str] = None
    subcategory_filter: Optional[str] = None


class AnalyzeProfileResponse(BaseSchema):
    job_id: UUID
    wallet_address: str
    status: JobStatus
    message: str


# === Analytics Response Schemas ===
class PortfolioHeatAnalysis(BaseSchema):
    avg_portfolio_usdc: Decimal
    min_portfolio_usdc: Decimal
    max_portfolio_usdc: Decimal
    portfolio_volatility: Decimal
    is_small_account: bool
    is_large_account: bool


class WinLossAnalysis(BaseSchema):
    total_positions: int
    wins: int
    losses: int
    win_rate: Decimal
    avg_win_pct: Decimal
    avg_loss_pct: Decimal
    profit_factor: Decimal
    total_pnl_usdc: Decimal
    total_pnl_pct: Decimal
    best_trade_pnl: Decimal
    worst_trade_pnl: Decimal
    avg_hold_days_winners: Decimal
    avg_hold_days_losers: Decimal


class PositionSizingAnalysis(BaseSchema):
    micro_count: int
    micro_win_rate: Decimal
    small_count: int
    small_win_rate: Decimal
    medium_count: int
    medium_win_rate: Decimal
    large_count: int
    large_win_rate: Decimal
    extreme_count: int
    extreme_win_rate: Decimal
    size_loss_correlation: Decimal


class DrawdownRecoveryAnalysis(BaseSchema):
    total_positions_analyzed: int
    recovered_and_won_count: int
    severe_loss_count: int
    recovery_win_rate: Decimal
    avg_drawdown_for_winners: Decimal
    avg_drawdown_for_losers: Decimal
    positions_over_50pct_drawdown_recovery_rate: Decimal
    recommended_stop_loss: Decimal


class RedeemSellAnalysis(BaseSchema):
    total_exits: int
    redeem_count: int
    sell_count: int
    redeem_win_rate: Decimal
    sell_win_rate: Decimal
    redeem_avg_pnl: Decimal
    sell_avg_pnl: Decimal
    loss_redeems_count: int
    avg_hold_time_to_loss: Decimal


class CategoryPerformance(BaseSchema):
    category: str
    subcategory: Optional[str] = None
    total_positions: int
    win_count: int
    loss_count: int
    win_rate: Decimal
    avg_win_pct: Decimal
    avg_loss_pct: Decimal
    profit_factor: Decimal


class FullAnalyticsResponse(BaseSchema):
    wallet_address: str
    analysis_period_start: datetime
    analysis_period_end: datetime
    total_activities: int
    portfolio_heat: PortfolioHeatAnalysis
    win_loss: WinLossAnalysis
    position_sizing: PositionSizingAnalysis
    drawdown_recovery: DrawdownRecoveryAnalysis
    redeem_sell: RedeemSellAnalysis
    category_performance: List[CategoryPerformance]
    recommendations: List[str]


# === Report Schemas ===
class GenerateReportRequest(BaseSchema):
    wallet_address: str = Field(..., pattern=r"^0x[a-fA-F0-9]{40}$")
    report_type: ReportType = "JSON"
    date_range: DateRangeRequest = DateRangeRequest()
    category_filter: Optional[str] = None


class ReportResponse(BaseSchema):
    id: UUID
    wallet_address: str
    report_type: ReportType
    status: JobStatus
    file_path: Optional[str] = None
    generated_at: Optional[datetime] = None
    created_at: datetime


# === Job Status Schema ===
class JobStatusResponse(BaseSchema):
    id: UUID
    job_type: str
    status: JobStatus
    progress: int
    total_items: Optional[int] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
