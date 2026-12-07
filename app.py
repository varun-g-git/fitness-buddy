"""
Fitness Buddy – Flask Backend
Reads fitness_buddy_nutrition_dataset.csv and returns the best-matched
nutrition plan for a given user profile via /api/recommend.
"""

import csv
import math
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ── Load dataset once at startup ──────────────────────────────────────────────
CSV_PATH = os.path.join(os.path.dirname(__file__), "fitness_buddy_nutrition_dataset.csv")

DATASET = []
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        DATASET.append(row)


def _float(val):
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0


def find_best_match(gender, age, height_cm, weight_kg,
                    activity_level, fitness_goal,
                    diet_preference, budget_tier):
    """
    Score every row in the dataset and return the closest match.

    Scoring (lower is better):
      • Exact matches on categorical fields add 0 penalty; mismatches add a weight.
      • Numeric distance is normalised and added.
    """
    bmi = weight_kg / ((height_cm / 100) ** 2)

    best_row = None
    best_score = float("inf")

    for row in DATASET:
        score = 0.0

        # ── Categorical matching (mismatches → penalty points) ──────────────
        if row["Gender"].lower() != gender.lower():
            score += 10

        if row["Activity_Level"].lower() != activity_level.lower():
            score += 15

        if row["Fitness_Goal"].lower() != fitness_goal.lower():
            score += 20

        if row["Diet_Preference"].lower() != diet_preference.lower():
            score += 15

        if row["Budget_Tier"].lower() != budget_tier.lower():
            score += 5

        # ── Numeric distance ─────────────────────────────────────────────────
        row_age = _float(row["Age"])
        row_weight = _float(row["Weight_kg"])
        row_height = _float(row["Height_cm"])
        row_bmi = _float(row["BMI"])

        score += abs(age - row_age) * 0.3
        score += abs(weight_kg - row_weight) * 0.5
        score += abs(height_cm - row_height) * 0.2
        score += abs(bmi - row_bmi) * 1.0

        if score < best_score:
            best_score = score
            best_row = row

    return best_row, bmi


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/api/recommend", methods=["POST"])
def recommend():
    data = request.get_json(force=True)

    required = ["gender", "age", "height_cm", "weight_kg",
                "activity_level", "fitness_goal",
                "diet_preference", "budget_tier"]
    missing = [f for f in required if f not in data or str(data[f]).strip() == ""]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        age = int(data["age"])
        height_cm = float(data["height_cm"])
        weight_kg = float(data["weight_kg"])
    except ValueError:
        return jsonify({"error": "age, height_cm and weight_kg must be numbers"}), 400

    row, bmi = find_best_match(
        gender=data["gender"],
        age=age,
        height_cm=height_cm,
        weight_kg=weight_kg,
        activity_level=data["activity_level"],
        fitness_goal=data["fitness_goal"],
        diet_preference=data["diet_preference"],
        budget_tier=data["budget_tier"],
    )

    if not row:
        return jsonify({"error": "No matching profile found in dataset"}), 404

    # Classify BMI
    if bmi < 18.5:
        bmi_category = "Underweight"
    elif bmi < 25:
        bmi_category = "Normal weight"
    elif bmi < 30:
        bmi_category = "Overweight"
    else:
        bmi_category = "Obese"

    response = {
        "bmi": round(bmi, 1),
        "bmi_category": bmi_category,
        "matched_profile": {
            "gender": row["Gender"],
            "age": row["Age"],
            "height_cm": row["Height_cm"],
            "weight_kg": row["Weight_kg"],
            "activity_level": row["Activity_Level"],
            "fitness_goal": row["Fitness_Goal"],
            "diet_preference": row["Diet_Preference"],
            "budget_tier": row["Budget_Tier"],
        },
        "nutrition": {
            "target_calories_kcal": int(_float(row["Target_Calories_kcal"])),
            "protein_g": int(_float(row["Protein_g"])),
            "carbs_g": int(_float(row["Carbs_g"])),
            "fats_g": int(_float(row["Fats_g"])),
            "fiber_g": int(_float(row["Fiber_g"])),
            "water_intake_l": float(row["Water_Intake_L"]),
            "daily_food_budget_inr": int(_float(row["Daily_Food_Budget_INR"])),
        },
        "meal_plan": {
            "breakfast": row["Breakfast_Suggestion"],
            "lunch": row["Lunch_Suggestion"],
            "dinner": row["Dinner_Suggestion"],
            "snack": row["Snack_Suggestion"],
        },
    }
    return jsonify(response)


@app.route("/api/options", methods=["GET"])
def options():
    """Return distinct dropdown values extracted from dataset."""
    return jsonify({
        "activity_levels": [
            "Sedentary", "Lightly Active", "Moderately Active",
            "Very Active", "Extremely Active"
        ],
        "fitness_goals": ["Weight Loss", "Weight Gain", "Muscle Gain", "Maintenance"],
        "diet_preferences": [
            "Vegetarian", "Non-Vegetarian", "Vegan", "Eggetarian"
        ],
        "budget_tiers": ["Low", "Medium", "High"],
    })


@app.route("/", methods=["GET"])
def index():
    return "Fitness Buddy API is running. POST to /api/recommend"


if __name__ == "__main__":
    app.run(debug=True, port=5000)
