"""Report generation API routes."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
from uuid import UUID
import uuid
import json
import csv
import os

from app.core.database import get_db
from app.schemas import GenerateReportRequest, ReportResponse
from app.services import get_polymarket_client, get_categorization_service, get_analytics_engine
from app.models import Wallet, Report
from sqlalchemy import select

router = APIRouter(prefix="/reports", tags=["reports"])

REPORTS_DIR = "reports"


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: GenerateReportRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a report for a wallet.

    Supported formats:
    - JSON: Full analytics data
    - CSV: Tabular position data
    - PDF: Formatted report with charts (not implemented yet)
    """
    wallet_address = request.wallet_address.lower()

    # Get or create wallet
    result = await db.execute(select(Wallet).where(Wallet.address == wallet_address))
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = Wallet(address=wallet_address)
        db.add(wallet)
        await db.flush()

    # Create report record
    report = Report(
        wallet_id=wallet.id,
        report_type=request.report_type,
        status="PENDING"
    )
    db.add(report)
    await db.commit()

    # Start background generation
    background_tasks.add_task(
        generate_report_task,
        str(report.id),
        wallet_address,
        request.report_type,
        request.date_range.preset,
        request.category_filter
    )

    return ReportResponse(
        id=report.id,
        wallet_address=wallet_address,
        report_type=request.report_type,
        status="PENDING",
        created_at=report.created_at
    )


async def generate_report_task(
    report_id: str,
    wallet_address: str,
    report_type: str,
    preset: str,
    category_filter: Optional[str]
):
    """Background task to generate report."""
    from app.core.database import AsyncSessionLocal
    from app.api.routes.profiles import get_date_range

    async with AsyncSessionLocal() as db:
        try:
            report = await db.get(Report, uuid.UUID(report_id))
            report.status = "GENERATING"
            await db.commit()

            # Get date range
            analysis_start, analysis_end = get_date_range(preset, None, None)

            # Fetch and analyze data
            client = await get_polymarket_client()
            activities = await client.fetch_activities_by_date_range(
                wallet_address, analysis_start, analysis_end
            )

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
            category_performance = engine.analyze_category_performance(positions, category_filter)
            recommendations = engine.generate_recommendations(
                win_loss, drawdown_recovery, position_sizing, category_performance
            )

            # Create reports directory
            os.makedirs(REPORTS_DIR, exist_ok=True)

            # Generate report based on type
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            file_name = f"{wallet_address[:10]}_{timestamp}"

            if report_type == "JSON":
                file_path = os.path.join(REPORTS_DIR, f"{file_name}.json")
                report_data = {
                    "wallet_address": wallet_address,
                    "generated_at": datetime.utcnow().isoformat(),
                    "analysis_period": {
                        "start": analysis_start.isoformat(),
                        "end": analysis_end.isoformat()
                    },
                    "total_activities": len(activities),
                    "portfolio_heat": portfolio_heat,
                    "win_loss": win_loss,
                    "position_sizing": position_sizing,
                    "drawdown_recovery": drawdown_recovery,
                    "redeem_sell": redeem_sell,
                    "category_performance": category_performance,
                    "recommendations": recommendations
                }
                with open(file_path, "w") as f:
                    json.dump(report_data, f, indent=2, default=str)

            elif report_type == "CSV":
                file_path = os.path.join(REPORTS_DIR, f"{file_name}.csv")
                with open(file_path, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        "Market", "Category", "Entry Price", "Lowest Price", "Exit Price",
                        "Drawdown %", "Final PnL %", "Outcome", "Hold Days"
                    ])
                    for detail in drawdown_recovery.get("details", []):
                        writer.writerow([
                            detail.get("title", ""),
                            detail.get("primary_category", ""),
                            f"{detail.get('entry_price', 0):.4f}",
                            f"{detail.get('lowest_price', 0):.4f}",
                            f"{detail.get('exit_price', 0):.4f}",
                            f"{detail.get('drawdown_pct', 0):.2f}",
                            f"{detail.get('final_pnl_pct', 0):.2f}",
                            detail.get("outcome", ""),
                            f"{detail.get('hold_days', 0):.1f}"
                        ])

            else:  # PDF - simplified text file for now
                file_path = os.path.join(REPORTS_DIR, f"{file_name}.txt")
                with open(file_path, "w") as f:
                    f.write(f"POLYPROFIL ANALYSIS REPORT\n")
                    f.write(f"{'='*60}\n\n")
                    f.write(f"Wallet: {wallet_address}\n")
                    f.write(f"Period: {analysis_start.date()} to {analysis_end.date()}\n\n")

                    f.write(f"OVERALL PERFORMANCE\n")
                    f.write(f"{'-'*40}\n")
                    f.write(f"Total Positions: {win_loss.get('total_positions', 0)}\n")
                    f.write(f"Win Rate: {win_loss.get('win_rate', 0)*100:.1f}%\n")
                    f.write(f"Profit Factor: {win_loss.get('profit_factor', 0):.2f}\n")
                    f.write(f"Total PnL: ${win_loss.get('total_pnl_usdc', 0):,.2f}\n\n")

                    f.write(f"RECOMMENDATIONS\n")
                    f.write(f"{'-'*40}\n")
                    for i, rec in enumerate(recommendations, 1):
                        f.write(f"{i}. {rec}\n")

            # Update report record
            report.file_path = file_path
            report.file_size = os.path.getsize(file_path)
            report.status = "COMPLETED"
            report.generated_at = datetime.utcnow()
            await db.commit()

        except Exception as e:
            report.status = "FAILED"
            report.error_message = str(e)
            await db.commit()
            raise


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get report status and metadata."""
    report = await db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    wallet = await db.get(Wallet, report.wallet_id)

    return ReportResponse(
        id=report.id,
        wallet_address=wallet.address if wallet else "",
        report_type=report.report_type,
        status=report.status,
        file_path=report.file_path,
        generated_at=report.generated_at,
        created_at=report.created_at
    )


@router.get("/{report_id}/download")
async def download_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Download a generated report."""
    report = await db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.status != "COMPLETED":
        raise HTTPException(status_code=400, detail="Report not ready for download")

    if not report.file_path or not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="Report file not found")

    # Determine media type
    media_types = {
        "JSON": "application/json",
        "CSV": "text/csv",
        "PDF": "application/pdf"
    }
    media_type = media_types.get(report.report_type, "application/octet-stream")

    return FileResponse(
        report.file_path,
        media_type=media_type,
        filename=os.path.basename(report.file_path)
    )
