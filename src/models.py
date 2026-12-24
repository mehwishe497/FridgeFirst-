"""Simple data models for the FridgeFirst meal planner."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class IngredientItem:
    """Represents one ingredient inside a recipe."""

    original_name: str
    original_quantity: str
    normalized_name: str
    planning_quantity: Optional[float] = None
    planning_unit: Optional[str] = None
    excluded_from_planning: bool = False


@dataclass
class Recipe:
    """Represents a single Pakistani recipe with source attribution."""

    recipe_id: str
    recipe_name: str
    ingredients: List[IngredientItem]
    source_name: str
    source_url: str
    category: str = ""

    def get_planning_ingredients(self) -> Dict[str, float]:
        """Return a mapping of normalized ingredient names to planning quantities.

        Only includes ingredients that are not excluded from planning and have
        a numeric planning quantity.
        """
        planning: Dict[str, float] = {}
        for item in self.ingredients:
            if not item.excluded_from_planning and item.planning_quantity is not None:
                planning[item.normalized_name] = (
                    planning.get(item.normalized_name, 0.0) + item.planning_quantity
                )
        return planning


@dataclass
class State:
    """Represents a search state during meal planning."""

    remaining_ingredients: Dict[str, float]
    selected_recipe_ids: List[str] = field(default_factory=list)
    last_selected_index: int = -1
    path_cost: float = 0.0


@dataclass
class TestCase:
    """Represents one fridge scenario for testing meal planning."""

    test_case_id: str
    description: str
    available_ingredients: Dict[str, float]
    ingredient_units: Dict[str, str]
    urgent_ingredients: List[str]
    num_meals: int
