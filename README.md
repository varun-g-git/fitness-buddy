# Fitness Buddy 💪

AI-powered personalised nutrition planner — Problem Statement #13.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the backend (runs on http://localhost:5000)
python app.py

# 3. Open the frontend
# Just open index.html in any browser
```

## Project Structure

```
fitness-buddy/
├── app.py                              ← Flask backend (REST API)
├── index.html                          ← Single-page frontend
├── requirements.txt
└── fitness_buddy_nutrition_dataset.csv ← 500+ row dataset
```

## API

### POST /api/recommend

**Request body (JSON):**
```json
{
  "gender": "Male",
  "age": 28,
  "height_cm": 175,
  "weight_kg": 72,
  "activity_level": "Moderately Active",
  "fitness_goal": "Muscle Gain",
  "diet_preference": "Vegetarian",
  "budget_tier": "Medium"
}
```

**Response:**
```json
{
  "bmi": 23.5,
  "bmi_category": "Normal weight",
  "nutrition": {
    "target_calories_kcal": 2600,
    "protein_g": 150,
    "carbs_g": 320,
    "fats_g": 72,
    "fiber_g": 36,
    "water_intake_l": 3.0,
    "daily_food_budget_inr": 300
  },
  "meal_plan": {
    "breakfast": "...",
    "lunch": "...",
    "dinner": "...",
    "snack": "..."
  },
  "matched_profile": { ... }
}
```

### GET /api/options
Returns valid dropdown values for all categorical fields.

## Technology Stack

| Layer    | Technology               |
|----------|--------------------------|
| Backend  | Python / Flask           |
| Frontend | HTML5 + CSS3 + Vanilla JS|
| Data     | CSV (500+ profiles)      |
| Cloud    | IBM Cloud Lite           |

## Matching Algorithm

The backend uses a **weighted nearest-neighbour** approach:
- Categorical mismatches (activity level, fitness goal, diet) add fixed penalty scores
- Numeric fields (age, weight, height, BMI) contribute a normalised Euclidean distance
- The row with the lowest total score is returned
