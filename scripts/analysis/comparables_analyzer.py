#!/usr/bin/env python3
"""
Comparables Analysis Module for Antiques Appraisal Advisor

Analyzes comparable sales data and applies adjustments to derive value estimates
following the sales-comparison approach methodology.
"""

import re
import sys
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field
from collections import Counter

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    import yaml
    CONFIG_PATH = project_root / "config" / "defaults.yaml"
    CATEGORIES_PATH = project_root / "config" / "categories.yaml"
except ImportError:
    print("Warning: yaml module not available. Install with: pip install pyyaml")
    sys.exit(1)


@dataclass
class Comparable:
    """Represents a single comparable sale"""
    source: str
    sale_date: str
    sale_price: float
    category: str
    description: str
    currency: str = "USD"
    condition: Optional[str] = None
    attribution: Optional[str] = None
    url: Optional[str] = None
    image_url: Optional[str] = None

    # Adjustments to be applied
    time_adjustment_pct: float = 0.0
    quality_adjustment_pct: float = 0.0
    condition_adjustment_pct: float = 0.0
    size_adjustment_pct: float = 0.0
    provenance_adjustment_pct: float = 0.0
    total_adjustment_pct: float = 0.0

    def adjusted_price(self) -> float:
        """Calculate price after adjustments"""
        multiplier = 1.0 + (self.total_adjustment_pct / 100.0)
        return self.sale_price * multiplier


@dataclass
class SubjectProperty:
    """Represents the property being valued"""
    category: str
    description: str
    condition_rating: int
    attribution: Optional[str] = None
    year: Optional[int] = None
    materials: Optional[str] = None
    dimensions: Optional[str] = None
    provenance_quality: Optional[str] = None
    special_features: List[str] = field(default_factory=list)


class ComparablesAnalyzer:
    """Analyzes comparable sales and calculates value estimates"""

    def __init__(self):
        """Load configuration"""
        self.config = self._load_yaml(CONFIG_PATH)
        self.max_adjustment = self.config['valuation']['max_total_adjustment_percent']
        self.min_comparables = self.config['quality_assurance']['minimum_comparables']
        self.max_comparable_age = self.config['quality_assurance']['maximum_comparable_age_years']

    def _load_yaml(self, path: Path) -> Dict[str, Any]:
        """Load YAML configuration file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            raise RuntimeError(f"Configuration file not found: {path}")

    def calculate_time_adjustment(
        self,
        comparable_date: str,
        valuation_date: str,
        market_trend_pct: float = 0.0
    ) -> float:
        """
        Calculate time adjustment for market changes between sale and valuation date

        Args:
            comparable_date: Date of comparable sale (YYYY-MM-DD)
            valuation_date: Valuation effective date (YYYY-MM-DD)
            market_trend_pct: Annual market trend percentage (positive=appreciating)

        Returns:
            Adjustment percentage (positive=comparable undervalued due to market growth)
        """
        try:
            comp_date = datetime.strptime(comparable_date, '%Y-%m-%d')
            val_date = datetime.strptime(valuation_date, '%Y-%m-%d')
        except ValueError:
            return 0.0

        years_diff = (val_date - comp_date).days / 365.25

        if years_diff <= 0:
            return 0.0

        # Apply market trend
        adjustment = years_diff * market_trend_pct

        return round(adjustment, 2)

    def calculate_quality_adjustment(
        self,
        subject_quality: str,
        comparable_quality: str
    ) -> float:
        """
        Calculate quality adjustment based on quality comparison

        Args:
            subject_quality: Quality level of subject ('high', 'medium', 'low')
            comparable_quality: Quality level of comparable

        Returns:
            Adjustment percentage (positive if subject higher quality)
        """
        quality_levels = {'low': 1, 'medium': 2, 'high': 3}

        sub_level = quality_levels.get(subject_quality.lower(), 2)
        comp_level = quality_levels.get(comparable_quality.lower(), 2)

        difference = sub_level - comp_level

        # Adjust by 10% per quality level difference
        adjustment = difference * 10

        return round(adjustment, 2)

    def calculate_condition_adjustment(
        self,
        subject_condition: int,
        comparable_condition: Optional[int]
    ) -> float:
        """
        Calculate condition adjustment

        Args:
            subject_condition: Subject condition rating (1-5 scale, 5=best)
            comparable_condition: Comparable condition rating

        Returns:
            Adjustment percentage (positive if subject better condition)
        """
        if comparable_condition is None:
            return 0.0

        difference = subject_condition - comparable_condition

        # Adjust by 8% per condition point difference
        adjustment = difference * 8

        return round(adjustment, 2)

    def calculate_size_adjustment(
        self,
        subject_size: str,
        comparable_size: str
    ) -> float:
        """
        Calculate size adjustment (simplified - usually requires category-specific logic)

        Args:
            subject_size: Subject dimensions
            comparable_size: Comparable dimensions

        Returns:
            Adjustment percentage
        """
        # Simplified size adjustment
        # In practice, this would be category-specific
        # For now, return 0 and recommend manual adjustment
        return 0.0

    def calculate_provenance_adjustment(
        self,
        subject_provenance: str,
        comparable_provenance: str
    ) -> float:
        """
        Calculate provenance adjustment

        Args:
            subject_provenance: Provenance quality ('high', 'medium', 'low', 'unknown')
            comparable_provenance: Comparable provenance quality

        Returns:
            Adjustment percentage (positive if subject better provenance)
        """
        provenance_levels = {'unknown': 0, 'low': 1, 'medium': 2, 'high': 3}

        sub_level = provenance_levels.get(subject_provenance.lower(), 0)
        comp_level = provenance_levels.get(comparable_provenance.lower(), 0)

        difference = sub_level - comp_level

        # Adjust by 5% per provenance level difference
        adjustment = difference * 5

        return round(adjustment, 2)

    def apply_adjustments(
        self,
        subject: SubjectProperty,
        comparable: Comparable,
        market_trend_pct: float = 0.0
    ) -> Comparable:
        """
        Apply all adjustments to a comparable

        Args:
            subject: Subject property details
            comparable: Comparable sale
            market_trend_pct: Annual market trend percentage

        Returns:
            Comparable with adjustments applied
        """
        # Time adjustment
        comparable.time_adjustment_pct = self.calculate_time_adjustment(
            comparable.sale_date,
            datetime.now().strftime('%Y-%m-%d'),
            market_trend_pct
        )

        # Quality adjustment (requires assessment - simplified here)
        # In practice, would require expert assessment of quality
        comparable.quality_adjustment_pct = 0.0  # Placeholder

        # Condition adjustment
        if comparable.condition:
            comp_condition = self._parse_condition(comparable.condition)
            comparable.condition_adjustment_pct = self.calculate_condition_adjustment(
                subject.condition_rating,
                comp_condition
            )

        # Size adjustment
        if subject.dimensions and comparable.description:
            # Simplified - would require category-specific logic
            comparable.size_adjustment_pct = 0.0

        # Provenance adjustment
        if subject.provenance_quality:
            comp_provenance = self._infer_provenance(comparable.description)
            comparable.provenance_adjustment_pct = self.calculate_provenance_adjustment(
                subject.provenance_quality,
                comp_provenance
            )

        # Calculate total adjustment
        total = (
            comparable.time_adjustment_pct +
            comparable.quality_adjustment_pct +
            comparable.condition_adjustment_pct +
            comparable.size_adjustment_pct +
            comparable.provenance_adjustment_pct
        )

        # Cap total adjustment
        if total > self.max_adjustment:
            total = self.max_adjustment
        elif total < -self.max_adjustment:
            total = -self.max_adjustment

        comparable.total_adjustment_pct = total

        return comparable

    def _parse_condition(self, condition_str: str) -> Optional[int]:
        """
        Parse condition string to numeric rating

        Args:
            condition_str: Condition description

        Returns:
            Numeric rating 1-5 or None
        """
        condition_str = condition_str.lower()

        # Look for explicit ratings
        rating_match = re.search(r'\b([1-5])\b', condition_str)
        if rating_match:
            return int(rating_match.group(1))

        # Parse textual descriptions
        if any(word in condition_str for word in ['excellent', 'mint', 'perfect']):
            return 5
        elif any(word in condition_str for word in ['very good', 'fine']):
            return 4
        elif any(word in condition_str for word in ['good', 'average']):
            return 3
        elif any(word in condition_str for word in ['fair', 'poor']):
            return 2
        elif any(word in condition_str for word in ['damaged', 'broken']):
            return 1

        return None

    def _infer_provenance(self, description: str) -> str:
        """
        Infer provenance quality from description

        Args:
            description: Object description

        Returns:
            Provenance quality level
        """
        description_lower = description.lower()

        high_provenance_keywords = [
            'provenance', 'exhibited', 'published', 'collection',
            'estate of', 'important', 'notable', 'famous'
        ]

        low_provenance_keywords = [
            'property of a', 'descended', 'acquired at', 'purchased'
        ]

        if any(keyword in description_lower for keyword in high_provenance_keywords):
            return 'high'
        elif any(keyword in description_lower for keyword in low_provenance_keywords):
            return 'low'
        else:
            return 'medium'

    def calculate_value_range(
        self,
        comparables: List[Comparable]
    ) -> Tuple[float, float, float, Dict[str, Any]]:
        """
        Calculate final value range from adjusted comparables

        Args:
            comparables: List of comparables with adjustments applied

        Returns:
            Tuple of (low_estimate, high_estimate, mid_estimate, statistics)
        """
        if not comparables:
            raise ValueError("No comparables provided")

        adjusted_prices = [c.adjusted_price() for c in comparables]

        # Calculate statistics
        low_estimate = min(adjusted_prices)
        high_estimate = max(adjusted_prices)
        mid_estimate = sum(adjusted_prices) / len(adjusted_prices)

        # Calculate spread
        spread_pct = ((high_estimate - low_estimate) / mid_estimate * 100) if mid_estimate > 0 else 0

        statistics = {
            'count': len(comparables),
            'low_estimate': low_estimate,
            'high_estimate': high_estimate,
            'mid_estimate': mid_estimate,
            'spread_pct': round(spread_pct, 1),
            'unadjusted_prices': [c.sale_price for c in comparables],
            'adjusted_prices': adjusted_prices,
            'total_adjustments': [c.total_adjustment_pct for c in comparables]
        }

        return low_estimate, high_estimate, mid_estimate, statistics


def main():
    """CLI interface for testing comparables analysis"""
    import json

    analyzer = ComparablesAnalyzer()

    print("Comparables Analysis Module")
    print("=" * 40)

    # Test adjustment calculations
    print("\n1. Testing time adjustment...")
    time_adj = analyzer.calculate_time_adjustment('2022-01-15', '2025-01-01', market_trend_pct=5.0)
    print(f"   Time adjustment (3 years, 5% annual trend): {time_adj}%")

    print("\n2. Testing condition adjustment...")
    cond_adj = analyzer.calculate_condition_adjustment(subject_condition=4, comparable_condition=3)
    print(f"   Condition adjustment (subject=4, comp=3): {cond_adj}%")

    print("\n3. Testing provenance adjustment...")
    prov_adj = analyzer.calculate_provenance_adjustment('high', 'medium')
    print(f"   Provenance adjustment (high vs medium): {prov_adj}%")

    # Test full analysis
    print("\n4. Testing full comparable analysis...")
    subject = SubjectProperty(
        category='furniture',
        description='Victorian walnut table',
        condition_rating=4,
        provenance_quality='medium'
    )

    comparable = Comparable(
        source='Example Auctions',
        sale_date='2022-06-15',
        sale_price=5000.0,
        category='furniture',
        description='Victorian walnut table, good condition',
        condition='good'
    )

    adjusted_comp = analyzer.apply_adjustments(subject, comparable, market_trend_pct=3.0)

    print(f"   Original price: ${comparable.sale_price:,.2f}")
    print(f"   Total adjustment: {adjusted_comp.total_adjustment_pct}%")
    print(f"   Adjusted price: ${adjusted_comp.adjusted_price():,.2f}")

    print("\nAnalysis module loaded successfully.")


if __name__ == '__main__':
    main()
