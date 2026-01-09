"""Profile analysis API routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime, timedelta
from uuid import UUID
import uuid

from app.core.database import get_db
from app.core.redis import get_redis, CacheService
from app.schemas import (
    AnalyzeProfileRequest, AnalyzeProfileResponse,
    FullAnalyticsResponse, ActivityListResponse, PositionListResponse,
    JobStatusResponse, WalletResponse, WalletCreate
)
from app.services import get_polymarket_client, get_categorization_service, get_analytics_engine
from app.models import Wallet, Activity, Position, AnalysisJob
from sqlalchemy import select, and_

router = APIRouter(prefix="/profiles", tags=["profiles"])


def get_date_range(preset: str, start_date: Optional[datetime], end_date: Optional[datetime]):
    """Convert preset or custom dates to datetime range."""
    now = datetime.utcnow()

    if start_date and end_date:
        return start_date, end_date

    presets = {
        "3m": timedelta(days=90),
        "6m": timedelta(days=180),
        "1y": timedelta(days=365),
        "2y": timedelta(days=730),
        "all": timedelta(days=3650)  # ~10 years
    }

    delta = presets.get(preset, timedelta(days=365))
    return now - delta, now


@router.post("/analyze", response_model=AnalyzeProfileResponse)
async def analyze_profile(
    request: AnalyzeProfileRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Start analysis for a wallet address.

    This initiates a background job to:
    1. Fetch all activities from Polymarket API
    2. Compute analytics
    3. Store results in database
    """
    wallet_address = request.wallet_address.lower()

    # Get or create wallet
    result = await db.execute(select(Wallet).where(Wallet.address == wallet_address))
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = Wallet(address=wallet_address)
        db.add(wallet)
        await db.flush()

    # Create analysis job
    start_date, end_date = get_date_range(
        request.date_range.preset,
        request.date_range.start_date,
        request.date_range.end_date
    )

    job = AnalysisJob(
        wallet_id=wallet.id,
        job_type="FULL_ANALYSIS",
        status="PENDING",
        start_date=start_date,
        end_date=end_date
    )
    db.add(job)
    await db.commit()

    # Start background analysis
    background_tasks.add_task(
        run_analysis_job,
        str(job.id),
        wallet_address,
        start_date,
        end_date,
        request.category_filter,
        request.subcategory_filter
    )

    return AnalyzeProfileResponse(
        job_id=job.id,
        wallet_address=wallet_address,
        status="PENDING",
        message=f"Analysis started for {wallet_address}"
    )


async def run_analysis_job(
    job_id: str,
    wallet_address: str,
    start_date: datetime,
    end_date: datetime,
    category_filter: Optional[str],
    subcategory_filter: Optional[str]
):
    """Background task to run full analysis."""
    from app.core.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        try:
            # Update job status
            job = await db.get(AnalysisJob, uuid.UUID(job_id))
            job.status = "RUNNING"
            job.started_at = datetime.utcnow()
            await db.commit()

            # Fetch activities
            client = await get_polymarket_client()
            activities = await client.fetch_activities_by_date_range(
                wallet_address, start_date, end_date
            )

            job.progress = 30
            job.total_items = len(activities)
            await db.commit()

            # Categorize activities
            categorizer = get_categorization_service()
            activities = categorizer.categorize_activities(activities)

            job.progress = 50
            await db.commit()

            # Run analytics
            engine = get_analytics_engine()

            # Portfolio heat
            portfolio_heat = engine.analyze_portfolio_heat(activities)

            # Normalize position sizing
            activities = engine.normalize_position_sizing(
                activities,
                portfolio_heat["avg_portfolio_usdc"]
            )

            job.progress = 70
            await db.commit()

            # Build position lifecycles
            positions = engine.build_position_lifecycles(activities)

            # Compute all analytics
            win_loss = engine.analyze_win_loss(positions)
            drawdown_recovery = engine.analyze_drawdown_recovery(positions)
            position_sizing = engine.analyze_position_sizing(activities)
            redeem_sell = engine.analyze_redeem_sell_behavior(activities, positions)
            category_performance = engine.analyze_category_performance(
                positions, category_filter, subcategory_filter
            )
            recommendations = engine.generate_recommendations(
                win_loss, drawdown_recovery, position_sizing, category_performance
            )

            job.progress = 90
            await db.commit()

            # Store activities in database
            wallet = (await db.execute(
                select(Wallet).where(Wallet.address == wallet_address)
            )).scalar_one()

            # Update wallet last analyzed
            wallet.last_analyzed_at = datetime.utcnow()

            # Complete job
            job.status = "COMPLETED"
            job.progress = 100
            job.completed_at = datetime.utcnow()
            await db.commit()

        except Exception as e:
            job.status = "FAILED"
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            await db.commit()
            raise


@router.get("/{wallet_address}/analytics", response_model=FullAnalyticsResponse)
async def get_analytics(
    wallet_address: str,
    preset: str = Query("1y", description="Time range preset"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
):
    """
    Get computed analytics for a wallet.

    Returns comprehensive analysis including:
    - Portfolio heat
    - Win/loss stats
    - Position sizing distribution
    - Drawdown recovery analysis
    - Redeem vs sell behavior
    - Category performance
    - Recommendations
    """
    wallet_address = wallet_address.lower()

    # Get date range
    analysis_start, analysis_end = get_date_range(preset, start_date, end_date)

    # Check cache first (if Redis available)
    redis = await get_redis()
    cached = None
    cache = None
    cache_key = None
    if redis:
        cache = CacheService(redis)
        cache_key = cache.analytics_key(wallet_address, f"{preset}_{category}_{subcategory}")
        cached = await cache.get(cache_key)
        if cached:
            return FullAnalyticsResponse(**cached)

    # Fetch fresh data
    client = await get_polymarket_client()
    activities = await client.fetch_activities_by_date_range(
        wallet_address, analysis_start, analysis_end
    )

    if not activities:
        raise HTTPException(status_code=404, detail="No activities found for this wallet")

    # Process analytics
    categorizer = get_categorization_service()
    activities = categorizer.categorize_activities(activities)

    engine = get_analytics_engine()
    portfolio_heat = engine.analyze_portfolio_heat(activities)
    activities = engine.normalize_position_sizing(activities, portfolio_heat["avg_portfolio_usdc"])
    positions = engine.build_position_lifecycles(activities)

    win_loss = engine.analyze_win_loss(positions)
    drawdown_recovery = engine.analyze_drawdown_recovery(positions)
    position_sizing = engine.analyze_position_sizing(activities)
    redeem_sell = engine.analyze_redeem_sell_behavior(activities, positions)
    category_performance = engine.analyze_category_performance(positions, category, subcategory)
    recommendations = engine.generate_recommendations(
        win_loss, drawdown_recovery, position_sizing, category_performance
    )

    result = {
        "wallet_address": wallet_address,
        "analysis_period_start": analysis_start,
        "analysis_period_end": analysis_end,
        "total_activities": len(activities),
        "portfolio_heat": portfolio_heat,
        "win_loss": win_loss,
        "position_sizing": position_sizing,
        "drawdown_recovery": {k: v for k, v in drawdown_recovery.items() if k != "details"},
        "redeem_sell": redeem_sell,
        "category_performance": category_performance,
        "recommendations": recommendations
    }

    # Cache result (if Redis available)
    if cache and cache_key:
        await cache.set(cache_key, result, ttl=1800)  # 30 minutes

    return FullAnalyticsResponse(**result)


@router.get("/{wallet_address}/activities")
async def get_activities(
    wallet_address: str,
    preset: str = Query("1y"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    activity_type: Optional[str] = None,
    category: Optional[str] = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    """
    Get activities for a wallet with filtering.
    """
    wallet_address = wallet_address.lower()
    analysis_start, analysis_end = get_date_range(preset, start_date, end_date)

    # Fetch from Polymarket API
    client = await get_polymarket_client()
    activities = await client.fetch_activities_by_date_range(
        wallet_address, analysis_start, analysis_end
    )

    # Categorize
    categorizer = get_categorization_service()
    activities = categorizer.categorize_activities(activities)

    # Filter by type
    if activity_type:
        activities = [a for a in activities if a.get("type") == activity_type]

    # Filter by category
    if category:
        activities = categorizer.filter_by_category(activities, category=category)

    # Paginate
    total = len(activities)
    activities = activities[offset:offset + limit]

    return {
        "data": activities,
        "total": total,
        "offset": offset,
        "limit": limit
    }


@router.get("/{wallet_address}/positions", response_model=PositionListResponse)
async def get_positions(
    wallet_address: str,
    preset: str = Query("1y"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    is_open: Optional[bool] = None,
    outcome_status: Optional[str] = None,
):
    """
    Get position lifecycle data for a wallet.
    """
    wallet_address = wallet_address.lower()
    analysis_start, analysis_end = get_date_range(preset, start_date, end_date)

    # Fetch and process
    client = await get_polymarket_client()
    activities = await client.fetch_activities_by_date_range(
        wallet_address, analysis_start, analysis_end
    )

    categorizer = get_categorization_service()
    activities = categorizer.categorize_activities(activities)

    engine = get_analytics_engine()
    positions = engine.build_position_lifecycles(activities)
    drawdown_data = engine.analyze_drawdown_recovery(positions)

    # Convert to response format
    position_list = []
    for detail in drawdown_data.get("details", []):
        position_list.append({
            "id": str(uuid.uuid4()),
            "condition_id": detail["market"].split("_")[0] if "_" in detail["market"] else detail["market"],
            "outcome": detail["market"].split("_")[1] if "_" in detail["market"] else "YES",
            "title": detail.get("title", ""),
            "primary_category": detail.get("primary_category", ""),
            "avg_entry_price": detail.get("entry_price"),
            "lowest_price": detail.get("lowest_price"),
            "avg_exit_price": detail.get("exit_price"),
            "drawdown_pct": detail.get("drawdown_pct"),
            "recovery_pct": detail.get("recovery_pct"),
            "final_pnl_pct": detail.get("final_pnl_pct"),
            "final_pnl_usdc": detail.get("final_pnl_usdc"),
            "outcome_status": detail.get("outcome"),
            "hold_days": detail.get("hold_days"),
            "exit_type": detail.get("exit_type"),
            "is_open": False
        })

    # Filter
    if outcome_status:
        position_list = [p for p in position_list if p.get("outcome_status") == outcome_status]

    return PositionListResponse(
        data=position_list,
        total=len(position_list)
    )


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get status of an analysis job.
    """
    job = await db.get(AnalysisJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return JobStatusResponse(
        id=job.id,
        job_type=job.job_type,
        status=job.status,
        progress=job.progress,
        total_items=job.total_items,
        error_message=job.error_message,
        started_at=job.started_at,
        completed_at=job.completed_at
    )
