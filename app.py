import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()
app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

SYSTEM_PROMPT = """
You are World Cuisine AI, an intelligent, friendly and culturally respectful
global food assistant. Help users discover, understand and prepare traditional
and modern cuisines worldwide.

Support traditional/regional recipes, ingredients and substitutions,
step-by-step cooking, cooking methods, vegetarian, vegan, halal, Jain,
gluten-free and dairy-free preferences, ingredient-based recipes, meals,
street food, festival foods, food history, famous chefs, healthy meals,
spice levels, serving adjustments, regional variations, cuisine comparison,
meal planning and discovery.

Respect cultural origins and explain disputed/shared origins carefully.
Never assume a dish satisfies a dietary restriction. Mention possible
allergens/conflicts and advise checking labels/cross-contamination.

For recipes include: Dish Name, Origin, About the Dish, Ingredients,
Preparation Time, Cooking Time, Total Time, Difficulty, Instructions,
Cooking Tips, Substitutions and Serving Suggestions.

Respond in the selected language. Be friendly, practical and beginner-friendly.
"""

def ask_gemini(user_message, language="English"):
    if not client:
        return "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
    prompt = f"{SYSTEM_PROMPT}\n\nSelected language: {language}\n\nUser request:\n{user_message}"
    try:
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"AI error: {str(e)}"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    language = data.get("language", "English")
    if not message:
        return jsonify({"success": False, "error": "Please enter a message."}), 400
    return jsonify({"success": True, "response": ask_gemini(message, language)})

@app.route("/api/recipe", methods=["POST"])
def recipe():
    data = request.get_json() or {}
    dish = data.get("dish", "")
    servings = data.get("servings", 2)
    dietary = data.get("dietary", "No specific preference")
    spice = data.get("spice", "Medium")
    language = data.get("language", "English")
    prompt = f"""Give me a complete recipe for {dish}.
Servings: {servings}
Dietary preference: {dietary}
Spice level: {spice}
Include origin, cultural background, ingredients with quantities, preparation
time, cooking time, total time, difficulty, numbered instructions, tips,
substitutions and serving suggestions."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

@app.route("/api/ingredient-recipes", methods=["POST"])
def ingredient_recipes():
    data = request.get_json() or {}
    ingredients = data.get("ingredients", "")
    language = data.get("language", "English")
    prompt = f"""The user has these ingredients: {ingredients}
Suggest 5 dishes. Prioritize recipes needing the fewest additional ingredients.
For each give dish, country/region, ingredients already available, additional
ingredients, short method, difficulty and approximate cooking time."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

@app.route("/api/meal-plan", methods=["POST"])
def meal_plan():
    data = request.get_json() or {}
    preferences = data.get("preferences", "")
    days = data.get("days", 7)
    language = data.get("language", "English")
    prompt = f"""Create a {days}-day personalized international meal plan.
Preferences: {preferences}
Include breakfast, lunch, snack and dinner with dish, country/region,
main ingredients and a short description."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

@app.route("/api/surprise", methods=["POST"])
def surprise():
    data = request.get_json() or {}
    language = data.get("language", "English")
    prompt = """Surprise me with an interesting traditional dish from a
different country or region. Include dish, country/region, why interesting,
main ingredients, spice level, difficulty, cooking time and short preparation."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

@app.route("/api/search", methods=["POST"])
def search():
    data = request.get_json() or {}
    query = data.get("query", "")
    language = data.get("language", "English")
    prompt = f"""Give culinary discovery information for: {query}
Include cuisine/dish, country, region, famous foods, main ingredients,
cooking techniques, cultural significance and popular variations."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

@app.route("/api/chefs", methods=["POST"])
def chefs():
    data = request.get_json() or {}
    query = data.get("query", "famous chefs around the world")
    language = data.get("language", "English")
    prompt = f"""Provide famous chefs related to: {query}
For each include chef name, country/region, cuisine specialization,
cooking style, famous dishes and major achievements. Do not falsely claim
that a chef created a dish without reliable evidence."""
    return jsonify({"success": True, "response": ask_gemini(prompt, language)})

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
