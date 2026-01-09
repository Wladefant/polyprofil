"""Market categorization service with keyword-based filtering."""
from typing import List, Dict, Optional, Tuple
import re


# Category keyword definitions
CATEGORY_KEYWORDS = {
    "Geopolitics": {
        "keywords": [
            "ukraine", "russia", "gaza", "israel", "middle east", "iran",
            "china", "taiwan", "north korea", "war", "conflict", "military",
            "attack", "invasion", "captured", "territory", "troops", "nato"
        ],
        "subcategories": {
            "Ukraine Specific": ["ukraine", "capturing", "cities", "zelensky", "russian", "kyiv", "donbas", "crimea"],
            "Middle East": ["gaza", "israel", "hamas", "iran", "hezbollah", "lebanon", "syria"],
            "Asia-Pacific": ["china", "taiwan", "north korea", "japan", "korea", "south china sea"]
        }
    },
    "Crypto": {
        "keywords": [
            "bitcoin", "ethereum", "crypto", "btc", "eth", "dogecoin",
            "defi", "blockchain", "solana", "altcoin", "nft", "web3"
        ],
        "subcategories": {
            "Bitcoin": ["bitcoin", "btc", "satoshi"],
            "Ethereum": ["ethereum", "eth", "vitalik"],
            "Altcoins": ["dogecoin", "solana", "cardano", "xrp", "bnb"]
        }
    },
    "Politics": {
        "keywords": [
            "trump", "biden", "election", "congress", "senate", "house",
            "democrat", "republican", "president", "governor", "vote",
            "poll", "campaign", "gop", "dnc"
        ],
        "subcategories": {
            "2024 Election": ["2024", "election", "president", "nominee"],
            "Congress": ["congress", "senate", "house", "bill"],
            "Trump": ["trump", "maga", "mar-a-lago"],
            "Biden": ["biden", "white house"]
        }
    },
    "Sports": {
        "keywords": [
            "nfl", "nba", "mlb", "premier league", "world cup", "super bowl",
            "olympics", "championship", "playoff", "finals", "mvp", "world series"
        ],
        "subcategories": {
            "NFL": ["nfl", "super bowl", "quarterback", "touchdown"],
            "NBA": ["nba", "championship", "finals"],
            "Soccer": ["premier league", "world cup", "champions league", "la liga"],
            "MLB": ["mlb", "world series", "baseball"]
        }
    },
    "Economics": {
        "keywords": [
            "fed", "inflation", "gdp", "unemployment", "interest rate",
            "recession", "stock", "market", "fomc", "cpi", "jobs report"
        ],
        "subcategories": {
            "Fed Policy": ["fed", "interest rate", "rate hike", "rate cut", "fomc"],
            "Inflation": ["inflation", "cpi", "prices"],
            "Employment": ["unemployment", "jobs", "employment", "labor"]
        }
    },
    "Technology": {
        "keywords": [
            "ai", "artificial intelligence", "openai", "gpt", "tesla",
            "spacex", "apple", "google", "microsoft", "meta", "amazon"
        ],
        "subcategories": {
            "AI": ["ai", "artificial intelligence", "openai", "gpt", "chatgpt", "claude"],
            "Space": ["spacex", "nasa", "rocket", "launch", "starship"],
            "Big Tech": ["apple", "google", "microsoft", "meta", "amazon"]
        }
    },
    "Entertainment": {
        "keywords": [
            "oscars", "emmy", "grammy", "movie", "film", "celebrity",
            "award", "box office", "streaming", "netflix", "album"
        ],
        "subcategories": {
            "Awards": ["oscars", "emmy", "grammy", "golden globe"],
            "Movies": ["movie", "film", "box office"],
            "Music": ["album", "song", "artist", "grammy"]
        }
    }
}


class CategorizationService:
    """Service for categorizing markets based on keywords."""

    def __init__(self):
        self.categories = CATEGORY_KEYWORDS

    def categorize_market(self, title: str, slug: str = "") -> Tuple[str, Optional[str], List[str]]:
        """
        Categorize a market based on its title and slug.

        Args:
            title: Market title
            slug: Market slug

        Returns:
            Tuple of (primary_category, subcategory, matched_keywords)
        """
        search_text = f"{title} {slug}".lower()

        for category, details in self.categories.items():
            matched_keywords = [
                kw for kw in details["keywords"]
                if kw in search_text
            ]

            if matched_keywords:
                # Find subcategory
                subcategory = None
                for subcat_name, subcat_keywords in details.get("subcategories", {}).items():
                    if any(kw in search_text for kw in subcat_keywords):
                        subcategory = subcat_name
                        break

                return category, subcategory, matched_keywords

        return "Other", None, []

    def categorize_activities(self, activities: List[Dict]) -> List[Dict]:
        """
        Add category information to each activity.

        Args:
            activities: List of activity dictionaries

        Returns:
            Activities enriched with category data
        """
        for activity in activities:
            title = activity.get("title", "")
            slug = activity.get("slug", "")

            category, subcategory, keywords = self.categorize_market(title, slug)

            activity["primary_category"] = category
            activity["subcategory"] = subcategory
            activity["matched_keywords"] = keywords

        return activities

    def filter_by_category(
        self,
        activities: List[Dict],
        category: Optional[str] = None,
        subcategory: Optional[str] = None,
        custom_keywords: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Filter activities by category and/or keywords.

        Args:
            activities: List of categorized activities
            category: Primary category to filter by
            subcategory: Subcategory to filter by
            custom_keywords: Custom keywords to match in title/slug

        Returns:
            Filtered list of activities
        """
        result = activities

        if category:
            result = [a for a in result if a.get("primary_category") == category]

        if subcategory:
            result = [a for a in result if a.get("subcategory") == subcategory]

        if custom_keywords:
            def matches_keywords(activity: Dict) -> bool:
                search_text = f"{activity.get('title', '')} {activity.get('slug', '')}".lower()
                return any(kw.lower() in search_text for kw in custom_keywords)

            result = [a for a in result if matches_keywords(a)]

        return result

    def get_category_stats(self, activities: List[Dict]) -> Dict[str, Dict]:
        """
        Get statistics for each category.

        Args:
            activities: List of categorized activities

        Returns:
            Dictionary of category -> stats
        """
        stats = {}

        for activity in activities:
            category = activity.get("primary_category", "Other")

            if category not in stats:
                stats[category] = {
                    "count": 0,
                    "subcategories": {},
                    "total_usdc": 0
                }

            stats[category]["count"] += 1
            stats[category]["total_usdc"] += float(activity.get("usdcSize", 0))

            subcategory = activity.get("subcategory")
            if subcategory:
                if subcategory not in stats[category]["subcategories"]:
                    stats[category]["subcategories"][subcategory] = 0
                stats[category]["subcategories"][subcategory] += 1

        return stats


# Singleton instance
_categorization_service: Optional[CategorizationService] = None


def get_categorization_service() -> CategorizationService:
    """Get categorization service instance."""
    global _categorization_service
    if _categorization_service is None:
        _categorization_service = CategorizationService()
    return _categorization_service
