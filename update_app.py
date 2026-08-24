import sys
import re

app_file = r"c:\Python Interpreter and IDE\pregnancy\app.py"
html_file = r"c:\Python Interpreter and IDE\pregnancy\templates\index.html"

# UPDATE APP.PY
with open(app_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update load_dotenv
content = content.replace('load_dotenv()', "load_dotenv('test.env')")

# 2. Add Fourth Trimester to diet_plans
target_diet_end = """            "foods_to_avoid": [
                "Spicy foods (can cause heartburn)",
                "Large meals (eat small frequent meals)",
                "Gas-producing foods",
                "High sodium foods",
                "Raw seafood"
            ]
        }
    },"""

replacement_diet_end = """            "foods_to_avoid": [
                "Spicy foods (can cause heartburn)",
                "Large meals (eat small frequent meals)",
                "Gas-producing foods",
                "High sodium foods",
                "Raw seafood"
            ]
        },
        "Fourth Trimester": {
            "foods_to_eat_veg": [
                {"name": "Oats", "benefit": "Supports milk production and provides energy"},
                {"name": "Spinach", "benefit": "Replenishes iron"},
                {"name": "Lentils", "benefit": "Protein for tissue repair"},
                {"name": "Sweet Potatoes", "benefit": "Vitamin A and energy"}
            ],
            "foods_to_eat_non_veg": [
                {"name": "Chicken Soup", "benefit": "Hydration and protein"},
                {"name": "Salmon", "benefit": "Omega-3s for baby's brain via breastmilk"},
                {"name": "Eggs", "benefit": "Quick, easy protein and choline"},
                {"name": "Beef", "benefit": "Iron to rebuild blood supply"}
            ],
            "dry_fruits": [
                {"name": "Almonds", "benefit": "Calcium and healthy fats"},
                {"name": "Walnuts", "benefit": "Brain-boosting Omega-3s"},
                {"name": "Dates", "benefit": "Energy and natural sweetness"}
            ],
            "fruits": [
                {"name": "Papaya", "benefit": "Helps with digestion (if nursing safe)"},
                {"name": "Oranges", "benefit": "Vitamin C for healing"},
                {"name": "Bananas", "benefit": "Potassium"}
            ],
            "foods_to_avoid": [
                "Excessive caffeine",
                "High-mercury fish",
                "Highly processed foods"
            ]
        }
    },"""
content = content.replace(target_diet_end, replacement_diet_end)

# 3. Add Fourth Trimester to exercises
target_exer_end = """            {"name": "Kegel Exercises", "duration": "5-10 mins", "benefits": "Prepares for delivery and recovery", "gif": "https://media.giphy.com/media/3o7TKrEzvLbgzGhiaA/giphy.gif"},
            {"name": "Breathing Exercises", "duration": "5-10 mins", "benefits": "Prepares for labor, reduces anxiety", "gif": "https://media.giphy.com/media/l0HlwTQ5okbB5a00M/giphy.gif"}
        ]
    }
}"""

replacement_exer_end = """            {"name": "Kegel Exercises", "duration": "5-10 mins", "benefits": "Prepares for delivery and recovery"},
            {"name": "Breathing Exercises", "duration": "5-10 mins", "benefits": "Prepares for labor, reduces anxiety"}
        ],
        "Fourth Trimester": [
            {"name": "Walking", "duration": "15-20 mins", "benefits": "Gentle cardio, fresh air for mood"},
            {"name": "Kegel Exercises", "duration": "5-10 mins", "benefits": "Pelvic floor recovery"},
            {"name": "Deep Belly Breathing", "duration": "5-10 mins", "benefits": "Core reconnection"},
            {"name": "Gentle Stretching", "duration": "10-15 mins", "benefits": "Relieves nursing posture aches"},
            {"name": "Pelvic Tilts", "duration": "5 mins", "benefits": "Gentle core awakening"}
        ]
    }
}"""
content = content.replace(target_exer_end, replacement_exer_end)

# Ensure no leftovers of image/gif in the file (if some were missed in the target_exer_end block due to being stripped already?)
content = re.sub(r',? ?"image": "[^"]+"', '', content)
content = re.sub(r',? ?"gif": "[^"]+"', '', content)

# 4. Update calculate_trimester logic
target_calc = """        if weeks_pregnant < 14:
            trimester = "First Trimester"
        elif weeks_pregnant < 28:
            trimester = "Second Trimester"
        else:
            trimester = "Third Trimester\""""

replacement_calc = """        if weeks_pregnant < 14:
            trimester = "First Trimester"
        elif weeks_pregnant < 28:
            trimester = "Second Trimester"
        elif weeks_pregnant < 40:
            trimester = "Third Trimester"
        else:
            trimester = "Fourth Trimester\""""
content = content.replace(target_calc, replacement_calc)

# 5. Update chatbot prompt
target_prompt = '''        # Craft a safe, scoped prompt for pregnancy advice
        safety_prompt = f"""You are 'MommyCare Assistant', a helpful, empathetic, and knowledgeable AI companion for pregnant mothers.
        
Context: The mother is currently in her: {trimester}.
Mother's Question: "{question}"

Instructions:
1. Provide a direct, compassionate, and easy-to-understand answer.
2. If the question is about food/diet safety, state clearly if it's generally safe, should be eaten in moderation, or avoided completely based on ACOG/medical standards.
3. If the question is medical or symptom-related, provide general educational information but DO NOT diagnose.
4. Keep the response to 2-3 short paragraphs max to be readable in a chat window.
5. ALWAYS conclude by reminding the mother to confirm with her own healthcare provider (e.g., "Always double-check with your doctor!").
"""'''

replacement_prompt = '''        # Craft a safe, scoped prompt for pregnancy and postpartum advice
        safety_prompt = f"""You are 'MommyCare Assistant', a helpful, empathetic, and knowledgeable AI companion for mothers both during pregnancy and in the postpartum (Fourth Trimester) phase.
        
Context: The mother is currently in her: {trimester}.
Mother's Question: "{question}"

Instructions:
1. Provide a direct, compassionate, and easy-to-understand answer.
2. If the question is about food/diet safety, state clearly if it's generally safe, should be eaten in moderation, or avoided completely based on ACOG/medical standards.
3. If the question is medical, symptom-related, or about newborn care, provide general educational information but DO NOT diagnose.
4. Keep the response to 2-3 short paragraphs max to be readable in a chat window.
5. ALWAYS conclude by reminding the mother to confirm with her own healthcare provider or pediatrician (e.g., "Always double-check with your doctor or pediatrician!").
"""'''
content = content.replace(target_prompt, replacement_prompt)

with open(app_file, 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated app.py")


# UPDATE INDEX.HTML
with open(html_file, 'r', encoding='utf-8') as f:
    html = f.read()

t1 = """                <select id="trimesterSelect" class="form-input">
                    <option value="First Trimester">First Trimester</option>
                    <option value="Second Trimester">Second Trimester</option>
                    <option value="Third Trimester">Third Trimester</option>
                </select>"""
r1 = """                <select id="trimesterSelect" class="form-input">
                    <option value="First Trimester">First Trimester</option>
                    <option value="Second Trimester">Second Trimester</option>
                    <option value="Third Trimester">Third Trimester</option>
                    <option value="Fourth Trimester">Fourth Trimester (Postpartum)</option>
                </select>"""
html = html.replace(t1, r1)

t2 = """                <select id="exerciseTrimesterSelect" class="form-input">
                    <option value="First Trimester">First Trimester</option>
                    <option value="Second Trimester">Second Trimester</option>
                    <option value="Third Trimester">Third Trimester</option>
                </select>"""
r2 = """                <select id="exerciseTrimesterSelect" class="form-input">
                    <option value="First Trimester">First Trimester</option>
                    <option value="Second Trimester">Second Trimester</option>
                    <option value="Third Trimester">Third Trimester</option>
                    <option value="Fourth Trimester">Fourth Trimester (Postpartum)</option>
                </select>"""
html = html.replace(t2, r2)

t_img = """                            if (food.image) {
                                html += `<img src="${food.image}" alt="${food.name}" style="width: 50px; height: 50px; border-radius: 50%; object-fit: cover;">`;
                            }"""
r_img = """                            // Image rendering removed"""
html = html.replace(t_img, r_img)

t_gif = """                            if (exercise.gif) {
                                html += `<img src="${exercise.gif}" alt="${exercise.name}" style="width: 100%; height: 200px; object-fit: cover; border-radius: 10px; margin-bottom: 15px;">`;
                            }"""
r_gif = """                            // GIF rendering removed"""
html = html.replace(t_gif, r_gif)

with open(html_file, 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated index.html")
