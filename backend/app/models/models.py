from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, Numeric, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Wallet(Base):
    """Wallet model for storing analyzed wallet addresses."""
    __tablename__ = "wallets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    address = Column(String(42), unique=True, nullable=False, index=True)
    proxy_wallet = Column(String(42), index=True)
    name = Column(String(255))
    pseudonym = Column(String(255))
    bio = Column(Text)
    profile_image = Column(Text)
    profile_image_optimized = Column(Text)
    first_seen_at = Column(DateTime(timezone=True))
    last_analyzed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    activities = relationship("Activity", back_populates="wallet", cascade="all, delete-orphan")
    positions = relationship("Position", back_populates="wallet", cascade="all, delete-orphan")
    portfolio_snapshots = relationship("PortfolioSnapshot", back_populates="wallet", cascade="all, delete-orphan")
    analysis_results = relationship("AnalysisResult", back_populates="wallet", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="wallet", cascade="all, delete-orphan")
    analysis_jobs = relationship("AnalysisJob", back_populates="wallet", cascade="all, delete-orphan")


class Market(Base):
    """Market model for storing market metadata."""
    __tablename__ = "markets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    condition_id = Column(String(66), unique=True, nullable=False, index=True)
    title = Column(Text, nullable=False)
    slug = Column(String(255), index=True)
    event_slug = Column(String(255))
    icon = Column(Text)
    primary_category = Column(String(50), index=True)
    subcategory = Column(String(100))
    keywords = Column(ARRAY(Text))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    activities = relationship("Activity", back_populates="market")
    positions = relationship("Position", back_populates="market")


class Activity(Base):
    """Activity model for storing all trading activities."""
    __tablename__ = "activities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    market_id = Column(UUID(as_uuid=True), ForeignKey("markets.id"))
    transaction_hash = Column(String(66), unique=True)
    proxy_wallet = Column(String(42), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    condition_id = Column(String(66), nullable=False, index=True)
    activity_type = Column(String(20), nullable=False, index=True)
    size = Column(Numeric(30, 10), nullable=False)
    usdc_size = Column(Numeric(30, 10), nullable=False)
    price = Column(Numeric(10, 8))
    asset = Column(String(20))
    side = Column(String(10))
    outcome_index = Column(Integer)
    outcome = Column(String(10))
    position_pct_of_portfolio = Column(Numeric(10, 4))
    risk_size_classification = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="activities")
    market = relationship("Market", back_populates="activities")


class Position(Base):
    """Position model for tracking position lifecycle."""
    __tablename__ = "positions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    market_id = Column(UUID(as_uuid=True), ForeignKey("markets.id"))
    condition_id = Column(String(66), nullable=False, index=True)
    outcome = Column(String(10), nullable=False)

    # Entry data
    first_entry_at = Column(DateTime(timezone=True))
    avg_entry_price = Column(Numeric(10, 8))
    total_entry_size = Column(Numeric(30, 10))
    total_entry_usdc = Column(Numeric(30, 10))

    # Lifecycle tracking
    lowest_price = Column(Numeric(10, 8))
    lowest_price_at = Column(DateTime(timezone=True))
    highest_price = Column(Numeric(10, 8))
    highest_price_at = Column(DateTime(timezone=True))

    # Exit data
    exit_at = Column(DateTime(timezone=True))
    exit_type = Column(String(20))
    avg_exit_price = Column(Numeric(10, 8))
    total_exit_size = Column(Numeric(30, 10))
    total_exit_usdc = Column(Numeric(30, 10))

    # Computed metrics
    drawdown_pct = Column(Numeric(10, 4))
    recovery_pct = Column(Numeric(10, 4))
    final_pnl_pct = Column(Numeric(10, 4))
    final_pnl_usdc = Column(Numeric(30, 10))
    outcome_status = Column(String(30), index=True)
    hold_days = Column(Numeric(10, 2))

    # Portfolio context
    position_pct_of_portfolio = Column(Numeric(10, 4))
    risk_size_classification = Column(String(20))

    is_open = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="positions")
    market = relationship("Market", back_populates="positions")


class PortfolioSnapshot(Base):
    """Portfolio snapshot model for tracking portfolio value over time."""
    __tablename__ = "portfolio_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    portfolio_value = Column(Numeric(30, 10), nullable=False)
    activity_id = Column(UUID(as_uuid=True), ForeignKey("activities.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="portfolio_snapshots")


class AnalysisResult(Base):
    """Analysis result model for caching computed analytics."""
    __tablename__ = "analysis_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_type = Column(String(50), nullable=False, index=True)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    category_filter = Column(String(50))
    subcategory_filter = Column(String(100))
    result_data = Column(JSONB, nullable=False)
    computed_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="analysis_results")


class Report(Base):
    """Report model for storing generated reports."""
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    report_type = Column(String(20), nullable=False)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    category_filter = Column(String(50))
    file_path = Column(Text)
    file_size = Column(Integer)
    status = Column(String(20), default="PENDING", index=True)
    error_message = Column(Text)
    generated_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="reports")


class AnalysisJob(Base):
    """Analysis job model for tracking background analysis jobs."""
    __tablename__ = "analysis_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    job_type = Column(String(50), nullable=False)
    status = Column(String(20), default="PENDING", index=True)
    progress = Column(Integer, default=0)
    total_items = Column(Integer)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    wallet = relationship("Wallet", back_populates="analysis_jobs")
