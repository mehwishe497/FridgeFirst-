"""Unit tests for FridgeFirst Phase 2 (models, dataset, unit consistency, and data_loader)."""

from urllib.parse import urlparse
import json
import tempfile
import unittest
from pathlib import Path

from src.data_loader import DataValidationError, load_recipes, load_test_cases
from src.models import IngredientItem, Recipe, State


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RECIPES_PATH = PROJECT_ROOT / "data" / "recipes.json"
TEST_CASES_PATH = PROJECT_ROOT / "data" / "test_cases.json"


def is_recipe_feasible(recipe: Recipe, remaining_ingredients: dict) -> bool:
    """Check strict feasibility: fridge must have enough of every planning ingredient."""
    required = recipe.get_planning_ingredients()
    for ing_name, needed_qty in required.items():
        if remaining_ingredients.get(ing_name, 0.0) < needed_qty:
            return False
    return True


class TestPhase2DataAndModels(unittest.TestCase):
    """Tests covering Phase 2 models, dataset integrity, unit consistency, and validation errors."""

    def test_load_recipes_and_minimum_count(self):
        recipes = load_recipes(RECIPES_PATH)
        self.assertEqual(len(recipes), 51)
        unique_ids = {r.recipe_id for r in recipes}
        self.assertEqual(len(unique_ids), 51)
        self.assertGreaterEqual(len(unique_ids), 50)

    def test_recipe_source_attribution(self):
        recipes = load_recipes(RECIPES_PATH)
        for recipe in recipes:
            self.assertTrue(recipe.recipe_id)
            self.assertTrue(recipe.recipe_name)
            self.assertTrue(recipe.source_name, f"{recipe.recipe_id} missing source_name")
            self.assertTrue(recipe.source_url, f"{recipe.recipe_id} missing source_url")
            self.assertNotEqual(recipe.source_url, "UNRESOLVED")
            parsed = urlparse(recipe.source_url)
            self.assertEqual(parsed.scheme, "https")
            self.assertTrue(parsed.netloc)
            self.assertTrue(
                parsed.path and parsed.path != "/",
                f"{recipe.recipe_id} source_url is not recipe-specific: {recipe.source_url}",
            )

    def test_valid_ingredient_quantities_and_preserved_source_info(self):
        recipes = load_recipes(RECIPES_PATH)
        for recipe in recipes:
            self.assertGreater(len(recipe.ingredients), 0)
            self.assertGreater(len(recipe.get_planning_ingredients()), 0)
            for item in recipe.ingredients:
                self.assertTrue(item.original_name)
                self.assertTrue(item.original_quantity)
                self.assertTrue(item.normalized_name)
                if item.excluded_from_planning:
                    self.assertIsNone(item.planning_quantity)
                else:
                    self.assertIsNotNone(
                        item.planning_quantity,
                        f"{recipe.recipe_id} has null planning_quantity for {item.normalized_name}",
                    )
                    self.assertGreater(item.planning_quantity, 0)
                    self.assertTrue(item.planning_unit)

    def test_canonical_unit_consistency_across_recipes_and_test_cases(self):
        recipes = load_recipes(RECIPES_PATH)
        canonical_units = {}
        for recipe in recipes:
            for item in recipe.ingredients:
                if item.excluded_from_planning or item.planning_unit is None:
                    continue
                if item.normalized_name in canonical_units:
                    self.assertEqual(
                        item.planning_unit,
                        canonical_units[item.normalized_name],
                        f"Inconsistent unit for '{item.normalized_name}' in {recipe.recipe_id}",
                    )
                else:
                    canonical_units[item.normalized_name] = item.planning_unit

        test_cases = load_test_cases(TEST_CASES_PATH)
        for tc in test_cases:
            for ing_name, tc_unit in tc.ingredient_units.items():
                self.assertIn(ing_name, canonical_units)
                self.assertEqual(
                    tc_unit,
                    canonical_units[ing_name],
                    f"Unit mismatch in {tc.test_case_id} for '{ing_name}'",
                )

    def test_strict_recipe_feasibility_no_partial_match(self):
        recipe = Recipe(
            recipe_id="FEAS01",
            recipe_name="Simple Karahi",
            ingredients=[
                IngredientItem("Chicken", "500 g", "chicken", 500.0, "g", False),
                IngredientItem("Tomato", "250 g", "tomato", 250.0, "g", False),
                IngredientItem("Salt", "1 tsp", "salt", None, None, True),
            ],
            source_name="Food Fusion",
            source_url="https://foodfusion.com",
        )
        self.assertTrue(is_recipe_feasible(recipe, {"chicken": 500.0, "tomato": 300.0}))
        self.assertFalse(is_recipe_feasible(recipe, {"chicken": 499.0, "tomato": 300.0}))
        self.assertFalse(is_recipe_feasible(recipe, {"chicken": 500.0}))

    def test_recipe_and_state_objects(self):
        items = [
            IngredientItem("Chicken", "500 g", "chicken", 500.0, "g", False),
            IngredientItem("Salt", "1 tsp", "salt", None, None, True),
        ]
        recipe = Recipe(
            recipe_id="TEST01",
            recipe_name="Test Karahi",
            ingredients=items,
            source_name="Test Source",
            source_url="https://example.com",
        )
        self.assertEqual(recipe.get_planning_ingredients(), {"chicken": 500.0})

        state = State(
            remaining_ingredients={"chicken": 1000.0},
            selected_recipe_ids=["TEST01"],
            last_selected_index=0,
            path_cost=12.5,
        )
        self.assertEqual(state.remaining_ingredients["chicken"], 1000.0)
        self.assertEqual(state.selected_recipe_ids, ["TEST01"])
        self.assertEqual(state.last_selected_index, 0)
        self.assertEqual(state.path_cost, 12.5)

    def test_load_test_cases_and_dataset_alignment(self):
        recipes = load_recipes(RECIPES_PATH)
        dataset_ingredients = {
            item.normalized_name
            for recipe in recipes
            for item in recipe.ingredients
            if not item.excluded_from_planning
        }

        test_cases = load_test_cases(TEST_CASES_PATH)
        self.assertGreaterEqual(len(test_cases), 1)
        for tc in test_cases:
            self.assertTrue(tc.test_case_id)
            self.assertGreaterEqual(tc.num_meals, 2)
            self.assertLessEqual(tc.num_meals, 7)
            for ing_name, qty in tc.available_ingredients.items():
                self.assertGreater(qty, 0)
                self.assertIn(
                    ing_name,
                    dataset_ingredients,
                    f"Test case {tc.test_case_id} uses unknown ingredient '{ing_name}'",
                )

    def test_missing_files_raise_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            load_recipes(PROJECT_ROOT / "data" / "does_not_exist.json")
        with self.assertRaises(FileNotFoundError):
            load_test_cases(PROJECT_ROOT / "data" / "missing_tests.json")

    def test_invalid_json_raises_validation_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = Path(tmpdir) / "bad.json"
            bad_file.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(DataValidationError):
                load_recipes(bad_file)

    def test_duplicate_recipe_ids_raise_validation_error(self):
        sample = [
            {
                "recipe_id": "DUP1",
                "recipe_name": "Recipe A",
                "source_name": "Food Fusion",
                "source_url": "https://foodfusion.com/recipe/a/",
                "ingredients": [
                    {
                        "original_name": "Chicken",
                        "original_quantity": "500 g",
                        "normalized_name": "chicken",
                        "planning_quantity": 500,
                        "planning_unit": "g",
                        "excluded_from_planning": False,
                    }
                ],
            },
            {
                "recipe_id": "DUP1",
                "recipe_name": "Recipe B",
                "source_name": "Masala TV",
                "source_url": "https://masala.tv/b/",
                "ingredients": [
                    {
                        "original_name": "Mutton",
                        "original_quantity": "500 g",
                        "normalized_name": "mutton",
                        "planning_quantity": 500,
                        "planning_unit": "g",
                        "excluded_from_planning": False,
                    }
                ],
            },
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            dup_file = Path(tmpdir) / "dup.json"
            dup_file.write_text(json.dumps(sample), encoding="utf-8")
            with self.assertRaises(DataValidationError):
                load_recipes(dup_file)

    def test_invalid_quantity_raises_validation_error(self):
        sample = [
            {
                "recipe_id": "BADQTY1",
                "recipe_name": "Bad Qty Recipe",
                "source_name": "Food Fusion",
                "source_url": "https://foodfusion.com/recipe/bad/",
                "ingredients": [
                    {
                        "original_name": "Chicken",
                        "original_quantity": "-100 g",
                        "normalized_name": "chicken",
                        "planning_quantity": -100,
                        "planning_unit": "g",
                        "excluded_from_planning": False,
                    }
                ],
            }
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_qty_file = Path(tmpdir) / "bad_qty.json"
            bad_qty_file.write_text(json.dumps(sample), encoding="utf-8")
            with self.assertRaises(DataValidationError):
                load_recipes(bad_qty_file)


if __name__ == "__main__":
    unittest.main()
