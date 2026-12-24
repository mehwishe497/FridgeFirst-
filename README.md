# FridgeFirst: Smart Ingredient Usage & Meal Planner

## Project Description
**FridgeFirst** is an AI-based standalone desktop application designed to help households reduce food waste by planning meals around the ingredients already in their refrigerator.

## Main Objective
To recommend optimal meal combinations (between 2 and 7 meals) that maximize the use of available ingredients—especially those close to expiry—and minimize weighted food waste using AI search algorithms.

## How the Application Will Work
1. The user enters the ingredients currently available in their refrigerator.
2. The user specifies the quantity of each ingredient.
3. The user marks which ingredients are close to expiry.
4. The user selects the number of meals required (2 to 7).
5. The application uses AI search algorithms to evaluate recipe combinations and recommend meal plans that minimize weighted food waste.

## Technologies Used
- **Python 3** — Core programming language
- **Tkinter** — Built-in Python library for the standalone desktop GUI
- **JSON** — Storage format for the recipe dataset and test cases
- **Matplotlib** — Plotting experiment and algorithm comparison graphs

## Mandatory Recipe Dataset Requirement
Per the instructor's conditional approval, the recipe dataset (`data/recipes.json`) must meet the following requirements:
- Contain **at least 50 Pakistani recipes**.
- Recipes must be collected from publicly available cookbooks and credible Pakistani food websites (such as Masala TV and other trusted Pakistani recipe websites).
- **Do not invent** recipes or sources.
- **Record the source** of every recipe.
- Maintain **variety** across the Pakistani recipes.

*(Note: Recipe collection and dataset creation are planned for Phase 2 and are not yet implemented.)*

## Current Development Status
- **Phase 1 (Project Foundation):** Completed.
  - Project folder structure, initial documentation, `.gitignore`, `requirements.txt`, and AI-use log created and pushed to `main`.
- **Phase 2 (Dataset, Models & Problem Formulation):** Completed.
  - Collected **51 authentic Pakistani recipes** in `data/recipes.json` from trusted sources (Food Fusion, Masala TV, SooperChef, Flour & Spice, Tea for Turmeric), each with a verified recipe-specific source URL, preserved original ingredient names/quantities, and canonical planning units (`g`, `ml`, `pcs`). (A backup of the pre-cleanup 55-recipe file is saved in `data/recipes.backup.json`.)
  - Added beginner-friendly data models (`src/models.py`) and JSON loader/validator (`src/data_loader.py`).
  - Added 6 fridge test scenarios in `data/test_cases.json`.
  - Documented the search problem formulation in `report/problem_formulation.md`.
  - Added unit tests in `tests/test_phase2.py`.
- **Not yet implemented (Planned for Phase 3+):** Search problem implementation (`problem.py`), AI search algorithms (DFS, UCS, A*), desktop GUI, and experiment graphs.

## How to Run the Data Loader and Tests (Windows)
From the project root (`AI_FINAL_PROJECT`):
```powershell
python -c "from src.data_loader import load_recipes, load_test_cases; print('Recipes:', len(load_recipes())); print('Test cases:', len(load_test_cases()))"
python -m unittest discover -s tests -v
```

## Expected Project Structure
```text
AI_FINAL_PROJECT/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── recipes.json
│   └── test_cases.json
│
├── src/
│   ├── __init__.py
│   ├── models.py
│   └── data_loader.py
│
├── tests/
│   ├── __init__.py
│   └── test_phase2.py
│
├── results/
│
└── report/
    ├── ai_use_log.md
    └── problem_formulation.md
```
