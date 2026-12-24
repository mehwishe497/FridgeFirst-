"""Search problem definition for the FridgeFirst meal planner."""

from typing import Dict, Iterable, List

from src.models import Recipe, State, TestCase


URGENT_WEIGHT = 3.0
NORMAL_WEIGHT = 1.0


class MealPlanningProblem:
    """Models FridgeFirst meal planning as a state-space search problem."""

    def __init__(
        self,
        recipes: List[Recipe],
        initial_ingredients: Dict[str, float],
        urgent_ingredients: Iterable[str],
        num_meals: int,
    ) -> None:
        if isinstance(num_meals, bool) or not isinstance(num_meals, int) or not (2 <= num_meals <= 7):
            raise ValueError(f"num_meals must be an integer between 2 and 7, got {num_meals}.")

        cleaned_initial: Dict[str, float] = {}
        for name, qty in initial_ingredients.items():
            if qty < 0:
                raise ValueError(f"Initial quantity for '{name}' cannot be negative: {qty}.")
            cleaned_initial[name] = float(qty)

        for recipe in recipes:
            self._validate_recipe_quantities(recipe)

        self.recipes = list(recipes)
        self.initial_ingredients = cleaned_initial
        self.urgent_ingredients = set(urgent_ingredients)
        self.num_meals = num_meals

        self.recipe_values: Dict[str, float] = {
            recipe.recipe_id: self.calculate_recipe_value(recipe)
            for recipe in self.recipes
        }
        self.max_recipe_value: float = (
            max(self.recipe_values.values()) if self.recipe_values else 0.0
        )
        self.total_initial_weight: float = sum(
            self.get_ingredient_weight(name)
            for name, qty in self.initial_ingredients.items()
            if qty > 0
        )

    @classmethod
    def from_test_case(cls, recipes: List[Recipe], test_case: TestCase) -> "MealPlanningProblem":
        """Create a MealPlanningProblem directly from a TestCase object."""
        return cls(
            recipes=recipes,
            initial_ingredients=test_case.available_ingredients,
            urgent_ingredients=test_case.urgent_ingredients,
            num_meals=test_case.num_meals,
        )

    def _validate_recipe_quantities(self, recipe: Recipe) -> None:
        """Ensure no non-excluded ingredient is missing a planning quantity."""
        for item in recipe.ingredients:
            if not item.excluded_from_planning:
                if item.planning_quantity is None or item.planning_quantity <= 0:
                    raise ValueError(
                        f"Recipe '{recipe.recipe_id}' has invalid or missing "
                        f"planning_quantity for '{item.normalized_name}'."
                    )

    def get_ingredient_weight(self, ingredient_name: str) -> float:
        """Return 3.0 for urgent ingredients and 1.0 for normal ingredients."""
        if ingredient_name in self.urgent_ingredients:
            return URGENT_WEIGHT
        return NORMAL_WEIGHT

    def get_initial_state(self) -> State:
        """Create the starting search state from the user's fridge inventory."""
        return State(
            remaining_ingredients=dict(self.initial_ingredients),
            selected_recipe_ids=[],
            last_selected_index=-1,
            path_cost=0.0,
        )

    def is_recipe_feasible(self, state: State, recipe: Recipe) -> bool:
        """Return True only if the fridge has enough of EVERY required ingredient."""
        self._validate_recipe_quantities(recipe)
        required = recipe.get_planning_ingredients()
        for ing_name, needed_qty in required.items():
            available_qty = state.remaining_ingredients.get(ing_name, 0.0)
            if available_qty < needed_qty:
                return False
        return True

    def get_available_actions(self, state: State) -> List[int]:
        """Return indices of feasible recipes that can be selected next.

        Only considers indices greater than state.last_selected_index to avoid
        duplicate recipes and redundant permutations.
        """
        if self.is_goal(state):
            return []

        actions: List[int] = []
        start_index = state.last_selected_index + 1
        for idx in range(start_index, len(self.recipes)):
            if self.is_recipe_feasible(state, self.recipes[idx]):
                actions.append(idx)
        return actions

    def calculate_recipe_value(self, recipe: Recipe) -> float:
        """Compute V(r) using the normalized dimensionless fridge-fraction formula."""
        self._validate_recipe_quantities(recipe)
        required = recipe.get_planning_ingredients()
        value = 0.0
        for ing_name, needed_qty in required.items():
            initial_qty = self.initial_ingredients.get(ing_name, 0.0)
            if initial_qty > 0:
                weight = self.get_ingredient_weight(ing_name)
                value += weight * (needed_qty / initial_qty)
        return value

    def get_step_cost(self, recipe: Recipe) -> float:
        """Return the non-negative step cost (M - V(r)) for selecting a recipe."""
        value = self.recipe_values.get(
            recipe.recipe_id, self.calculate_recipe_value(recipe)
        )
        step_cost = self.max_recipe_value - value
        return max(0.0, step_cost)

    def apply_action(self, state: State, recipe_index: int) -> State:
        """Transition to a new state by selecting the recipe at recipe_index."""
        if not (0 <= recipe_index < len(self.recipes)):
            raise IndexError(f"Recipe index out of range: {recipe_index}.")
        if recipe_index <= state.last_selected_index:
            raise ValueError(
                f"Recipe index {recipe_index} must be greater than "
                f"last_selected_index ({state.last_selected_index})."
            )
        if self.is_goal(state):
            raise ValueError("Cannot select another recipe: goal number of meals already reached.")

        recipe = self.recipes[recipe_index]
        if not self.is_recipe_feasible(state, recipe):
            raise ValueError(
                f"Recipe '{recipe.recipe_id}' ({recipe.recipe_name}) is not feasible "
                "with the remaining fridge ingredients."
            )

        new_remaining = dict(state.remaining_ingredients)
        for ing_name, needed_qty in recipe.get_planning_ingredients().items():
            updated_qty = new_remaining[ing_name] - needed_qty
            if updated_qty < 0:
                raise ValueError(
                    f"Negative remaining quantity for '{ing_name}': {updated_qty}."
                )
            new_remaining[ing_name] = updated_qty

        new_selected = list(state.selected_recipe_ids) + [recipe.recipe_id]
        new_cost = state.path_cost + self.get_step_cost(recipe)

        return State(
            remaining_ingredients=new_remaining,
            selected_recipe_ids=new_selected,
            last_selected_index=recipe_index,
            path_cost=new_cost,
        )

    def is_goal(self, state: State) -> bool:
        """Return True when the requested number of meals has been selected."""
        return len(state.selected_recipe_ids) == self.num_meals

    def calculate_waste(self, state: State) -> float:
        """Compute the weighted leftover score using normalized fridge fractions."""
        waste = 0.0
        for ing_name, initial_qty in self.initial_ingredients.items():
            if initial_qty > 0:
                remaining_qty = state.remaining_ingredients.get(ing_name, 0.0)
                weight = self.get_ingredient_weight(ing_name)
                waste += weight * (remaining_qty / initial_qty)
        return waste
