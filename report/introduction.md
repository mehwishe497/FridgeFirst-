# Introduction

## 1. Overview of FridgeFirst
**FridgeFirst: Smart Ingredient Usage & Meal Planner** is a standalone desktop application being developed in Python 3 to help households plan daily meals around the ingredients already stored in their refrigerator. Rather than encouraging users to buy new groceries for every dish, FridgeFirst starts from what is currently available at home, accounts for ingredient quantities and expiry urgency, and recommends a practical combination of two to seven meals. The system is designed with a modular architecture: Python 3 and JSON power the implemented data and search-problem layers, while a Tkinter desktop graphical user interface (GUI) and Matplotlib experimental graphs are planned for later phases.

## 2. Problem Statement and Motivation
Household food waste is a common everyday problem. Families frequently purchase fresh produce, dairy, meat, and lentils without a clear multi-day meal plan, causing perishable items to spoil before they are used. At the same time, deciding what to cook from a partially stocked refrigerator is mentally tiring—especially when a household needs to plan several consecutive meals without running out of key ingredients or repeating the same dish.

Reducing food waste and using available ingredients efficiently matters for both economic and environmental reasons. Every spoiled item represents wasted household money, wasted cooking resources, and unnecessary organic waste. Traditional recipe websites and cookbooks do not solve this planning problem directly because they are organized around individual dishes rather than multi-meal ingredient optimization. A user searching for one recipe at a time can easily overlook ingredients that are about to expire or select dishes that exceed the quantities actually available in the fridge.

## 3. Purpose of the Smart Meal-Planning System
The primary purpose of FridgeFirst is to bridge the gap between raw refrigerator inventory and practical meal planning. Specifically, the planned system will accept four user inputs:
1. The ingredients currently available in the refrigerator.
2. The available quantity of each ingredient.
3. Which ingredients are marked as close to expiry (urgent).
4. The required number of meals (between 2 and 7).

Using these inputs, FridgeFirst evaluates combinations of authentic recipes under strict feasibility rules—meaning a recipe can only be selected if the refrigerator contains sufficient quantities of every required planning ingredient, without partial matching or negative remaining inventory. Pantry staples such as salt, water, cooking oil, and basic spices are recorded in the dataset for completeness but excluded from fridge-quantity constraints.

## 4. Role of AI Search Algorithms and Urgency Modeling
FridgeFirst models meal planning as a **state-space search problem**, implemented in `src/problem.py` using data structures defined in `src/models.py` and loaded through `src/data_loader.py`. Each search state tracks the remaining ingredient quantities, the list of selected recipe IDs, the index of the last selected recipe (to prevent duplicate recipes and redundant permutations), and the accumulated path cost $g(s)$. A goal state is reached when the exact requested number of meals $N$ has been selected.

To prioritize perishable food, FridgeFirst assigns an urgency weight $w_i$ to every initially stocked ingredient: **urgent ingredients** receive a weight of `3`, whereas **normal ingredients** receive a weight of `1`. Because ingredients are measured in different canonical units—grams (`g`) for solids, milliliters (`ml`) for liquids and pastes, and pieces (`pcs`) for countable items—the implemented problem model evaluates each recipe using a normalized, dimensionless recipe value $V(r)$ based on the proportion of each starting ingredient consumed. Step costs are defined as $\text{step\_cost}(r) = M - V(r) \ge 0$, where $M$ is the maximum recipe value in the dataset. Minimizing accumulated path cost $g(s)$ directly minimizes the **weighted remaining-inventory score** $\text{Waste}(s)$—a dimensionless score measuring unused urgency-weighted ingredient fractions rather than physical waste in grams.

In the upcoming development phases, FridgeFirst will apply AI search algorithms—including **Depth-First Search (DFS)**, **Uniform Cost Search (UCS)**, and **A\***—to explore feasible meal combinations and compare their solution quality and computational efficiency. These search algorithms, along with the planned Tkinter desktop GUI and Matplotlib experiment graphs, have not yet been implemented.

## 5. The Pakistani Recipe Dataset
A central contribution of the project's data layer is its curated Pakistani recipe dataset (`data/recipes.json`). To ensure cultural relevance and real-world usability, the dataset contains **51 distinct, authentic Pakistani recipes** collected from credible published culinary sources—specifically Food Fusion (42 recipes), Masala TV (4 recipes), SooperChef (3 recipes), Flour & Spice (1 recipe), and Tea for Turmeric (1 recipe). Each recipe preserves its original published name, ingredient names, source quantities, and verified recipe-specific URL, while also providing normalized planning quantities and canonical units across ten dish categories: Chicken (11), Daal (7), Beef (6), Mutton (6), Vegetable (6), Dessert (6), Rice (5), Snacks (2), Breakfast (1), and Drink (1). In addition, six structured fridge scenarios are stored in `data/test_cases.json` to support systematic testing.

## 6. Objectives and Expected Benefits
The main objectives of FridgeFirst are:
- To minimize the weighted remaining-inventory score by prioritizing ingredients close to expiry.
- To recommend feasible, non-duplicate Pakistani meal plans for 2 to 7 meals based on real inventory constraints.
- To provide a clean, testable software architecture separating data models, validation, search problem formulation, and planned search algorithms.
- To evaluate and compare uninformed and informed AI search strategies once implemented.

By automating multi-meal planning around existing fridge contents, FridgeFirst aims to save households money, reduce avoidable food spoilage, and simplify daily meal decisions.
