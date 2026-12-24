# FridgeFirst Search Problem Formulation

This document defines the mathematical and state-space search model implemented in `src/problem.py` for **FridgeFirst**, using standardized canonical units (`g` for solids, `ml` for liquids/pastes, `pcs` for countable items).

## 1. Overview
FridgeFirst models meal planning as a **state-space search problem**. Given the starting refrigerator inventory, urgent (close-to-expiry) ingredients, and the required number of meals $N$ ($2 \le N \le 7$), the goal is to select $N$ distinct feasible recipes that minimize the **weighted remaining-inventory score**—a dimensionless measure of unused urgency-weighted ingredient fractions, not physical waste in grams.

## 2. State Representation
Each search state $s$ contains four fields:
- **`remaining_ingredients`**: Dictionary mapping each normalized ingredient name to its unused quantity remaining in canonical units.
- **`selected_recipe_ids`**: Ordered list of recipe IDs chosen so far.
- **`last_selected_index`**: Index of the most recently selected recipe in the dataset (enforces $i > \text{last\_selected\_index}$ to avoid permutation duplicates).
- **`path_cost`**: Accumulated path cost $g(s)$.

## 3. Initial State and Starting Score
Search begins from initial state $s_0$ with `remaining_ingredients` initialized to the starting refrigerator quantities $Q_i$, `selected_recipe_ids = []`, `last_selected_index = -1`, and `path_cost = 0.0`. The **starting weighted inventory score** $T$ is the sum of urgency weights across all initially stocked ingredients with positive quantity ($Q_i > 0$):
$$T = \sum_{i:\, Q_i > 0} w_i$$

## 4. Actions and Strict Feasibility
From state $s$, selecting recipe $r_i$ is valid if and only if:
1. $i > \text{last\_selected\_index}$ (prevents duplicate recipes and redundant permutations).
2. $|\text{selected\_recipe\_ids}| < N$.
3. **Strict Feasibility:** Every required planning ingredient $k$ in $r_i$ satisfies $\text{remaining}_k(s) \ge q_{r_i, k}$ (no partial matching or negative quantities). Pantry staples marked `excluded_from_planning = true` (salt, water, oil, spices) do not block feasibility.

## 5. Transition Model
Selecting feasible recipe $r_i$ from state $s$ produces state $s'$ with $\text{remaining}_k(s') = \text{remaining}_k(s) - q_{r_i, k}$ for each required ingredient $k$, `selected_recipe_ids` extended by $r_i.\text{recipe\_id}$, `last_selected_index` $= i$, and `path_cost` $= g(s) + \text{step\_cost}(r_i)$.

## 6. Goal Test
A state $s$ is a goal state when $|\text{selected\_recipe\_ids}| = N$.

## 7. Urgency Weighting
Each ingredient $i$ receives weight $w_i = 3$ if marked urgent (close to expiry), or $w_i = 1$ if normal.

## 8. Normalized Recipe Value, Step Cost, and Path Cost
To combine ingredients across `g`, `ml`, and `pcs` without unit bias, recipe values use normalized, dimensionless fridge fractions:

- **Recipe Value $V(r)$:**
  $$V(r) = \sum_{i:\, Q_i > 0} w_i \cdot \left(\frac{q_{r, i}}{Q_i}\right)$$
  where $w_i \in \{1, 3\}$, $q_{r, i}$ is the recipe planning quantity, $Q_i$ is the initial fridge quantity, and only initially stocked ingredients ($Q_i > 0$) are included.
- **Maximum Recipe Value $M$:** $M = \max_{r \in \text{dataset}} V(r)$.
- **Step Cost:** $\text{step\_cost}(r) = M - V(r) \ge 0$.
- **Accumulated Path Cost $g(s)$:**
  $$g(s) = \sum_{r \in \text{selected}(s)} \text{step\_cost}(r) = N \cdot M - \sum_{r \in \text{selected}(s)} V(r)$$

Non-negative step costs support **Uniform Cost Search (UCS)** optimality. Planned **A\*** search optimality additionally requires an admissible heuristic (and appropriate graph-search/consistency conditions); A\* has not yet been implemented or experimentally verified.

## 9. Weighted Remaining-Inventory Score and Waste Identity
At any state $s$, the **weighted remaining-inventory score** $\text{Waste}(s)$ is:
$$\text{Waste}(s) = \sum_{i:\, Q_i > 0} w_i \cdot \left(\frac{\text{remaining}_i(s)}{Q_i}\right)$$

Because each selected recipe subtracts $q_{r,i}$ from $\text{remaining}_i(s)$, $\text{Waste}(s) = T - \sum_{r \in \text{selected}(s)} V(r)$. Substituting $\sum V(r) = N \cdot M - g(s)$ gives:
$$\text{Waste}(s) = T - N \cdot M + g(s)$$

For a fixed starting inventory ($T$), dataset ($M$), and meal count ($N$), $(T - N \cdot M)$ is constant across all goal states. Therefore, minimizing $g(s)$ guarantees the minimum possible weighted remaining-inventory score among all feasible goal states for the fixed initial inventory, recipe dataset, and meal count.
---

## Appendix A: Standardized Unit Conversion Rules
All planning quantities in `data/recipes.json` and `data/test_cases.json` use one canonical unit per ingredient (`g`, `ml`, or `pcs`), while `original_name` and `original_quantity` remain preserved:
- **Exact metric:** `1 kg = 1000 g`, `1 lb = 454 g`, `1 litre = 1000 ml`.
- **Liquids & pastes (`ml`):** `1 cup = 240 ml`, `1 tbsp = 15 ml`, `1 tsp = 5 ml` (milk, cream, lemon juice, vinegar, tamarind pulp, tomato paste/puree/ketchup, ginger/garlic pastes).
- **Dry grains & lentils (`g`):** `1 cup rice = 185 g`, `1 cup chana/mash/moong daal = 200 g`, `1 cup masoor daal = 190 g`, `1 cup red kidney beans = 184 g`, `1 cup cooked chickpeas = 164 g`.
- **Flours & sugar (`g`):** `1 cup wheat/maize flour = 120 g`, `1 cup gram flour (besan) = 92 g`, `1 cup semolina = 167 g`, `1 cup sugar = 200 g`, `1 tbsp sugar = 12.5 g`, `1 tbsp cornflour = 8 g`.
- **Dairy & fats (`g`):** `1 cup yogurt = 245 g`, `1 tbsp yogurt = 15.3 g`, `1 tbsp butter = 14.2 g`, `1 cup khoya = 200 g`.
- **Produce & herbs (`g`):** `1 medium onion = 110 g` (`1 cup = 160 g`), `1 medium tomato = 123 g` (`1 cup = 180 g`), `1 medium potato = 150 g` (`1 cup = 150 g`), `1 medium capsicum = 120 g` (`1 cup = 150 g`), `1 small eggplant = 200 g`, `1 green chili = 5 g`, `1 garlic clove = 3 g`, `1 cup spinach = 30 g`, `1 cup green peas = 145 g`, `1 cup carrots = 128 g`, `1 cup cauliflower = 107 g`, `1 cup fresh coriander = 16 g`, `1 cup mint = 24 g`.
- **Countable items (`pcs`):** Eggs, bread slices, whole lemons, dry dates, chicken quarters, mutton paya trotters.
