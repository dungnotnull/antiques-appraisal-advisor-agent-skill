#!/usr/bin/env python3
"""
Input Validation Module for Antiques Appraisal Advisor

Validates user inputs for object descriptions, ensuring required fields
are present and data types are correct before processing.
"""

import re
import sys
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
from pathlib import Path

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


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class InputValidator:
    """Validates input data for antiques appraisal research"""

    def __init__(self):
        """Load configuration and category definitions"""
        self.config = self._load_yaml(CONFIG_PATH)
        self.categories = self._load_yaml(CATEGORIES_PATH)
        self.valid_categories = list(self.categories['categories'].keys())
        self.confidence_levels = self.config['methodology']['confidence_levels']

    def _load_yaml(self, path: Path) -> Dict[str, Any]:
        """Load YAML configuration file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            raise ValidationError(f"Configuration file not found: {path}")
        except yaml.YAMLError as e:
            raise ValidationError(f"Invalid YAML in {path}: {e}")

    def validate_object_input(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate object description input

        Args:
            data: Dictionary containing object description

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Required fields
        required_fields = ['category', 'description']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")

        if errors:
            return False, errors

        # Validate category
        if data['category'] not in self.valid_categories:
            errors.append(
                f"Invalid category '{data['category']}'. "
                f"Valid categories: {', '.join(self.valid_categories)}"
            )

        # Validate subcategory if provided
        if 'subcategory' in data and data['subcategory']:
            category_subcategories = self.categories['categories'][data['category']]['subcategories']
            if data['subcategory'] not in category_subcategories:
                errors.append(
                    f"Invalid subcategory '{data['subcategory']}' for {data['category']}. "
                    f"Valid subcategories: {', '.join(category_subcategories)}"
                )

        # Validate confidence level if provided
        if 'attribution_confidence' in data and data['attribution_confidence']:
            if not isinstance(data['attribution_confidence'], (int, float)):
                errors.append("attribution_confidence must be a number")
            elif not (0 <= data['attribution_confidence'] <= 100):
                errors.append("attribution_confidence must be between 0 and 100")

        # Validate condition rating if provided
        if 'condition_rating' in data and data['condition_rating']:
            if not isinstance(data['condition_rating'], int):
                errors.append("condition_rating must be an integer")
            else:
                min_rating, max_rating = self.categories['categories'][data['category']]['condition_scale_range']
                if not (min_rating <= data['condition_rating'] <= max_rating):
                    errors.append(
                        f"condition_rating must be between {min_rating} and {max_rating} "
                        f"for {data['category']}"
                    )

        # Validate year if provided
        if 'year' in data and data['year']:
            current_year = datetime.now().year
            if not isinstance(data['year'], int):
                errors.append("year must be an integer")
            elif data['year'] < 1000 or data['year'] > current_year + 10:
                errors.append(f"year must be between 1000 and {current_year + 10}")

        return len(errors) == 0, errors

    def validate_valuation_request(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate valuation request input

        Args:
            data: Dictionary containing valuation request

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Required fields
        required_fields = ['category', 'description', 'purpose']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")

        if errors:
            return False, errors

        # Validate category first
        is_valid, cat_errors = self.validate_object_input(data)
        if not is_valid:
            errors.extend(cat_errors)

        # Validate purpose
        valid_purposes = ['research', 'estimate', 'insurance', 'estate', 'donation', 'sale', 'legal']
        if data['purpose'] not in valid_purposes:
            errors.append(
                f"Invalid purpose '{data['purpose']}'. "
                f"Valid purposes: {', '.join(valid_purposes)}"
            )

        # Check if certified appraisal required
        high_value_threshold = self.config['referrals']['appraiser_value_threshold']
        if 'estimated_value' in data and data['estimated_value']:
            if data['estimated_value'] > high_value_threshold:
                if data['purpose'] in ['insurance', 'estate', 'donation', 'legal', 'sale']:
                    errors.append(
                        f"For {data['purpose']} purposes with estimated value exceeding "
                        f"${high_value_threshold:,.0f}, a certified appraiser is required. "
                        f"This system provides research estimates only."
                    )

        return len(errors) == 0, errors

    def validate_provenance_input(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate provenance research input

        Args:
            data: Dictionary containing provenance data

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Required fields
        if 'ownership_history' not in data or not data['ownership_history']:
            errors.append("Missing required field: ownership_history")
            return False, errors

        if not isinstance(data['ownership_history'], list):
            errors.append("ownership_history must be a list")
            return False, errors

        # Validate each ownership period
        for i, period in enumerate(data['ownership_history']):
            period_errors = self._validate_ownership_period(period, i)
            errors.extend(period_errors)

        return len(errors) == 0, errors

    def _validate_ownership_period(self, period: Dict[str, Any], index: int) -> List[str]:
        """Validate a single ownership period"""
        errors = []
        prefix = f"ownership_history[{index}]"

        # Required fields for each period
        if 'owner' not in period or not period['owner']:
            errors.append(f"{prefix}: Missing required field: owner")

        # Validate dates if provided
        if 'acquired_date' in period and period['acquired_date']:
            if not self._validate_date_format(period['acquired_date']):
                errors.append(f"{prefix}: Invalid acquired_date format")

        if 'disposed_date' in period and period['disposed_date']:
            if not self._validate_date_format(period['disposed_date']):
                errors.append(f"{prefix}: Invalid disposed_date format")

        # Check date logic
        if ('acquired_date' in period and 'disposed_date' in period and
                period['acquired_date'] and period['disposed_date']):
            if period['acquired_date'] > period['disposed_date']:
                errors.append(
                    f"{prefix}: acquired_date must be before disposed_date"
                )

        return errors

    def _validate_date_format(self, date_str: str) -> bool:
        """Validate date string format (YYYY-MM-DD or YYYY)"""
        try:
            # Try YYYY-MM-DD
            if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                datetime.strptime(date_str, '%Y-%m-%d')
                return True
            # Try YYYY
            if re.match(r'^\d{4}$', date_str):
                return True
            return False
        except ValueError:
            return False

    def sanitize_string(self, text: str, max_length: int = 1000) -> str:
        """
        Sanitize user input string

        Args:
            text: Input string
            max_length: Maximum allowed length

        Returns:
            Sanitized string
        """
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove null bytes and other control characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

        # Truncate to max length
        if len(text) > max_length:
            text = text[:max_length] + "..."

        return text.strip()

    def validate_comparable_data(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate comparable sale data

        Args:
            data: Dictionary containing comparable sale information

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Required fields
        required_fields = ['category', 'sale_price', 'sale_date', 'source']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")

        if errors:
            return False, errors

        # Validate sale_price
        if not isinstance(data['sale_price'], (int, float)) or data['sale_price'] <= 0:
            errors.append("sale_price must be a positive number")

        # Validate sale_date
        if not self._validate_date_format(data['sale_date']):
            errors.append("Invalid sale_date format (use YYYY-MM-DD)")

        # Validate currency if provided
        if 'currency' in data and data['currency']:
            valid_currencies = ['USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'CHF']
            if data['currency'] not in valid_currencies:
                errors.append(f"Invalid currency. Valid: {', '.join(valid_currencies)}")

        return len(errors) == 0, errors


def main():
    """CLI interface for validation testing"""
    import json

    validator = InputValidator()

    print("Antiques Appraisal Input Validator")
    print("=" * 40)

    # Test object validation
    print("\n1. Testing object input validation...")
    test_object = {
        'category': 'furniture',
        'subcategory': 'tables',
        'description': '19th century walnut table',
        'condition_rating': 3,
        'year': 1875
    }

    is_valid, errors = validator.validate_object_input(test_object)
    print(f"   Valid: {is_valid}")
    if errors:
        for error in errors:
            print(f"   ERROR: {error}")

    # Test valuation validation
    print("\n2. Testing valuation request validation...")
    test_valuation = {
        'category': 'ceramics',
        'description': 'Chinese porcelain vase',
        'purpose': 'research',
        'estimated_value': 2500
    }

    is_valid, errors = validator.validate_valuation_request(test_valuation)
    print(f"   Valid: {is_valid}")
    if errors:
        for error in errors:
            print(f"   ERROR: {error}")

    print("\nValidation module loaded successfully.")


if __name__ == '__main__':
    main()
