"""Data loader and validator for FridgeFirst JSON datasets."""

import json
from pathlib import Path
from typing import List, Union

from src.models import IngredientItem, Recipe, TestCase


class DataValidationError(ValueError):
    """Raised when a JSON data file has missing or invalid fields."""


def _load_json_list(file_path: Union[str, Path], label: str) -> list:
    """Read a JSON file and ensure its top-level value is a list."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"{label} file not found: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise OSError(f"Could not read {label} file '{path}': {exc}") from exc

    if not raw_text.strip():
        raise DataValidationError(f"{label} file is empty: {path}")

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise DataValidationError(
            f"Invalid JSON in {label} file '{path}' (line {exc.lineno}, col {exc.colno}): {exc.msg}"
        ) from exc

    if not isinstance(data, list):
        raise DataValidationError(
            f"{label} file '{path}' must contain a JSON list at the top level."
        )
    return data


def _validate_positive_number(value: object, field_name: str, context: str) -> float:
    """Validate that a value is an int or float greater than 0."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataValidationError(
            f"{context}: '{field_name}' must be a number, got {type(value).__name__}."
        )
    if value <= 0:
        raise DataValidationError(
            f"{context}: '{field_name}' must be greater than 0, got {value}."
        )
    return float(value)


def load_recipes(file_path: Union[str, Path] = "data/recipes.json") -> List[Recipe]:
    """Load and validate recipes from a JSON file into Recipe objects."""
    records = _load_json_list(file_path, "Recipes")
    recipes: List[Recipe] = []
    seen_ids = set()

    required_fields = (
        "recipe_id",
        "recipe_name",
        "source_name",
        "source_url",
        "ingredients",
    )

    for idx, record in enumerate(records):
        if not isinstance(record, dict):
            raise DataValidationError(
                f"Recipe at index {idx} must be a JSON object."
            )

        for field_name in required_fields:
            if field_name not in record:
                raise DataValidationError(
                    f"Recipe at index {idx} is missing required field '{field_name}'."
                )

        recipe_id = str(record["recipe_id"]).strip()
        recipe_name = str(record["recipe_name"]).strip()
        source_name = str(record["source_name"]).strip()
        source_url = str(record["source_url"]).strip()

        if not recipe_id:
            raise DataValidationError(f"Recipe at index {idx} has an empty 'recipe_id'.")
        if recipe_id in seen_ids:
            raise DataValidationError(f"Duplicate recipe_id found: '{recipe_id}'.")
        seen_ids.add(recipe_id)

        if not recipe_name:
            raise DataValidationError(f"Recipe '{recipe_id}' has an empty 'recipe_name'.")
        if not source_name:
            raise DataValidationError(f"Recipe '{recipe_id}' has an empty 'source_name'.")

        raw_ingredients = record["ingredients"]
        if not isinstance(raw_ingredients, list) or len(raw_ingredients) == 0:
            raise DataValidationError(
                f"Recipe '{recipe_id}' must have a non-empty 'ingredients' list."
            )

        ingredient_items: List[IngredientItem] = []
        for ing_idx, ing in enumerate(raw_ingredients):
            context = f"Recipe '{recipe_id}', ingredient #{ing_idx + 1}"
            if not isinstance(ing, dict):
                raise DataValidationError(f"{context} must be a JSON object.")

            for ing_field in ("original_name", "original_quantity", "normalized_name"):
                if ing_field not in ing or not str(ing[ing_field]).strip():
                    raise DataValidationError(
                        f"{context} is missing required field '{ing_field}'."
                    )

            excluded = bool(ing.get("excluded_from_planning", False))
            raw_qty = ing.get("planning_quantity")
            raw_unit = ing.get("planning_unit")

            planning_qty = None
            planning_unit = None

            if raw_qty is not None:
                planning_qty = _validate_positive_number(
                    raw_qty, "planning_quantity", context
                )
                if not raw_unit or not str(raw_unit).strip():
                    raise DataValidationError(
                        f"{context}: 'planning_unit' is required when 'planning_quantity' is set."
                    )
                planning_unit = str(raw_unit).strip()

            ingredient_items.append(
                IngredientItem(
                    original_name=str(ing["original_name"]).strip(),
                    original_quantity=str(ing["original_quantity"]).strip(),
                    normalized_name=str(ing["normalized_name"]).strip(),
                    planning_quantity=planning_qty,
                    planning_unit=planning_unit,
                    excluded_from_planning=excluded,
                )
            )

        recipes.append(
            Recipe(
                recipe_id=recipe_id,
                recipe_name=recipe_name,
                ingredients=ingredient_items,
                source_name=source_name,
                source_url=source_url,
                category=str(record.get("category", "")).strip(),
            )
        )

    return recipes


def load_test_cases(file_path: Union[str, Path] = "data/test_cases.json") -> List[TestCase]:
    """Load and validate fridge test scenarios from a JSON file."""
    records = _load_json_list(file_path, "Test cases")
    test_cases: List[TestCase] = []
    seen_ids = set()

    required_fields = (
        "test_case_id",
        "available_ingredients",
        "urgent_ingredients",
        "num_meals",
    )

    for idx, record in enumerate(records):
        if not isinstance(record, dict):
            raise DataValidationError(
                f"Test case at index {idx} must be a JSON object."
            )

        for field_name in required_fields:
            if field_name not in record:
                raise DataValidationError(
                    f"Test case at index {idx} is missing required field '{field_name}'."
                )

        test_case_id = str(record["test_case_id"]).strip()
        if not test_case_id:
            raise DataValidationError(f"Test case at index {idx} has an empty 'test_case_id'.")
        if test_case_id in seen_ids:
            raise DataValidationError(f"Duplicate test_case_id found: '{test_case_id}'.")
        seen_ids.add(test_case_id)

        num_meals = record["num_meals"]
        if isinstance(num_meals, bool) or not isinstance(num_meals, int) or not (2 <= num_meals <= 7):
            raise DataValidationError(
                f"Test case '{test_case_id}': 'num_meals' must be an integer between 2 and 7."
            )

        raw_available = record["available_ingredients"]
        if not isinstance(raw_available, dict) or len(raw_available) == 0:
            raise DataValidationError(
                f"Test case '{test_case_id}': 'available_ingredients' must be a non-empty object."
            )

        available: dict = {}
        for ing_name, qty in raw_available.items():
            clean_name = str(ing_name).strip()
            if not clean_name:
                raise DataValidationError(
                    f"Test case '{test_case_id}' has an empty ingredient name."
                )
            available[clean_name] = _validate_positive_number(
                qty, clean_name, f"Test case '{test_case_id}'"
            )

        raw_urgent = record["urgent_ingredients"]
        if not isinstance(raw_urgent, list):
            raise DataValidationError(
                f"Test case '{test_case_id}': 'urgent_ingredients' must be a list."
            )
        urgent = [str(item).strip() for item in raw_urgent if str(item).strip()]

        raw_units = record.get("ingredient_units", {})
        if not isinstance(raw_units, dict):
            raise DataValidationError(
                f"Test case '{test_case_id}': 'ingredient_units' must be an object."
            )
        units = {str(k).strip(): str(v).strip() for k, v in raw_units.items()}

        test_cases.append(
            TestCase(
                test_case_id=test_case_id,
                description=str(record.get("description", "")).strip(),
                available_ingredients=available,
                ingredient_units=units,
                urgent_ingredients=urgent,
                num_meals=num_meals,
            )
        )

    return test_cases
