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
- **Phase 1 (Project Foundation):** In progress / initial setup.
  - Project folder structure, documentation, `.gitignore`, `requirements.txt`, and AI-use log initialized.
  - **Not yet implemented:** Recipe dataset (`recipes.json`), test cases (`test_cases.json`), data models, data loader, search problem formulation, AI search algorithms (DFS, UCS), desktop GUI, and experiment graphs.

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
│   └── __init__.py
│
├── tests/
│   └── __init__.py
│
├── results/
│
└── report/
    └── ai_use_log.md
```
