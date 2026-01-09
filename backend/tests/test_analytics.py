"""Tests for analytics engine."""
import pytest
from app.services.analytics import AnalyticsEngine


@pytest.fixture
def analytics_engine():
    return AnalyticsEngine()


@pytest.fixture
def sample_activities():
    """Sample trading activities for testing."""
    return [
        {
            "proxyWallet": "0x123",
            "timestamp": 1704067200,  # Jan 1, 2024
            "conditionId": "0xabc",
            "type": "TRADE",
            "size": 100,
            "usdcSize": 50.0,
            "price": 0.50,
            "side": "BUY",
            "outcome": "YES",
            "title": "Will Bitcoin hit 100k?",
            "slug": "bitcoin-100k",
        },
        {
            "proxyWallet": "0x123",
            "timestamp": 1704153600,  # Jan 2, 2024
            "conditionId": "0xabc",
            "type": "TRADE",
            "size": 100,
            "usdcSize": 70.0,
            "price": 0.70,
            "side": "SELL",
            "outcome": "YES",
            "title": "Will Bitcoin hit 100k?",
            "slug": "bitcoin-100k",
        },
        {
            "proxyWallet": "0x123",
            "timestamp": 1704240000,  # Jan 3, 2024
            "conditionId": "0xdef",
            "type": "TRADE",
            "size": 200,
            "usdcSize": 100.0,
            "price": 0.50,
            "side": "BUY",
            "outcome": "NO",
            "title": "Trump wins 2024?",
            "slug": "trump-2024",
        },
        {
            "proxyWallet": "0x123",
            "timestamp": 1704326400,  # Jan 4, 2024
            "conditionId": "0xdef",
            "type": "REDEEM",
            "size": 200,
            "usdcSize": 0.0,  # Lost
            "outcome": "NO",
            "title": "Trump wins 2024?",
            "slug": "trump-2024",
        },
    ]


class TestPortfolioHeat:
    def test_empty_activities(self, analytics_engine):
        result = analytics_engine.analyze_portfolio_heat([])
        assert result["avg_portfolio_usdc"] == 0
        assert result["is_small_account"] is True

    def test_portfolio_calculation(self, analytics_engine, sample_activities):
        result = analytics_engine.analyze_portfolio_heat(sample_activities)
        assert result["avg_portfolio_usdc"] >= 0
        assert "portfolio_volatility" in result


class TestPositionSizing:
    def test_size_classification(self, analytics_engine):
        assert analytics_engine._classify_size(0.5) == "MICRO"
        assert analytics_engine._classify_size(3) == "SMALL"
        assert analytics_engine._classify_size(7) == "MEDIUM"
        assert analytics_engine._classify_size(15) == "LARGE"
        assert analytics_engine._classify_size(30) == "EXTREME"

    def test_normalize_positions(self, analytics_engine, sample_activities):
        result = analytics_engine.normalize_position_sizing(sample_activities, 1000)

        trades = [a for a in result if a.get("type") == "TRADE"]
        for trade in trades:
            assert "position_pct_of_portfolio" in trade
            assert "risk_size_classification" in trade


class TestPositionLifecycle:
    def test_build_lifecycles(self, analytics_engine, sample_activities):
        positions = analytics_engine.build_position_lifecycles(sample_activities)

        assert len(positions) == 2  # Two different markets

        # Check Bitcoin position
        btc_key = "0xabc_YES"
        assert btc_key in positions
        assert len(positions[btc_key]["entries"]) == 1
        assert len(positions[btc_key]["exits"]) == 1


class TestDrawdownRecovery:
    def test_drawdown_analysis(self, analytics_engine, sample_activities):
        positions = analytics_engine.build_position_lifecycles(sample_activities)
        result = analytics_engine.analyze_drawdown_recovery(positions)

        assert "total_positions_analyzed" in result
        assert "recovery_win_rate" in result
        assert "recommended_stop_loss" in result


class TestWinLossAnalysis:
    def test_win_loss_calculation(self, analytics_engine, sample_activities):
        positions = analytics_engine.build_position_lifecycles(sample_activities)
        result = analytics_engine.analyze_win_loss(positions)

        assert result["total_positions"] == 2
        assert result["wins"] == 1  # Bitcoin was a win
        assert result["losses"] == 1  # Trump was a loss
        assert result["win_rate"] == 0.5


class TestRecommendations:
    def test_generate_recommendations(self, analytics_engine):
        win_loss = {
            "win_rate": 0.4,
            "profit_factor": 0.8,
            "total_positions": 100,
        }
        drawdown = {
            "positions_over_50pct_drawdown_recovery_rate": 0.1,
            "recommended_stop_loss": 30,
        }
        sizing = {
            "extreme_count": 10,
        }
        category = []

        recs = analytics_engine.generate_recommendations(
            win_loss, drawdown, sizing, category
        )

        assert len(recs) > 0
        assert any("win rate" in r.lower() for r in recs)
