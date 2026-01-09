// API Types for PolyProfil

export type ActivityType = 'TRADE' | 'REDEEM' | 'SPLIT' | 'MERGE' | 'REWARD' | 'CONVERSION';
export type Side = 'BUY' | 'SELL';
export type Outcome = 'YES' | 'NO';
export type RiskSizeClassification = 'MICRO' | 'SMALL' | 'MEDIUM' | 'LARGE' | 'EXTREME';
export type OutcomeStatus = 'RECOVERED_AND_WON' | 'RECOVERED_PARTIAL' | 'LOSS' | 'SEVERE_LOSS' | 'OPEN';
export type ReportType = 'JSON' | 'CSV' | 'PDF';
export type JobStatus = 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
export type DatePreset = '3m' | '6m' | '1y' | '2y' | 'all';

// Request/Response Types
export interface DateRangeRequest {
  start_date?: string;
  end_date?: string;
  preset?: DatePreset;
}

export interface AnalyzeProfileRequest {
  wallet_address: string;
  date_range?: DateRangeRequest;
  category_filter?: string;
  subcategory_filter?: string;
}

export interface AnalyzeProfileResponse {
  job_id: string;
  wallet_address: string;
  status: JobStatus;
  message: string;
}

// Analytics Types
export interface PortfolioHeatAnalysis {
  avg_portfolio_usdc: number;
  min_portfolio_usdc: number;
  max_portfolio_usdc: number;
  portfolio_volatility: number;
  is_small_account: boolean;
  is_large_account: boolean;
}

export interface WinLossAnalysis {
  total_positions: number;
  wins: number;
  losses: number;
  win_rate: number;
  avg_win_pct: number;
  avg_loss_pct: number;
  profit_factor: number;
  total_pnl_usdc: number;
  total_pnl_pct: number;
  best_trade_pnl: number;
  worst_trade_pnl: number;
  avg_hold_days_winners: number;
  avg_hold_days_losers: number;
}

export interface PositionSizingAnalysis {
  micro_count: number;
  micro_win_rate: number;
  small_count: number;
  small_win_rate: number;
  medium_count: number;
  medium_win_rate: number;
  large_count: number;
  large_win_rate: number;
  extreme_count: number;
  extreme_win_rate: number;
  size_loss_correlation: number;
}

export interface DrawdownRecoveryAnalysis {
  total_positions_analyzed: number;
  recovered_and_won_count: number;
  severe_loss_count: number;
  recovery_win_rate: number;
  avg_drawdown_for_winners: number;
  avg_drawdown_for_losers: number;
  positions_over_50pct_drawdown_recovery_rate: number;
  recommended_stop_loss: number;
}

export interface RedeemSellAnalysis {
  total_exits: number;
  redeem_count: number;
  sell_count: number;
  redeem_win_rate: number;
  sell_win_rate: number;
  redeem_avg_pnl: number;
  sell_avg_pnl: number;
  loss_redeems_count: number;
  avg_hold_time_to_loss: number;
}

export interface CategoryPerformance {
  category: string;
  subcategory?: string;
  total_positions: number;
  win_count: number;
  loss_count: number;
  win_rate: number;
  avg_win_pct: number;
  avg_loss_pct: number;
  profit_factor: number;
}

export interface FullAnalyticsResponse {
  wallet_address: string;
  analysis_period_start: string;
  analysis_period_end: string;
  total_activities: number;
  portfolio_heat: PortfolioHeatAnalysis;
  win_loss: WinLossAnalysis;
  position_sizing: PositionSizingAnalysis;
  drawdown_recovery: DrawdownRecoveryAnalysis;
  redeem_sell: RedeemSellAnalysis;
  category_performance: CategoryPerformance[];
  recommendations: string[];
}

// Activity Types
export interface Activity {
  id: string;
  proxy_wallet: string;
  timestamp: string;
  condition_id: string;
  activity_type: ActivityType;
  size: number;
  usdc_size: number;
  transaction_hash?: string;
  price?: number;
  asset?: string;
  side?: Side;
  outcome_index?: number;
  outcome?: Outcome;
  title?: string;
  slug?: string;
  primary_category?: string;
  subcategory?: string;
  position_pct_of_portfolio?: number;
  risk_size_classification?: RiskSizeClassification;
}

export interface ActivityListResponse {
  data: Activity[];
  total: number;
  offset: number;
  limit: number;
}

// Position Types
export interface Position {
  id: string;
  condition_id: string;
  outcome: Outcome;
  title?: string;
  slug?: string;
  primary_category?: string;
  first_entry_at?: string;
  avg_entry_price?: number;
  total_entry_usdc?: number;
  lowest_price?: number;
  exit_at?: string;
  exit_type?: string;
  avg_exit_price?: number;
  total_exit_usdc?: number;
  drawdown_pct?: number;
  recovery_pct?: number;
  final_pnl_pct?: number;
  final_pnl_usdc?: number;
  outcome_status?: OutcomeStatus;
  hold_days?: number;
  position_pct_of_portfolio?: number;
  risk_size_classification?: RiskSizeClassification;
  is_open: boolean;
}

export interface PositionListResponse {
  data: Position[];
  total: number;
}

// Report Types
export interface GenerateReportRequest {
  wallet_address: string;
  report_type: ReportType;
  date_range?: DateRangeRequest;
  category_filter?: string;
}

export interface ReportResponse {
  id: string;
  wallet_address: string;
  report_type: ReportType;
  status: JobStatus;
  file_path?: string;
  generated_at?: string;
  created_at: string;
}

// Job Status
export interface JobStatusResponse {
  id: string;
  job_type: string;
  status: JobStatus;
  progress: number;
  total_items?: number;
  error_message?: string;
  started_at?: string;
  completed_at?: string;
}
