"""Unit tests for FridgeFirst MealPlanningProblem (src/problem.py)."""

import unittest
from pathlib import Path

from src.data_loader import load_recipes, load_test_cases
from src.models import IngredientItem, Recipe
from src.problem import MealPlanningProblem, NORMAL_WEIGHT, URGENT_WEIGHT


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _make_recipe(recipe_id: str, name: str, items: list) -> Recipe:
    ingredients = [
        IngredientItem(
            original_name=ing_name,
            original_quantity=f"{qty} {unit}",
            normalized_name=ing_name,
            planning_quantity=qty,
            planning_unit=unit,
            excluded_from_planning=False,
        )
        for ing_name, qty, unit in items
    ]
    return Recipe(
        recipe_id=recipe_id,
        recipe_name=name,
        ingredients=ingredients,
        source_name="Food Fusion",
        source_url="https://foodfusion.com/recipe/sample/",
    )


class TestMealPlanningProblem(unittest.TestCase):
    """Tests covering initial state, actions, transitions, goal, scoring, and waste."""

    def setUp(self):
        self.r1 = _make_recipe("R1", "Chicken Rice", [("chicken", 500.0, "g"), ("rice", 250.0, "g")])
        self.r2 = _make_recipe("R2", "Egg Omelette", [("egg", 2.0, "pcs"), ("tomato", 100.0, "g")])
        self.r3 = _make_recipe("R3", "Chicken Karahi", [("chicken", 600.0, "g"), ("tomato", 200.0, "g")])

        self.initial_fridge = {
            "chicken": 1000.0,
            "rice": 500.0,
            "egg": 4.0,
            "tomato": 200.0,
        }
        self.problem = MealPlanningProblem(
            recipes=[self.r1, self.r2, self.r3],
            initial_ingredients=self.initial_fridge,
            urgent_ingredients=["egg"],
            num_meals=2,
        )

    def test_initial_state_and_weights(self):
        s0 = self.problem.get_initial_state()
        self.assertEqual(s0.remaining_ingredients, self.initial_fridge)
        self.assertEqual(s0.selected_recipe_ids, [])
        self.assertEqual(s0.last_selected_index, -1)
        self.assertEqual(s0.path_cost, 0.0)
        self.assertEqual(self.problem.get_ingredient_weight("egg"), URGENT_WEIGHT)
        self.assertEqual(self.problem.get_ingredient_weight("chicken"), NORMAL_WEIGHT)

    def test_strict_feasibility_and_available_actions(self):
        s0 = self.problem.get_initial_state()
        self.assertEqual(self.problem.get_available_actions(s0), [0, 1, 2])

        # Select R1 (uses 500 chicken, 250 rice -> 500 chicken left)
        s1 = self.problem.apply_action(s0, 0)
        # R3 requires 600 chicken, so only R2 (index 1) is feasible now
        self.assertEqual(self.problem.get_available_actions(s1), [1])

    def test_no_duplicate_or_out_of_order_selection(self):
        s0 = self.problem.get_initial_state()
        s1 = self.problem.apply_action(s0, 1)  # select R2 at index 1
        with self.assertRaises(ValueError):
            self.problem.apply_action(s1, 1)  # duplicate index
        with self.assertRaises(ValueError):
            self.problem.apply_action(s1, 0)  # earlier index

    def test_missing_planning_quantity_raises_error(self):
        bad_recipe = Recipe(
            recipe_id="BAD",
            recipe_name="Bad Recipe",
            ingredients=[
                IngredientItem("Paneer", "3 packets", "paneer", None, None, False)
            ],
            source_name="Masala TV",
            source_url="https://masala.tv/sample/",
        )
        with self.assertRaises(ValueError):
            MealPlanningProblem([bad_recipe], {"paneer": 500.0}, [], 2)

    def test_normalized_scoring_non_negative_step_cost_and_waste_identity(self):
        # V(R1) = 1*(500/1000) + 1*(250/500) = 1.0
        # V(R2) = 3*(2/4) + 1*(100/200) = 1.5 + 0.5 = 2.0
        # V(R3) = 1*(600/1000) + 1*(200/200) = 1.6
        self.assertAlmostEqual(self.problem.calculate_recipe_value(self.r1), 1.0)
        self.assertAlmostEqual(self.problem.calculate_recipe_value(self.r2), 2.0)
        self.assertAlmostEqual(self.problem.calculate_recipe_value(self.r3), 1.6)
        self.assertAlmostEqual(self.problem.max_recipe_value, 2.0)

        # Non-negative step costs: M - V(r)
        self.assertAlmostEqual(self.problem.get_step_cost(self.r1), 1.0)
        self.assertAlmostEqual(self.problem.get_step_cost(self.r2), 0.0)
        self.assertAlmostEqual(self.problem.get_step_cost(self.r3), 0.4)

        s0 = self.problem.get_initial_state()
        s1 = self.problem.apply_action(s0, 0)  # R1
        s2 = self.problem.apply_action(s1, 1)  # R2

        self.assertTrue(self.problem.is_goal(s2))
        self.assertEqual(self.problem.get_available_actions(s2), [])
        self.assertAlmostEqual(s2.path_cost, 1.0)

        # Verify Waste == T - N*M + g
        expected_waste = (
            self.problem.total_initial_weight
            - self.problem.num_meals * self.problem.max_recipe_value
            + s2.path_cost
        )
        self.assertAlmostEqual(self.problem.calculate_waste(s2), expected_waste)

    def test_problem_works_with_real_dataset_and_test_cases(self):
        recipes = load_recipes(PROJECT_ROOT / "data" / "recipes.json")
        test_cases = load_test_cases(PROJECT_ROOT / "data" / "test_cases.json")
        problem = MealPlanningProblem.from_test_case(recipes, test_cases[0])
        s0 = problem.get_initial_state()
        actions = problem.get_available_actions(s0)
        self.assertGreater(len(actions), 0)
        s1 = problem.apply_action(s0, actions[0])
        self.assertEqual(len(s1.selected_recipe_ids), 1)
        self.assertGreaterEqual(s1.path_cost, 0.0)


if __name__ == "__main__":
    unittest.main()
