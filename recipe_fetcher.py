import requests
import json
import cohere

# --- PASTE YOUR SECRET COHERE API KEY HERE ---
# The key you have is correct and has been working.
COHERE_API_KEY = "XfrHab7arbfhmEd12Qfrp4n7TsZRY6UHguglXiqN"

# ==============================================================================
# Part 1: Functions for getting recipe data from TheMealDB API
# ==============================================================================

def get_recipe_by_name(dish_name):
    """Fetches recipe data by searching for the exact dish name."""
    api_url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={dish_name}"
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_recipes_by_ingredient(ingredient):
    """Fetches a list of recipes containing a specific main ingredient."""
    api_url = f"https://www.themealdb.com/api/json/v1/1/filter.php?i={ingredient}"
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_recipe_by_id(meal_id):
    """Fetches the full details of a recipe using its unique ID."""
    api_url = f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}"
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def parse_recipe(recipe_data):
    """Parses the raw JSON data from TheMealDB into a clean dictionary."""
    if not recipe_data or not recipe_data['meals']:
        return None
    meal = recipe_data['meals'][0]
    ingredients = []
    for i in range(1, 21):
        ingredient = meal.get(f'strIngredient{i}')
        measure = meal.get(f'strMeasure{i}')
        if ingredient and ingredient.strip():
            ingredients.append(f"{measure.strip()} {ingredient.strip()}")
        else:
            break
    return {
        "dish_name": meal['strMeal'],
        "category": meal['strCategory'],
        "area": meal['strArea'],
        "ingredients": ingredients,
        "instructions": meal['strInstructions']
    }

# ==============================================================================
# Part 2: Functions for interacting with the Cohere AI API
# ==============================================================================

try:
    co = cohere.Client(COHERE_API_KEY)
except Exception:
    co = None

def query_cohere_model(prompt):
    """Sends a prompt to the Cohere API and gets a response."""
    if not co:
        return "Cohere client could not be initialized. Please check your API key."
    try:
        # --- Using the correct, "Live" model name you found ---
        response = co.chat(
            model='command-a-03-2025',  
            message=prompt
        )
        return response.text
    except Exception as e:
        return f"An error occurred with the Cohere API: {e}"

# ==============================================================================
# Part 3: The Main Application Loop
# ==============================================================================

def main():
    """Runs the main interactive loop for the chatbot."""
    if "PASTE_YOUR_COHERE_API_KEY_HERE" in COHERE_API_KEY or not co:
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        print("!!! ERROR: Please paste your new Cohere API key      !!!")
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        return

    print("\nWelcome to the AI-Powered Recipe Chatbot! (Using Stable Cloud AI: Cohere)")
    print("Ask for a recipe, or type 'quit' to exit.")
    
    while True:
        user_input = input("\nWhat would you like to make? ").strip()
        if user_input.lower() == 'quit':
            print("Enjoy your cooking!")
            break
        if not user_input:
            continue

        print(f"Searching trusted database for '{user_input}'...")
        recipe_data = get_recipe_by_name(user_input)
        final_recipe_data = None

        if not recipe_data or not recipe_data['meals']:
            print(f"No exact match found. Trying ingredient search...")
            primary_ingredient = user_input.split()[0]
            ingredient_recipes = get_recipes_by_ingredient(primary_ingredient)
            if ingredient_recipes and ingredient_recipes['meals']:
                print(f"Found these dishes with '{primary_ingredient}':")
                meals = ingredient_recipes['meals']
                for i, meal in enumerate(meals[:10]):
                    print(f"  {i + 1}. {meal['strMeal']}")
                try:
                    choice = int(input("\nPlease select a recipe number (or 0 to cancel): "))
                    if 1 <= choice <= len(meals[:10]):
                        selected_meal = meals[choice - 1]
                        print(f"Fetching details for '{selected_meal['strMeal']}'...")
                        final_recipe_data = get_recipe_by_id(selected_meal['idMeal'])
                    else:
                        print("Cancelled.")
                        continue
                except ValueError:
                    print("Invalid input.")
                    continue
        else:
            final_recipe_data = recipe_data

        final_response = None
        if final_recipe_data:
            parsed_data = parse_recipe(final_recipe_data)
            if parsed_data:
                recipe_json_str = json.dumps(parsed_data, indent=2)
                prompt = f"You are a helpful recipe bot. A user asked for '{user_input}'. Convert the following JSON recipe data into a friendly, conversational response. \n\n{recipe_json_str}"
                print("Asking the cloud AI to format the recipe...")
                final_response = query_cohere_model(prompt)
        else:
            prompt = f"You are an expert chef. Generate a complete, high-quality recipe for '{user_input}'. The recipe must include a list of ingredients with measurements and clear, step-by-step instructions. Start your response with a disclaimer that the recipe is AI-generated and has not been tested."
            print("Our database failed. Asking the cloud AI to generate a recipe...")
            final_response = query_cohere_model(prompt)

        if final_response:
            print("\n--- Your AI Chef ---")
            print(final_response)

if __name__ == "__main__":
    main()