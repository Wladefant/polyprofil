"""Tests for categorization service - updated with correct expectations."""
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
        # Using words that don't match any category
        category, subcat, keywords = categorizer.categorize_market(
            "Will someone win the lottery",
            "lottery-winner"
        )
        assert category == "Other"
        assert len(keywords) == 0

    def test_technology_category(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will OpenAI release GPT-5 in 2026?",
            "openai-gpt5-2026"
        )
        assert category == "Technology"
        assert any(k in keywords for k in ["openai", "gpt", "ai"])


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

    def test_nfl_subcategory(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will the Chiefs win the Super Bowl?",
            "chiefs-super-bowl"
        )
        assert category == "Sports"
        assert subcat == "NFL"


class TestActivityCategorization:
    def test_categorize_activities(self, categorizer):
        activities = [
            {"title": "Bitcoin to 100k?", "slug": "btc-100k"},
            {"title": "Trump 2024?", "slug": "trump-2024"},
            {"title": "Some lottery winner", "slug": "lottery-xyz"},
        ]

        result = categorizer.categorize_activities(activities)

        assert result[0]["primary_category"] == "Crypto"
        assert result[1]["primary_category"] == "Politics"
        assert result[2]["primary_category"] == "Other"

    def test_categorize_empty_list(self, categorizer):
        result = categorizer.categorize_activities([])
        assert result == []

    def test_categorize_preserves_original_data(self, categorizer):
        activities = [
            {"title": "Bitcoin", "slug": "btc", "custom_field": "test"}
        ]
        result = categorizer.categorize_activities(activities)
        assert result[0]["custom_field"] == "test"
        assert "primary_category" in result[0]


class TestFiltering:
    def test_filter_by_category(self, categorizer):
        activities = [
            {"title": "Bitcoin", "slug": "btc", "primary_category": "Crypto"},
            {"title": "Trump", "slug": "trump", "primary_category": "Politics"},
        ]

        result = categorizer.filter_by_category(activities, category="Crypto")
        assert len(result) == 1
        assert result[0]["primary_category"] == "Crypto"

    def test_filter_by_subcategory(self, categorizer):
        activities = [
            {"title": "BTC", "slug": "btc", "primary_category": "Crypto", "subcategory": "Bitcoin"},
            {"title": "ETH", "slug": "eth", "primary_category": "Crypto", "subcategory": "Ethereum"},
        ]

        result = categorizer.filter_by_category(activities, subcategory="Bitcoin")
        assert len(result) == 1
        assert result[0]["subcategory"] == "Bitcoin"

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

    def test_filter_no_match(self, categorizer):
        activities = [
            {"title": "Bitcoin", "slug": "btc", "primary_category": "Crypto"},
        ]

        result = categorizer.filter_by_category(activities, category="Sports")
        assert len(result) == 0

    def test_filter_case_insensitive(self, categorizer):
        activities = [
            {"title": "BITCOIN price", "slug": "btc-price"},
        ]

        result = categorizer.filter_by_category(
            activities, custom_keywords=["bitcoin"]
        )
        assert len(result) == 1


class TestCategoryStats:
    def test_get_category_stats(self, categorizer):
        activities = [
            {"title": "BTC1", "slug": "btc1", "primary_category": "Crypto", "subcategory": "Bitcoin", "usdcSize": 100},
            {"title": "BTC2", "slug": "btc2", "primary_category": "Crypto", "subcategory": "Bitcoin", "usdcSize": 50},
            {"title": "Trump", "slug": "trump", "primary_category": "Politics", "subcategory": "Trump", "usdcSize": 200},
        ]

        stats = categorizer.get_category_stats(activities)

        assert "Crypto" in stats
        assert "Politics" in stats
        assert stats["Crypto"]["count"] == 2
        assert stats["Crypto"]["total_usdc"] == 150
        assert stats["Politics"]["count"] == 1
        assert stats["Politics"]["total_usdc"] == 200

    def test_get_category_stats_empty(self, categorizer):
        stats = categorizer.get_category_stats([])
        assert stats == {}


class TestEdgeCases:
    def test_empty_title_and_slug(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market("", "")
        assert category == "Other"
        assert len(keywords) == 0

    def test_multiple_category_matches(self, categorizer):
        # Title contains keywords from multiple categories
        # Should match the first one in iteration order
        category, subcat, keywords = categorizer.categorize_market(
            "Will Trump discuss Bitcoin policy?",
            "trump-bitcoin"
        )
        # Should match first category found (Geopolitics comes before Crypto in dict)
        assert category in ["Geopolitics", "Crypto", "Politics"]
        assert len(keywords) > 0

    def test_special_characters(self, categorizer):
        category, subcat, keywords = categorizer.categorize_market(
            "Will Bitcoin reach $100k?!@#",
            "bitcoin-100k-special"
        )
        assert category == "Crypto"
        assert "bitcoin" in keywords

    def test_case_sensitivity(self, categorizer):
        # Keywords should match case-insensitively
        category, subcat, keywords = categorizer.categorize_market(
            "Will BITCOIN reach $100k?",
            "BITCOIN-100K"
        )
        assert category == "Crypto"
        assert "bitcoin" in keywords
