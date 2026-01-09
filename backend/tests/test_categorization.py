"""Tests for categorization service."""
import pytest
from app.services.categorization import CategorizationService


@pytest.fixture
def categorizer():
    return CategorizationService()


class TestMarketCategorization:
    def test_geopolitics_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Russia capture Kyiv by 2025?",
            "russia-kyiv-2025"
        )
        assert category == "Geopolitics"
        assert "russia" in keywords or "kyiv" in keywords

    def test_crypto_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Bitcoin reach $100k?",
            "bitcoin-100k"
        )
        assert category == "Crypto"
        assert "bitcoin" in keywords

    def test_politics_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Trump win the 2024 election?",
            "trump-2024-election"
        )
        assert category == "Politics"
        assert any(k in keywords for k in ["trump", "election"])

    def test_sports_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Who will win Super Bowl 2025?",
            "super-bowl-2025"
        )
        assert category == "Sports"
        assert "super bowl" in keywords

    def test_economics_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will the Fed cut interest rates in March?",
            "fed-rate-cut-march"
        )
        assert category == "Economics"
        assert any(k in keywords for k in ["fed", "interest rate"])

    def test_unknown_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Random market about something unique",
            "random-unique"
        )
        assert category == "Other"
        assert len(keywords) == 0


class TestSubcategories:
    def test_ukraine_subcategory(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Ukraine capture Crimea?",
            "ukraine-crimea"
        )
        assert category == "Geopolitics"
        assert subcat == "Ukraine Specific"

    def test_bitcoin_subcategory(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Bitcoin hit new ATH?",
            "bitcoin-ath"
        )
        assert category == "Crypto"
        assert subcat == "Bitcoin"


class TestActivityCategorization:
    def test_categorize_activities(self, categorizer):
        activities = [
            {"title": "Bitcoin to 100k?", "slug": "btc-100k"},
            {"title": "Trump 2024?", "slug": "trump-2024"},
            {"title": "Random market", "slug": "random"},
        ]

        result = categorizer.categorize_activities(activities)

        assert result[0]["primary_category"] == "Crypto"
        assert result[1]["primary_category"] == "Politics"
        assert result[2]["primary_category"] == "Other"


class TestFiltering:
    def test_filter_by_category(self, categorizer):
        activities = [
            {"title": "Bitcoin", "slug": "btc", "primary_category": "Crypto"},
            {"title": "Trump", "slug": "trump", "primary_category": "Politics"},
        ]

        result = categorizer.filter_by_category(activities, category="Crypto")
        assert len(result) == 1
        assert result[0]["primary_category"] == "Crypto"

    def test_filter_by_keywords(self, categorizer):
        activities = [
            {"title": "Bitcoin to 100k", "slug": "btc"},
            {"title": "Ethereum merge", "slug": "eth"},
        ]

        result = categorizer.filter_by_category(
            activities, custom_keywords=["bitcoin"]
        )
        assert len(result) == 1
        assert "Bitcoin" in result[0]["title"]
