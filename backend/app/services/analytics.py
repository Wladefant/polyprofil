"""Analytics engine for computing trading metrics and insights."""
from typing import List, Dict, Optional, Tuple
from decimal import Decimal
from collections import defaultdict
from datetime import datetime
import numpy as np
import structlog

logger = structlog.get_logger()


class AnalyticsEngine:
    """Engine for computing comprehensive trading analytics."""

    # Position size thresholds (% of portfolio)
    SIZE_THRESHOLDS = {
        "MICRO": (0, 1),
        "SMALL": (1, 5),
        "MEDIUM": (5, 10),
        "LARGE": (10, 25),
        "EXTREME": (25, 100)
    }

    def __init__(self):
        pass

    # === Portfolio Heat Analysis ===
    def analyze_portfolio_heat(self, activities: List[Dict]) -> Dict:
        """
        Calculate trader's portfolio value over time and compute heat metrics.

        Returns:
            - Average portfolio size during analysis period
            - Min/max portfolio values
            - Portfolio volatility
            - Account size classification
        """
        if not activities:
            return {
                "avg_portfolio_usdc": 0,
                "min_portfolio_usdc": 0,
                "max_portfolio_usdc": 0,
                "portfolio_volatility": 0,
                "is_small_account": True,
                "is_large_account": False
            }

        cumulative_usdc = Decimal("0")
        portfolio_timeline = []

        for activity in sorted(activities, key=lambda x: x.get("timestamp", 0)):
            activity_type = activity.get("type", "")
            side = activity.get("side", "")
            usdc_size = Decimal(str(activity.get("usdcSize", 0)))

            if activity_type == "TRADE":
                if side == "BUY":
                    cumulative_usdc -= usdc_size  # Money out
                else:
                    cumulative_usdc += usdc_size  # Money in (sale)
            elif activity_type == "REDEEM":
                cumulative_usdc += usdc_size  # Winnings in

            portfolio_timeline.append(float(cumulative_usdc))

        if not portfolio_timeline:
            return self._empty_portfolio_heat()

        portfolio_values = np.array(portfolio_timeline)
        avg_portfolio = float(np.mean(np.abs(portfolio_values)))
        min_portfolio = float(np.min(portfolio_values))
        max_portfolio = float(np.max(portfolio_values))
        volatility = float(np.std(portfolio_values))

        return {
            "avg_portfolio_usdc": avg_portfolio,
            "min_portfolio_usdc": min_portfolio,
            "max_portfolio_usdc": max_portfolio,
            "portfolio_volatility": volatility,
            "is_small_account": avg_portfolio < 10000,
            "is_large_account": avg_portfolio > 100000
        }

    def _empty_portfolio_heat(self) -> Dict:
        return {
            "avg_portfolio_usdc": 0,
            "min_portfolio_usdc": 0,
            "max_portfolio_usdc": 0,
            "portfolio_volatility": 0,
            "is_small_account": True,
            "is_large_account": False
        }

    # === Position Sizing Analysis ===
    def normalize_position_sizing(
        self,
        activities: List[Dict],
        avg_portfolio: float
    ) -> List[Dict]:
        """
        Add normalized position sizing metrics to each activity.
        """
        if avg_portfolio <= 0:
            avg_portfolio = 1  # Prevent division by zero

        for activity in activities:
            if activity.get("type") == "TRADE":
                usdc_size = float(activity.get("usdcSize", 0))
                position_pct = (usdc_size / avg_portfolio) * 100

                activity["position_pct_of_portfolio"] = position_pct
                activity["risk_size_classification"] = self._classify_size(position_pct)

        return activities

    def _classify_size(self, position_pct: float) -> str:
        """Classify position size based on portfolio percentage."""
        for classification, (min_pct, max_pct) in self.SIZE_THRESHOLDS.items():
            if min_pct <= position_pct < max_pct:
                return classification
        return "EXTREME"

    def analyze_position_sizing(self, activities: List[Dict]) -> Dict:
        """
        Analyze position sizing distribution and correlation with outcomes.
        """
        trades = [a for a in activities if a.get("type") == "TRADE" and a.get("side") == "BUY"]

        if not trades:
            return self._empty_position_sizing()

        # Group by size classification
        size_groups = defaultdict(list)
        for trade in trades:
            classification = trade.get("risk_size_classification", "MICRO")
            size_groups[classification].append(trade)

        result = {}
        for classification in ["MICRO", "SMALL", "MEDIUM", "LARGE", "EXTREME"]:
            group = size_groups.get(classification, [])
            count = len(group)

            # Calculate win rate for this size group
            # (This is simplified - full implementation would track position outcomes)
            result[f"{classification.lower()}_count"] = count
            result[f"{classification.lower()}_win_rate"] = 0.0  # Placeholder

        # Calculate size-loss correlation
        sizes = [float(t.get("position_pct_of_portfolio", 0)) for t in trades]
        result["size_loss_correlation"] = 0.0  # Would need outcome data

        return result

    def _empty_position_sizing(self) -> Dict:
        return {
            "micro_count": 0, "micro_win_rate": 0,
            "small_count": 0, "small_win_rate": 0,
            "medium_count": 0, "medium_win_rate": 0,
            "large_count": 0, "large_win_rate": 0,
            "extreme_count": 0, "extreme_win_rate": 0,
            "size_loss_correlation": 0
        }

    # === Position Lifecycle Tracking ===
    def build_position_lifecycles(self, activities: List[Dict]) -> Dict[str, Dict]:
        """
        Track individual positions through their lifecycle.

        Groups activities by market/outcome and tracks:
        - Entry price
        - Minimum price (drawdown)
        - Exit price
        - Final outcome
        """
        positions = defaultdict(lambda: {
            "entries": [],
            "exits": [],
            "price_history": [],
            "lowest_price": float("inf"),
            "highest_price": 0,
            "total_entry_size": 0,
            "total_entry_usdc": 0,
            "total_exit_size": 0,
            "total_exit_usdc": 0,
            "title": "",
            "slug": "",
            "primary_category": "",
            "subcategory": ""
        })

        for activity in sorted(activities, key=lambda x: x.get("timestamp", 0)):
            condition_id = activity.get("conditionId", "")
            outcome = activity.get("outcome", "")
            key = f"{condition_id}_{outcome}"

            position = positions[key]
            activity_type = activity.get("type", "")
            side = activity.get("side", "")
            price = float(activity.get("price", 0) or 0)
            size = float(activity.get("size", 0))
            usdc_size = float(activity.get("usdcSize", 0))

            # Store market info
            if not position["title"]:
                position["title"] = activity.get("title", "")
                position["slug"] = activity.get("slug", "")
                position["primary_category"] = activity.get("primary_category", "")
                position["subcategory"] = activity.get("subcategory", "")

            if activity_type == "TRADE":
                if side == "BUY":
                    position["entries"].append({
                        "timestamp": activity.get("timestamp"),
                        "price": price,
                        "size": size,
                        "usdc_size": usdc_size
                    })
                    position["total_entry_size"] += size
                    position["total_entry_usdc"] += usdc_size
                else:  # SELL
                    position["exits"].append({
                        "timestamp": activity.get("timestamp"),
                        "price": price,
                        "size": size,
                        "usdc_size": usdc_size,
                        "exit_type": "SELL"
                    })
                    position["total_exit_size"] += size
                    position["total_exit_usdc"] += usdc_size

                # Track price history
                if price > 0:
                    position["price_history"].append({
                        "timestamp": activity.get("timestamp"),
                        "price": price
                    })
                    position["lowest_price"] = min(position["lowest_price"], price)
                    position["highest_price"] = max(position["highest_price"], price)

            elif activity_type == "REDEEM":
                # For redeems, calculate implied price from size/usdc
                implied_price = usdc_size / size if size > 0 else 0
                position["exits"].append({
                    "timestamp": activity.get("timestamp"),
                    "price": implied_price,
                    "size": size,
                    "usdc_size": usdc_size,
                    "exit_type": "REDEEM"
                })
                position["total_exit_size"] += size
                position["total_exit_usdc"] += usdc_size

        return dict(positions)

    # === Drawdown Recovery Analysis ===
    def analyze_drawdown_recovery(self, positions: Dict[str, Dict]) -> Dict:
        """
        Analyze drawdown recovery patterns.

        Key question: How often do positions that hit 50%+ drawdown
        eventually recover and win?
        """
        recovery_analysis = []

        for position_key, position in positions.items():
            if not position["entries"] or not position["exits"]:
                continue

            # Calculate weighted average entry price
            total_cost = sum(e["usdc_size"] for e in position["entries"])
            total_size = sum(e["size"] for e in position["entries"])

            if total_size == 0:
                continue

            entry_price = total_cost / total_size
            lowest_price = position["lowest_price"]

            # Skip if lowest price is still infinity (no price data)
            if lowest_price == float("inf"):
                continue

            # Calculate exit price
            exit_usdc = sum(e["usdc_size"] for e in position["exits"])
            exit_size = sum(e["size"] for e in position["exits"])
            exit_price = exit_usdc / exit_size if exit_size > 0 else 0

            # Calculate drawdown %
            drawdown_pct = ((entry_price - lowest_price) / entry_price * 100) if entry_price > 0 else 0

            # Calculate recovery %
            if entry_price > lowest_price:
                recovery_pct = ((exit_price - lowest_price) / (entry_price - lowest_price) * 100)
            else:
                recovery_pct = 100

            # Final PnL
            final_pnl_pct = ((exit_price - entry_price) / entry_price * 100) if entry_price > 0 else 0
            final_pnl_usdc = exit_usdc - total_cost

            # Determine outcome
            if final_pnl_pct > 0:
                outcome = "RECOVERED_AND_WON"
            elif final_pnl_pct > -5:
                outcome = "RECOVERED_PARTIAL"
            elif drawdown_pct > 80:
                outcome = "SEVERE_LOSS"
            else:
                outcome = "LOSS"

            # Calculate hold time
            first_entry = min(e["timestamp"] for e in position["entries"])
            last_exit = max(e["timestamp"] for e in position["exits"])
            hold_days = (last_exit - first_entry) / 86400 if first_entry and last_exit else 0

            recovery_analysis.append({
                "market": position_key,
                "title": position["title"],
                "primary_category": position["primary_category"],
                "entry_price": entry_price,
                "lowest_price": lowest_price,
                "exit_price": exit_price,
                "drawdown_pct": drawdown_pct,
                "recovery_pct": recovery_pct,
                "final_pnl_pct": final_pnl_pct,
                "final_pnl_usdc": final_pnl_usdc,
                "outcome": outcome,
                "hold_days": hold_days,
                "exit_type": position["exits"][-1]["exit_type"] if position["exits"] else None
            })

        # Compute summary statistics
        if not recovery_analysis:
            return self._empty_drawdown_recovery()

        recovered_and_won = [x for x in recovery_analysis if x["outcome"] == "RECOVERED_AND_WON"]
        severe_losses = [x for x in recovery_analysis if x["outcome"] == "SEVERE_LOSS"]

        # Recovery rate for positions with 50%+ drawdown
        over_50_drawdown = [x for x in recovery_analysis if x["drawdown_pct"] >= 50]
        over_50_won = [x for x in over_50_drawdown if x["outcome"] == "RECOVERED_AND_WON"]
        recovery_rate_50 = len(over_50_won) / len(over_50_drawdown) if over_50_drawdown else 0

        return {
            "total_positions_analyzed": len(recovery_analysis),
            "recovered_and_won_count": len(recovered_and_won),
            "severe_loss_count": len(severe_losses),
            "recovery_win_rate": len(recovered_and_won) / len(recovery_analysis) if recovery_analysis else 0,
            "avg_drawdown_for_winners": np.mean([x["drawdown_pct"] for x in recovered_and_won]) if recovered_and_won else 0,
            "avg_drawdown_for_losers": np.mean([x["drawdown_pct"] for x in severe_losses]) if severe_losses else 0,
            "positions_over_50pct_drawdown_recovery_rate": recovery_rate_50,
            "recommended_stop_loss": self._calculate_recommended_stop_loss(recovery_analysis),
            "details": recovery_analysis[:20]  # Top 20 examples
        }

    def _calculate_recommended_stop_loss(self, recovery_analysis: List[Dict]) -> float:
        """Calculate recommended stop-loss based on recovery patterns."""
        # Find the threshold where recovery rate drops below 20%
        thresholds = [30, 40, 50, 60, 70]
        for threshold in thresholds:
            over_threshold = [x for x in recovery_analysis if x["drawdown_pct"] >= threshold]
            won = [x for x in over_threshold if x["outcome"] == "RECOVERED_AND_WON"]
            recovery_rate = len(won) / len(over_threshold) if over_threshold else 0

            if recovery_rate < 0.2:
                return threshold - 10  # Recommend stopping 10% before this threshold

        return 40  # Default recommendation

    def _empty_drawdown_recovery(self) -> Dict:
        return {
            "total_positions_analyzed": 0,
            "recovered_and_won_count": 0,
            "severe_loss_count": 0,
            "recovery_win_rate": 0,
            "avg_drawdown_for_winners": 0,
            "avg_drawdown_for_losers": 0,
            "positions_over_50pct_drawdown_recovery_rate": 0,
            "recommended_stop_loss": 40,
            "details": []
        }

    # === Win/Loss Analysis ===
    def analyze_win_loss(self, positions: Dict[str, Dict]) -> Dict:
        """
        Compute comprehensive win/loss statistics.
        """
        closed_positions = []

        for position_key, position in positions.items():
            if not position["entries"] or not position["exits"]:
                continue

            total_cost = sum(e["usdc_size"] for e in position["entries"])
            total_exit = sum(e["usdc_size"] for e in position["exits"])
            pnl = total_exit - total_cost
            pnl_pct = (pnl / total_cost * 100) if total_cost > 0 else 0

            # Calculate hold time
            first_entry = min(e["timestamp"] for e in position["entries"])
            last_exit = max(e["timestamp"] for e in position["exits"])
            hold_days = (last_exit - first_entry) / 86400 if first_entry and last_exit else 0

            closed_positions.append({
                "pnl": pnl,
                "pnl_pct": pnl_pct,
                "hold_days": hold_days,
                "is_win": pnl > 0,
                "title": position["title"],
                "category": position["primary_category"]
            })

        if not closed_positions:
            return self._empty_win_loss()

        wins = [p for p in closed_positions if p["is_win"]]
        losses = [p for p in closed_positions if not p["is_win"]]

        total_wins = sum(p["pnl"] for p in wins)
        total_losses = abs(sum(p["pnl"] for p in losses))
        profit_factor = total_wins / total_losses if total_losses > 0 else float("inf")

        return {
            "total_positions": len(closed_positions),
            "wins": len(wins),
            "losses": len(losses),
            "win_rate": len(wins) / len(closed_positions) if closed_positions else 0,
            "avg_win_pct": np.mean([p["pnl_pct"] for p in wins]) if wins else 0,
            "avg_loss_pct": np.mean([p["pnl_pct"] for p in losses]) if losses else 0,
            "profit_factor": profit_factor,
            "total_pnl_usdc": sum(p["pnl"] for p in closed_positions),
            "total_pnl_pct": np.mean([p["pnl_pct"] for p in closed_positions]),
            "best_trade_pnl": max(p["pnl"] for p in closed_positions) if closed_positions else 0,
            "worst_trade_pnl": min(p["pnl"] for p in closed_positions) if closed_positions else 0,
            "avg_hold_days_winners": np.mean([p["hold_days"] for p in wins]) if wins else 0,
            "avg_hold_days_losers": np.mean([p["hold_days"] for p in losses]) if losses else 0
        }

    def _empty_win_loss(self) -> Dict:
        return {
            "total_positions": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0,
            "avg_win_pct": 0,
            "avg_loss_pct": 0,
            "profit_factor": 0,
            "total_pnl_usdc": 0,
            "total_pnl_pct": 0,
            "best_trade_pnl": 0,
            "worst_trade_pnl": 0,
            "avg_hold_days_winners": 0,
            "avg_hold_days_losers": 0
        }

    # === Redeem vs Sell Analysis ===
    def analyze_redeem_sell_behavior(self, activities: List[Dict], positions: Dict[str, Dict]) -> Dict:
        """
        Analyze when traders redeem vs sell, and associated outcomes.
        """
        redeems = [a for a in activities if a.get("type") == "REDEEM"]
        sells = [a for a in activities if a.get("type") == "TRADE" and a.get("side") == "SELL"]

        # Loss redeems (redeems at near-zero value)
        loss_redeems = [r for r in redeems if float(r.get("usdcSize", 0)) < float(r.get("size", 0)) * 0.01]

        # Calculate average hold time to loss
        hold_times = []
        for redeem in loss_redeems:
            condition_id = redeem.get("conditionId", "")
            outcome = redeem.get("outcome", "")
            key = f"{condition_id}_{outcome}"

            position = positions.get(key)
            if position and position["entries"]:
                first_entry = min(e["timestamp"] for e in position["entries"])
                hold_days = (redeem.get("timestamp", 0) - first_entry) / 86400
                hold_times.append(hold_days)

        return {
            "total_exits": len(redeems) + len(sells),
            "redeem_count": len(redeems),
            "sell_count": len(sells),
            "redeem_win_rate": 0,  # Would need position outcome mapping
            "sell_win_rate": 0,
            "redeem_avg_pnl": 0,
            "sell_avg_pnl": 0,
            "loss_redeems_count": len(loss_redeems),
            "avg_hold_time_to_loss": np.mean(hold_times) if hold_times else 0
        }

    # === Category Performance ===
    def analyze_category_performance(
        self,
        positions: Dict[str, Dict],
        category_filter: Optional[str] = None,
        subcategory_filter: Optional[str] = None
    ) -> List[Dict]:
        """
        Analyze performance broken down by market category.
        """
        category_stats = defaultdict(lambda: {
            "wins": [],
            "losses": [],
            "subcategories": defaultdict(lambda: {"wins": [], "losses": []})
        })

        for position_key, position in positions.items():
            if not position["entries"] or not position["exits"]:
                continue

            total_cost = sum(e["usdc_size"] for e in position["entries"])
            total_exit = sum(e["usdc_size"] for e in position["exits"])
            pnl = total_exit - total_cost
            pnl_pct = (pnl / total_cost * 100) if total_cost > 0 else 0

            category = position.get("primary_category", "Other")
            subcategory = position.get("subcategory")

            if pnl > 0:
                category_stats[category]["wins"].append(pnl_pct)
                if subcategory:
                    category_stats[category]["subcategories"][subcategory]["wins"].append(pnl_pct)
            else:
                category_stats[category]["losses"].append(pnl_pct)
                if subcategory:
                    category_stats[category]["subcategories"][subcategory]["losses"].append(pnl_pct)

        results = []
        for category, stats in category_stats.items():
            if category_filter and category != category_filter:
                continue

            wins = stats["wins"]
            losses = stats["losses"]
            total = len(wins) + len(losses)

            if total == 0:
                continue

            total_wins = sum(wins)
            total_losses = abs(sum(losses))
            profit_factor = total_wins / total_losses if total_losses > 0 else float("inf")

            results.append({
                "category": category,
                "subcategory": None,
                "total_positions": total,
                "win_count": len(wins),
                "loss_count": len(losses),
                "win_rate": len(wins) / total,
                "avg_win_pct": np.mean(wins) if wins else 0,
                "avg_loss_pct": np.mean(losses) if losses else 0,
                "profit_factor": profit_factor
            })

            # Add subcategory breakdown
            for subcat, sub_stats in stats["subcategories"].items():
                if subcategory_filter and subcat != subcategory_filter:
                    continue

                sub_wins = sub_stats["wins"]
                sub_losses = sub_stats["losses"]
                sub_total = len(sub_wins) + len(sub_losses)

                if sub_total == 0:
                    continue

                sub_total_wins = sum(sub_wins)
                sub_total_losses = abs(sum(sub_losses))
                sub_profit_factor = sub_total_wins / sub_total_losses if sub_total_losses > 0 else float("inf")

                results.append({
                    "category": category,
                    "subcategory": subcat,
                    "total_positions": sub_total,
                    "win_count": len(sub_wins),
                    "loss_count": len(sub_losses),
                    "win_rate": len(sub_wins) / sub_total,
                    "avg_win_pct": np.mean(sub_wins) if sub_wins else 0,
                    "avg_loss_pct": np.mean(sub_losses) if sub_losses else 0,
                    "profit_factor": sub_profit_factor
                })

        return results

    # === Generate Recommendations ===
    def generate_recommendations(
        self,
        win_loss: Dict,
        drawdown_recovery: Dict,
        position_sizing: Dict,
        category_performance: List[Dict]
    ) -> List[str]:
        """
        Generate actionable recommendations based on analysis.
        """
        recommendations = []

        # Win rate based
        if win_loss.get("win_rate", 0) < 0.5:
            recommendations.append(
                f"Your win rate of {win_loss['win_rate']*100:.1f}% is below 50%. "
                "Consider being more selective with entries."
            )

        # Drawdown based
        recovery_rate = drawdown_recovery.get("positions_over_50pct_drawdown_recovery_rate", 0)
        if recovery_rate < 0.2:
            stop_loss = drawdown_recovery.get("recommended_stop_loss", 40)
            recommendations.append(
                f"Only {recovery_rate*100:.1f}% of positions with 50%+ drawdown recover. "
                f"Implement a {stop_loss}% stop-loss."
            )

        # Position sizing based
        extreme_count = position_sizing.get("extreme_count", 0)
        if extreme_count > 5:
            recommendations.append(
                f"You have {extreme_count} extreme-sized positions (>25% of portfolio). "
                "Cap position size at 10% to reduce risk."
            )

        # Category based
        best_category = None
        best_win_rate = 0
        for cat in category_performance:
            if cat.get("subcategory") is None and cat.get("win_rate", 0) > best_win_rate:
                best_win_rate = cat["win_rate"]
                best_category = cat["category"]

        if best_category and best_win_rate > 0.55:
            recommendations.append(
                f"You perform best in {best_category} ({best_win_rate*100:.1f}% win rate). "
                "Consider focusing more on this category."
            )

        # Profit factor
        if win_loss.get("profit_factor", 0) < 1:
            recommendations.append(
                f"Your profit factor is {win_loss['profit_factor']:.2f} (below 1.0). "
                "You're losing money overall. Review your exit strategy."
            )

        if not recommendations:
            recommendations.append("Your trading metrics look healthy. Keep up the good work!")

        return recommendations


# Singleton instance
_analytics_engine: Optional[AnalyticsEngine] = None


def get_analytics_engine() -> AnalyticsEngine:
    """Get analytics engine instance."""
    global _analytics_engine
    if _analytics_engine is None:
        _analytics_engine = AnalyticsEngine()
    return _analytics_engine
