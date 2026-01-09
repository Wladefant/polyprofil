-- PolyProfil Database Schema
-- Initial migration for Polymarket Profile Analyzer

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Wallets table: stores wallet addresses being analyzed
CREATE TABLE wallets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    address VARCHAR(42) UNIQUE NOT NULL,
    proxy_wallet VARCHAR(42),
    name VARCHAR(255),
    pseudonym VARCHAR(255),
    bio TEXT,
    profile_image TEXT,
    profile_image_optimized TEXT,
    first_seen_at TIMESTAMP WITH TIME ZONE,
    last_analyzed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_wallets_address ON wallets(address);
CREATE INDEX idx_wallets_proxy_wallet ON wallets(proxy_wallet);

-- Markets table: stores market metadata
CREATE TABLE markets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    condition_id VARCHAR(66) UNIQUE NOT NULL,
    title TEXT NOT NULL,
    slug VARCHAR(255),
    event_slug VARCHAR(255),
    icon TEXT,
    primary_category VARCHAR(50),
    subcategory VARCHAR(100),
    keywords TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_markets_condition_id ON markets(condition_id);
CREATE INDEX idx_markets_slug ON markets(slug);
CREATE INDEX idx_markets_category ON markets(primary_category);
CREATE INDEX idx_markets_keywords ON markets USING GIN(keywords);

-- Activities table: stores all trading activities
CREATE TABLE activities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    market_id UUID REFERENCES markets(id),
    transaction_hash VARCHAR(66) UNIQUE,
    proxy_wallet VARCHAR(42) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    condition_id VARCHAR(66) NOT NULL,
    activity_type VARCHAR(20) NOT NULL, -- TRADE, REDEEM, SPLIT, MERGE, REWARD, CONVERSION
    size DECIMAL(30, 10) NOT NULL,
    usdc_size DECIMAL(30, 10) NOT NULL,
    price DECIMAL(10, 8),
    asset VARCHAR(20),
    side VARCHAR(10), -- BUY, SELL
    outcome_index INTEGER,
    outcome VARCHAR(10), -- YES, NO

    -- Enriched fields
    position_pct_of_portfolio DECIMAL(10, 4),
    risk_size_classification VARCHAR(20), -- MICRO, SMALL, MEDIUM, LARGE, EXTREME

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_activities_wallet_id ON activities(wallet_id);
CREATE INDEX idx_activities_timestamp ON activities(timestamp);
CREATE INDEX idx_activities_condition_id ON activities(condition_id);
CREATE INDEX idx_activities_type ON activities(activity_type);
CREATE INDEX idx_activities_wallet_timestamp ON activities(wallet_id, timestamp DESC);
CREATE INDEX idx_activities_wallet_type ON activities(wallet_id, activity_type);

-- Positions table: tracks position lifecycle
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    market_id UUID REFERENCES markets(id),
    condition_id VARCHAR(66) NOT NULL,
    outcome VARCHAR(10) NOT NULL, -- YES, NO

    -- Entry data
    first_entry_at TIMESTAMP WITH TIME ZONE,
    avg_entry_price DECIMAL(10, 8),
    total_entry_size DECIMAL(30, 10),
    total_entry_usdc DECIMAL(30, 10),

    -- Lifecycle tracking
    lowest_price DECIMAL(10, 8),
    lowest_price_at TIMESTAMP WITH TIME ZONE,
    highest_price DECIMAL(10, 8),
    highest_price_at TIMESTAMP WITH TIME ZONE,

    -- Exit data
    exit_at TIMESTAMP WITH TIME ZONE,
    exit_type VARCHAR(20), -- SELL, REDEEM
    avg_exit_price DECIMAL(10, 8),
    total_exit_size DECIMAL(30, 10),
    total_exit_usdc DECIMAL(30, 10),

    -- Computed metrics
    drawdown_pct DECIMAL(10, 4),
    recovery_pct DECIMAL(10, 4),
    final_pnl_pct DECIMAL(10, 4),
    final_pnl_usdc DECIMAL(30, 10),
    outcome_status VARCHAR(30), -- RECOVERED_AND_WON, RECOVERED_PARTIAL, LOSS, SEVERE_LOSS, OPEN
    hold_days DECIMAL(10, 2),

    -- Portfolio context
    position_pct_of_portfolio DECIMAL(10, 4),
    risk_size_classification VARCHAR(20),

    is_open BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_positions_wallet_id ON positions(wallet_id);
CREATE INDEX idx_positions_condition_id ON positions(condition_id);
CREATE INDEX idx_positions_is_open ON positions(is_open);
CREATE INDEX idx_positions_outcome_status ON positions(outcome_status);
CREATE INDEX idx_positions_wallet_open ON positions(wallet_id, is_open);

-- Portfolio snapshots table: tracks portfolio value over time
CREATE TABLE portfolio_snapshots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    portfolio_value DECIMAL(30, 10) NOT NULL,
    activity_id UUID REFERENCES activities(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_portfolio_snapshots_wallet_id ON portfolio_snapshots(wallet_id);
CREATE INDEX idx_portfolio_snapshots_timestamp ON portfolio_snapshots(timestamp);
CREATE INDEX idx_portfolio_snapshots_wallet_timestamp ON portfolio_snapshots(wallet_id, timestamp);

-- Analysis results table: caches computed analytics
CREATE TABLE analysis_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    analysis_type VARCHAR(50) NOT NULL, -- PORTFOLIO_HEAT, WIN_LOSS, DRAWDOWN_RECOVERY, CATEGORY_PERFORMANCE, etc.
    start_date TIMESTAMP WITH TIME ZONE,
    end_date TIMESTAMP WITH TIME ZONE,
    category_filter VARCHAR(50),
    subcategory_filter VARCHAR(100),
    result_data JSONB NOT NULL,
    computed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_analysis_results_wallet_id ON analysis_results(wallet_id);
CREATE INDEX idx_analysis_results_type ON analysis_results(analysis_type);
CREATE INDEX idx_analysis_results_wallet_type ON analysis_results(wallet_id, analysis_type);
CREATE INDEX idx_analysis_results_expires ON analysis_results(expires_at);

-- Reports table: stores generated reports
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    report_type VARCHAR(20) NOT NULL, -- JSON, CSV, PDF
    start_date TIMESTAMP WITH TIME ZONE,
    end_date TIMESTAMP WITH TIME ZONE,
    category_filter VARCHAR(50),
    file_path TEXT,
    file_size INTEGER,
    status VARCHAR(20) DEFAULT 'PENDING', -- PENDING, GENERATING, COMPLETED, FAILED
    error_message TEXT,
    generated_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_reports_wallet_id ON reports(wallet_id);
CREATE INDEX idx_reports_status ON reports(status);

-- Analysis jobs table: tracks background analysis jobs
CREATE TABLE analysis_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    wallet_id UUID NOT NULL REFERENCES wallets(id) ON DELETE CASCADE,
    job_type VARCHAR(50) NOT NULL, -- FETCH_ACTIVITIES, COMPUTE_ANALYTICS, GENERATE_REPORT
    status VARCHAR(20) DEFAULT 'PENDING', -- PENDING, RUNNING, COMPLETED, FAILED
    progress INTEGER DEFAULT 0,
    total_items INTEGER,
    start_date TIMESTAMP WITH TIME ZONE,
    end_date TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_analysis_jobs_wallet_id ON analysis_jobs(wallet_id);
CREATE INDEX idx_analysis_jobs_status ON analysis_jobs(status);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_wallets_updated_at BEFORE UPDATE ON wallets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_markets_updated_at BEFORE UPDATE ON markets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_positions_updated_at BEFORE UPDATE ON positions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
