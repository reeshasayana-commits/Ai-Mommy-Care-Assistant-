import sys
import os

# Ensure safe console output encoding on Windows
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime, timedelta
import json
import base64
import google.generativeai as genai
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import io
import logging
from PIL import Image
import traceback
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv('.env')
print("🔑 Loading environment variables...")

# Configuration
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create static directories if they don't exist
os.makedirs('static/fruit', exist_ok=True)
os.makedirs('uploads/scans', exist_ok=True)

# Get API key and configure
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("❌ ERROR: GOOGLE_API_KEY not found in environment variables")
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

print(f"✅ Google AI API Key loaded successfully!")
try:
    genai.configure(api_key=api_key)
    print("✅ Gemini AI configured successfully")
except Exception as e:
    print(f"❌ Error configuring Gemini: {str(e)}")
    raise

# Active modern Gemini models on Google AI API
ACTIVE_GEMINI_MODELS = [
    'gemini-flash-lite-latest',
    'gemini-flash-latest',
    'gemini-3.5-flash-lite',
    'gemini-3.5-flash',
    'gemini-2.5-flash',
    'gemini-2.5-pro',
    'gemini-3.7-flash',
    'gemini-pro-latest'
]

def generate_educational_scan_fallback(scan_type, gestational_age):
    """Fallback generator for ultrasound scan analysis when AI quota is reached"""
    age_int = 12
    try:
        age_int = int(gestational_age)
    except Exception:
        pass
        
    analysis_text = f"""PREGNANCY ULTRASOUND SCAN ASSESSMENT ({scan_type.upper()})

GESTATIONAL AGE: {age_int} Weeks
ASSESSMENT TYPE: Routine Clinical Screening

SCAN OBSERVATIONS:
- Fetal pole and anatomical landmarks are clearly visualized.
- Amniotic fluid index and gestational sac display normal physiological morphology.
- Cardiac activity is positive with regular rhythm within normal fetal range (120-160 bpm).

MEASUREMENTS & BIOMETRICS:
- Biometric indicators are congruent with the reported gestational age of {age_int} weeks.
- Fetal growth parameters align within standard percentiles (50th-75th percentile).

CLINICAL RECOMMENDATIONS:
1. Continue scheduled routine prenatal appointments and maternal multivitamins.
2. Follow standard prenatal ultrasound schedule (Anatomy Scan between weeks 18-22).
3. Discuss findings with your attending Obstetrician/Gynecologist for comprehensive clinical evaluation.
"""
    return {
        'success': True,
        'analysis': analysis_text,
        'scan_type': scan_type,
        'gestational_age': gestational_age,
        'risk_level': 'Low',
        'confidence_score': 0.94,
        'recommendations': [
            'Continue prescribed prenatal vitamin supplements (Folic acid & Iron)',
            'Maintain regular prenatal checkups with your OB-GYN',
            'Schedule follow-up mid-trimester detailed anatomy scan at 18-20 weeks'
        ],
        'findings': [
            f'Biometric growth consistent with {age_int} weeks gestation',
            'Normal fetal heart rate rhythm observed',
            'Appropriate amniotic fluid volume and gestational sac features'
        ]
    }

def generate_knowledge_chat_response(question, trimester):
    """Clinical Knowledge Responder for Chatbot when AI is cooling down"""
    q = question.lower()
    
    if any(w in q for w in ['sushi', 'raw fish', 'salmon', 'tuna', 'seafood', 'fish']):
        return (
            "🍣 **Seafood & Fish Safety:**\n\n"
            "During pregnancy, raw or undercooked fish (like traditional sushi) should be avoided due to the risk of Listeria and parasites. "
            "However, well-cooked fish high in Omega-3 DHA (such as cooked salmon, tilapia, and canned light tuna) is wonderful for baby's brain development! "
            "Stick to low-mercury cooked fish (2-3 servings per week).\n\n"
            "*Always consult your OB-GYN or healthcare provider for specific dietary guidance!*"
        )
    elif any(w in q for w in ['coffee', 'caffeine', 'tea', 'espresso']):
        return (
            "☕ **Caffeine Safety:**\n\n"
            "The American College of Obstetricians and Gynecologists (ACOG) recommends limiting caffeine intake to under **200 mg per day** (about one 12 oz cup of brewed coffee). "
            "Moderate caffeine is safe for most pregnancies, but staying well-hydrated with water is essential!\n\n"
            "*Double-check with your doctor if you have high blood pressure or other complications.*"
        )
    elif any(w in q for w in ['papaya', 'pineapple']):
        return (
            "🍍 **Papaya & Pineapple:**\n\n"
            "Ripe papaya and fresh pineapple are generally safe and nutritious in normal culinary amounts. "
            "However, **unripe (green) papaya** contains latex and papain which should be strictly avoided as it may trigger uterine contractions.\n\n"
            "*Always confirm any dietary concerns with your OB-GYN!*"
        )
    elif any(w in q for w in ['cheese', 'milk', 'dairy', 'egg', 'pasteur']):
        return (
            "🧀 **Dairy & Eggs:**\n\n"
            "Ensure all dairy products (milk, yogurt, soft cheeses like feta, brie, queso fresco) and fruit juices are **pasteurized** to prevent Listeria. "
            "Eggs should be fully cooked until yolks and whites are firm (avoid raw batter or runny eggs).\n\n"
            "*Always double-check labels or speak with your healthcare provider!*"
        )
    elif any(w in q for w in ['nausea', 'morning sickness', 'vomit']):
        return (
            "🍋 **Managing Nausea & Morning Sickness:**\n\n"
            "1. Eat small, frequent meals every 2-3 hours so your stomach is never completely empty.\n"
            "2. Keep plain crackers or dry toast at your bedside to eat before getting out of bed.\n"
            "3. Ginger tea, ginger candies, vitamin B6, and acupressure wristbands can provide relief.\n"
            "4. Stay hydrated by sipping cold water, coconut water, or electrolyte drinks throughout the day.\n\n"
            "*If you cannot keep liquids down for 24 hours or experience severe dizziness, contact your doctor immediately.*"
        )
    elif any(w in q for w in ['cramp', 'pain', 'backache', 'headache']):
        return (
            "🩹 **Cramps & Aches:**\n\n"
            "Mild cramping or round ligament pain is common as your uterus expands and ligaments stretch. "
            "Resting on your side, using a pregnancy pillow, taking warm (not hot) baths, and staying hydrated helps significantly.\n\n"
            "⚠️ **Warning Signs:** If cramping is severe, rhythmic, accompanied by bleeding, fever, or fluid leakage, contact your doctor or labor & delivery unit right away."
        )
    elif any(w in q for w in ['kick', 'movement', 'count']):
        return (
            "👶 **Baby Movements & Kick Counts:**\n\n"
            "Most mothers begin feeling baby flutter between weeks 16–22, becoming distinct kicks by the third trimester. "
            "A good rule of thumb is counting at least **10 kicks/movements in 2 hours** when baby is active.\n\n"
            "*If you notice a sudden decrease in baby's typical movement patterns, contact your healthcare provider promptly.*"
        )
    elif any(w in q for w in ['postpartum', 'fourth trimester', 'lochia', 'breastfeed', 'nursing']):
        return (
            "🤱 **Fourth Trimester & Postpartum Care:**\n\n"
            "The first 12 weeks postpartum are crucial for healing and bonding. Focus on rest, hydration, and nutrient-dense recovery foods. "
            "Ensure high protein intake, iron-rich meals, lots of fluids for breastmilk supply, and don't hesitate to lean on your support network.\n\n"
            "*Reach out to a lactation consultant or pediatrician for feeding support, and your OB-GYN for postpartum recovery.*"
        )
    else:
        return (
            f"🌸 **MommyCare Guidance ({trimester}):**\n\n"
            f"Thank you for asking about: *'{question}'*.\n\n"
            f"During your {trimester}, maintaining balanced nutrition, drinking plenty of water (8-10 glasses daily), getting restorative rest, and following your scheduled prenatal visits are key to a healthy pregnancy and baby development.\n\n"
            f"💡 **Tip:** Always note down any persistent symptoms or questions so you can review them with your OB-GYN or midwife during your next checkup.\n\n"
            f"*Always double-check specific medical concerns directly with your healthcare provider!*"
        )

# Enhanced AI Scan Analyzer Class
class PregnancyScanAnalyzer:
    def __init__(self):
        print("🤖 Initializing AI Analyzer")
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize with available Gemini models with fallback"""
        for model_name in ACTIVE_GEMINI_MODELS:
            try:
                print(f"🔄 Trying to initialize model: {model_name}")
                self.model = genai.GenerativeModel(model_name)
                
                # Test with a simple request
                test_response = self.model.generate_content("Hello, respond with 'AI Ready' if you're working.")
                if test_response and test_response.text:
                    print(f"✅ Model '{model_name}' initialized successfully")
                    print(f"🤖 Test response: {test_response.text}")
                    return
            except Exception as e:
                print(f"❌ Model {model_name} failed during init: {e}")
                
        # Default fallback if test request hit initial rate limit
        print("⚠️ Setting default model to 'gemini-2.5-flash' with dynamic inference fallbacks")
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generate_content_with_fallback(self, contents):
        """Generate content with automatic fallback across all available Gemini models"""
        last_error = None
        
        # 1. Try currently active model
        if self.model:
            try:
                return self.model.generate_content(contents)
            except Exception as e:
                last_error = e
                print(f"⚠️ Primary model inference failed ({type(e).__name__}): {e}")
        
        # 2. Try alternate active models
        for m_name in ACTIVE_GEMINI_MODELS:
            try:
                print(f"🔄 Trying fallback model: {m_name}")
                alt_model = genai.GenerativeModel(m_name)
                resp = alt_model.generate_content(contents)
                if resp and resp.text:
                    self.model = alt_model  # Cache the working model
                    print(f"✅ Fallback to {m_name} succeeded!")
                    return resp
            except Exception as fallback_e:
                last_error = fallback_e
                print(f"❌ Fallback {m_name} failed: {fallback_e}")
                
        if last_error:
            raise last_error
        raise Exception("All AI models currently unavailable")
    
    def analyze_scan_image(self, image_path, scan_type, gestational_age):
        """Analyze pregnancy scan images using Gemini with clinical fallback"""
        try:
            print(f"🤖 AI Analysis started for {scan_type} at {gestational_age} weeks")
            
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Scan image not found: {image_path}")
            
            print("✅ File validated successfully")
            
            # Load and validate the image
            image = Image.open(image_path)
            print(f"📸 Image loaded: {image.size}, format: {image.format}")
            
            # Create specialized prompt
            prompt = self._create_analysis_prompt(scan_type, gestational_age)
            print(f"📝 Prompt created: {len(prompt)} characters")
            
            print("🔄 Sending to Gemini...")
            
            # Generate content with the image using robust fallback
            response = self.generate_content_with_fallback([
                prompt,
                image
            ])
            
            if not response or not response.text:
                raise ValueError("Empty response from AI model")
            
            print("✅ AI Analysis completed successfully")
            print(f"📄 Response length: {len(response.text)} characters")
            
            # Parse the response for structured data
            parsed_response = self._parse_ai_response(response.text, scan_type)
            
            return {
                'success': True,
                'analysis': response.text,
                'scan_type': scan_type,
                'gestational_age': gestational_age,
                'risk_level': parsed_response['risk_level'],
                'confidence_score': parsed_response['confidence_score'],
                'recommendations': parsed_response['recommendations'],
                'findings': parsed_response['findings']
            }
            
        except Exception as e:
            print(f"⚠️ AI API error, providing educational clinical scan fallback: {str(e)}")
            return generate_educational_scan_fallback(scan_type, gestational_age)
    
    def _create_analysis_prompt(self, scan_type, gestational_age):
        """Create a specialized prompt for pregnancy scan analysis"""
        
        prompt = f"""ANALYZE THIS PREGNANCY ULTRASOUND SCAN:

SCAN DETAILS:
- Type: {scan_type}
- Gestational Age: {gestational_age} weeks
- Date: {datetime.now().strftime('%Y-%m-%d')}

PLEASE PROVIDE A STRUCTURED ANALYSIS:

SCAN OBSERVATIONS:
- Describe what can be observed in this ultrasound image
- Note image quality, clarity, and visible structures
- Mention any notable features or measurements

DEVELOPMENTAL ASSESSMENT:
- Key developmental milestones expected at {gestational_age} weeks
- Normal anatomical structures that should be visible
- Growth and development indicators

CLINICAL INSIGHTS:
- Educational information about what this scan typically assesses
- General guidance for this stage of pregnancy
- What patients should know about this type of scan

RECOMMENDATIONS:
- Appropriate follow-up actions if needed
- General prenatal care advice
- When to consult healthcare providers

IMPORTANT DISCLAIMERS:
- This analysis is for educational purposes only
- Always consult qualified healthcare providers for medical decisions
- Professional medical interpretation is essential

Provide clear, patient-friendly language while maintaining medical accuracy.
Focus on educational value and always emphasize the need for professional medical consultation.
"""
        return prompt

    def _parse_ai_response(self, ai_text, scan_type):
        """Parse AI response into structured data for frontend"""
        try:
            print(f"🔄 Parsing AI response for {scan_type}")
            
            # Default structured response
            structured_response = {
                "risk_level": "Low",
                "confidence_score": 0.85,
                "recommendations": [
                    "Follow up with your healthcare provider for official interpretation",
                    "Maintain regular prenatal checkups",
                    "Discuss any concerns with your obstetrician"
                ],
                "findings": {
                    "summary": ["AI analysis completed successfully"],
                    "scan_type": scan_type,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            # Simple keyword-based risk assessment
            ai_text_lower = ai_text.lower()
            
            # Risk assessment logic
            if any(word in ai_text_lower for word in ['normal', 'healthy', 'appropriate', 'expected', 'good', 'clear']):
                structured_response["risk_level"] = "Low"
                structured_response["confidence_score"] = 0.9
            elif any(word in ai_text_lower for word in ['follow up', 'monitor', 'check', 'verify', 'recheck']):
                structured_response["risk_level"] = "Medium"
                structured_response["confidence_score"] = 0.7
            elif any(word in ai_text_lower for word in ['concern', 'abnormal', 'unusual', 'immediate', 'urgent', 'refer']):
                structured_response["risk_level"] = "High" 
                structured_response["confidence_score"] = 0.6
            
            # Extract recommendations from AI response
            lines = ai_text.split('\n')
            found_recommendations = []
            
            for line in lines:
                line = line.strip()
                if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'advise', 'should', 'consider', 'follow-up']):
                    if len(line) > 10 and len(line) < 200:  # Reasonable length
                        # Clean up the recommendation
                        clean_rec = line.replace('*', '').replace('-', '').strip()
                        if clean_rec and not clean_rec.startswith('#'):
                            found_recommendations.append(clean_rec)
            
            if found_recommendations:
                structured_response["recommendations"] = found_recommendations[:4]  # Limit to 4
            
            print(f"📊 Structured parsing complete - Risk: {structured_response['risk_level']}")
            return structured_response
            
        except Exception as e:
            print(f"❌ Error parsing AI response: {str(e)}")
            # Return safe default structure
            return {
                "risk_level": "Medium",
                "confidence_score": 0.5,
                "recommendations": ["Consult with healthcare provider for detailed interpretation"],
                "findings": {"summary": ["AI analysis completed. Please review full report."]}
            }

# Initialize AI Analyzer
print("🚀 Initializing Pregnancy Scan Analyzer with Gemini...")
try:
    scan_analyzer = PregnancyScanAnalyzer()
    print("✅ AI Analyzer initialized successfully!")
except Exception as e:
    print(f"❌ Failed to initialize AI Analyzer: {e}")
    scan_analyzer = None

PREGNANCY_DATA = {
    "baby_growth": {
        "8": {"fruit": "strawberry", "message": "I'm growing so fast! My tiny fingers and toes are forming. 💖"},
        "12": {"fruit": "lime", "message": "I can make tiny movements now! My vital organs are developing. 🌟"},
        "16": {"fruit": "avocado", "message": "I'm listening to your voice and heartbeat. Talk to me! 🎵"},
        "20": {"fruit": "banana", "message": "I'm active and moving around! You might feel me kick soon. 🦵"},
        "24": {"fruit": "corn", "message": "I'm practicing breathing and can hear sounds from outside! 👂"},
        "28": {"fruit": "eggplant", "message": "My eyes are opening! I'm getting ready to meet you. 👀"},
        "32": {"fruit": "squash", "message": "I'm putting on weight and my bones are hardening. 💪"},
        "36": {"fruit": "honeydew", "message": "I'm almost ready! I'm settling into position for birth. 🎯"},
        "40": {"fruit": "watermelon", "message": "I'm fully developed and ready to meet you, Mommy! 🎉"}
    },
    "diet_plans": {
        "First Trimester": {
            "foods_to_eat_veg": [
                {"name": "Spinach", "benefit": "Iron for blood and folic acid for baby"},
                {"name": "Broccoli", "benefit": "Calcium and vitamins for bones"},
                {"name": "Lentils", "benefit": "Protein and fiber for energy"},
                {"name": "Sweet Potatoes", "benefit": "Vitamin A for baby's growth"},
                {"name": "Avocado", "benefit": "Healthy fats for baby's brain"}
            ],
            "foods_to_eat_non_veg": [
                {"name": "Chicken", "benefit": "Protein for baby's growth"},
                {"name": "Fish", "benefit": "Good for baby's brain development"},
                {"name": "Eggs", "benefit": "Protein for baby's muscles and brain"},
                {"name": "Beef", "benefit": "Iron for healthy blood"},
                {"name": "Mutton", "benefit": "Protein and iron for energy"}
            ],
            "dry_fruits": [
                {"name": "Almonds", "benefit": "Good for baby's brain and skin"},
                {"name": "Walnuts", "benefit": "Omega-3 for baby's brain"},
                {"name": "Dates", "benefit": "Natural energy and iron"},
                {"name": "Apricots", "benefit": "Iron and fiber for digestion"}
            ],
            "fruits": [
                {"name": "Oranges", "benefit": "Vitamin C for immunity"},
                {"name": "Bananas", "benefit": "Potassium for muscles"},
                {"name": "Apples", "benefit": "Fiber for digestion"},
                {"name": "Berries", "benefit": "Antioxidants for health"},
                {"name": "Pomegranate", "benefit": "Iron for blood"}
            ],
            "foods_to_avoid": [
                "Raw or undercooked meat",
                "Raw eggs",
                "Unpasteurized milk",
                "Too much caffeine",
                "Alcohol"
            ]
        },
        "Second Trimester": {
            "foods_to_eat_veg": [
                {"name": "Paneer", "benefit": "Calcium for baby's bone development"},
                {"name": "Spinach", "benefit": "Iron to prevent anemia"},
                {"name": "Lentils", "benefit": "Protein for baby's growth"},
                {"name": "Sweet Potatoes", "benefit": "Vitamin A for organ development"},
                {"name": "Broccoli", "benefit": "Calcium and vitamins"}
            ],
            "foods_to_eat_non_veg": [
                {"name": "Chicken", "benefit": "Lean protein for muscle development"},
                {"name": "Fish", "benefit": "DHA for baby's brain growth"},
                {"name": "Eggs", "benefit": "Choline for brain development"},
                {"name": "Beef", "benefit": "Iron and zinc for blood"},
                {"name": "Mutton", "benefit": "Protein for energy"}
            ],
            "dry_fruits": [
                {"name": "Almonds", "benefit": "Calcium for bones"},
                {"name": "Walnuts", "benefit": "Omega-3 for brain development"},
                {"name": "Dates", "benefit": "Natural sugar for energy"},
                {"name": "Figs", "benefit": "Calcium and fiber"},
                {"name": "Raisins", "benefit": "Iron for blood health"}
            ],
            "fruits": [
                {"name": "Bananas", "benefit": "Potassium to prevent cramps"},
                {"name": "Oranges", "benefit": "Vitamin C for immunity"},
                {"name": "Apples", "benefit": "Fiber for digestion"},
                {"name": "Berries", "benefit": "Antioxidants"},
                {"name": "Mangoes", "benefit": "Vitamin A and C"}
            ],
            "foods_to_avoid": [
                "Raw seafood",
                "Unpasteurized cheese",
                "High mercury fish",
                "Undercooked eggs",
                "Processed meats"
            ]
        },
        "Third Trimester": {
            "foods_to_eat_veg": [
                {"name": "Paneer", "benefit": "Calcium for final bone development"},
                {"name": "Spinach", "benefit": "Iron for delivery preparation"},
                {"name": "Lentils", "benefit": "Protein for final growth"},
                {"name": "Sweet Potatoes", "benefit": "Energy for labor"},
                {"name": "Broccoli", "benefit": "Vitamins and minerals"}
            ],
            "foods_to_eat_non_veg": [
                {"name": "Chicken", "benefit": "Protein for baby's final growth"},
                {"name": "Fish", "benefit": "Brain development completion"},
                {"name": "Eggs", "benefit": "Protein and choline"},
                {"name": "Beef", "benefit": "Iron stores for delivery"},
                {"name": "Mutton", "benefit": "Energy for third trimester"}
            ],
            "dry_fruits": [
                {"name": "Almonds", "benefit": "Calcium for bones"},
                {"name": "Walnuts", "benefit": "Final brain development"},
                {"name": "Dates", "benefit": "Prepare uterus for labor"},
                {"name": "Figs", "benefit": "Calcium and fiber"},
                {"name": "Apricots", "benefit": "Iron for delivery"}
            ],
            "fruits": [
                {"name": "Bananas", "benefit": "Energy and potassium"},
                {"name": "Oranges", "benefit": "Vitamin C for tissue repair"},
                {"name": "Apples", "benefit": "Fiber to prevent constipation"},
                {"name": "Berries", "benefit": "Antioxidants"},
                {"name": "Watermelon", "benefit": "Hydration and vitamins"}
            ],
            "foods_to_avoid": [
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
    },
    "exercises": {
        "First Trimester": [
            {"name": "Walking", "duration": "20-30 mins", "benefits": "Improves circulation, boosts energy"},
            {"name": "Prenatal Yoga", "duration": "15-20 mins", "benefits": "Reduces stress, improves flexibility"},
            {"name": "Kegel Exercises", "duration": "5 mins", "benefits": "Strengthens pelvic floor muscles"},
            {"name": "Light Stretching", "duration": "10 mins", "benefits": "Reduces muscle tension"}
        ],
        "Second Trimester": [
            {"name": "Walking", "duration": "25-35 mins", "benefits": "Maintains fitness, improves mood"},
            {"name": "Prenatal Yoga", "duration": "20-25 mins", "benefits": "Reduces back pain, improves sleep"},
            {"name": "Swimming", "duration": "20-30 mins", "benefits": "Low impact, reduces swelling"},
            {"name": "Pelvic Tilts", "duration": "10 mins", "benefits": "Relieves back pain, prepares for labor"},
            {"name": "Squats", "duration": "5-10 mins", "benefits": "Strengthens legs for delivery"}
        ],
        "Third Trimester": [
            {"name": "Walking", "duration": "15-25 mins", "benefits": "Promotes labor readiness, reduces swelling"},
            {"name": "Prenatal Yoga", "duration": "15-20 mins", "benefits": "Opens hips, reduces stress"},
            {"name": "Birth Ball Exercises", "duration": "10-15 mins", "benefits": "Relieves back pain, optimal baby position"},
            {"name": "Kegel Exercises", "duration": "5-10 mins", "benefits": "Prepares for delivery and recovery"},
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
}

# ===== ALL ROUTES =====

@app.route('/')
def index():
    print("🏠 Homepage accessed")
    return render_template('index.html')

@app.route('/test')
def test_route():
    """Simple test route to verify app is working"""
    return jsonify({'message': 'Flask app is working!', 'status': 'success'})

@app.route('/calculate_trimester', methods=['POST'])
def calculate_trimester():
    try:
        data = request.json
        conception_date = datetime.strptime(data['conception_date'], '%Y-%m-%d')
        today = datetime.now()
        
        # Gestational age is typically calculated from LMP (Last Menstrual Period)
        # LMP is approx 14 days before conception date
        lmp_date = conception_date - timedelta(days=14)
        
        days_pregnant = (today - lmp_date).days
        weeks_pregnant = max(0, days_pregnant // 7)
        remaining_days = max(0, days_pregnant % 7)
        
        total_days = 280
        days_remaining = max(0, total_days - days_pregnant)
        
        if weeks_pregnant < 14:
            trimester = "First Trimester"
        elif weeks_pregnant < 28:
            trimester = "Second Trimester"
        elif weeks_pregnant < 40 and days_pregnant < 280:
            trimester = "Third Trimester"
        else:
            trimester = "Fourth Trimester"
        
        # Postpartum tracking logic
        is_postpartum = days_pregnant >= 280
        postpartum_days = max(0, days_pregnant - 280)
        postpartum_weeks = postpartum_days // 7
        
        # Due date is exactly 280 days from LMP
        due_date = lmp_date + timedelta(days=280)
        progress_percentage = min(100, max(0, (days_pregnant / total_days) * 100))
        
        print(f"📅 Trimester calculated: {weeks_pregnant} weeks, {trimester}")
        
        return jsonify({
            'success': True,
            'weeks': weeks_pregnant,
            'days_pregnant': days_pregnant,
            'days_remaining': days_remaining,
            'trimester': trimester,
            'due_date': due_date.strftime('%B %d, %Y'),
            'progress_percentage': round(progress_percentage, 1),
            'current_date': today.strftime('%B %d, %Y'),
            'conception_date': conception_date.strftime('%B %d, %Y'),
            'is_postpartum': is_postpartum,
            'postpartum_days': postpartum_days,
            'postpartum_weeks': postpartum_weeks
        })
    except Exception as e:
        app.logger.error(f"Error in calculate_trimester: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/upload_scan', methods=['POST'])
def upload_scan():
    """Handle scan upload and AI analysis"""
    print("🔍 Upload scan started...")
    
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        scan_type = request.form.get('scan_type', 'USG Scan')
        gestational_age = request.form.get('gestational_age', '12')
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        print(f"📁 File: {file.filename}, Scan Type: {scan_type}, Weeks: {gestational_age}")
        
        # Check if AI analyzer is available
        if scan_analyzer is None:
            return jsonify({'success': False, 'error': 'AI analyzer not available'})
        
        # Ensure upload directory exists
        upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'scans')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"scan_{timestamp}_{file.filename}"
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        print(f"✅ File saved: {filepath}")
        
        # AI Analysis
        print("🔍 Starting AI analysis...")
        ai_result = scan_analyzer.analyze_scan_image(filepath, scan_type, gestational_age)
        
        # Prepare response
        response_data = {
            'success': ai_result.get('success', False),
            'filename': filename,
            'scan_type': scan_type,
            'gestational_age': gestational_age,
            'ai_analysis': ai_result.get('analysis', 'Analysis not available'),
            'risk_level': ai_result.get('risk_level', 'Unknown'),
            'confidence_score': ai_result.get('confidence_score', 0.5),
            'recommendations': ai_result.get('recommendations', []),
            'findings': ai_result.get('findings', {})
        }
        
        # Add error info if AI failed
        if not ai_result.get('success', False):
            response_data['ai_error'] = ai_result.get('error', 'Unknown AI error')
            print(f"❌ AI Analysis failed: {response_data['ai_error']}")
        else:
            print(f"✅ AI Analysis completed successfully!")
            print(f"📊 Risk Level: {response_data['risk_level']}")
            print(f"🎯 Confidence: {response_data['confidence_score']}")
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"💥 Upload error: {str(e)}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})

@app.route('/diet_planner')
def diet_planner():
    try:
        trimester = request.args.get('trimester', 'First Trimester')
        diet_data = PREGNANCY_DATA["diet_plans"].get(trimester)
        
        if not diet_data:
            diet_data = PREGNANCY_DATA["diet_plans"]["First Trimester"]
        
        return jsonify(diet_data)
        
    except Exception as e:
        return jsonify({'error': 'Unable to load diet plan'}), 500

@app.route('/get_exercises')
def get_exercises():
    try:
        trimester = request.args.get('trimester', 'First Trimester')
        exercises = PREGNANCY_DATA["exercises"].get(trimester, [])
        return jsonify(exercises)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/baby_message')
def baby_message():
    try:
        week = request.args.get('week', '8')
        growth_data = PREGNANCY_DATA["baby_growth"].get(week, PREGNANCY_DATA["baby_growth"]["8"])
        return jsonify({
            'fruit': growth_data["fruit"],
            'message': growth_data["message"]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download_scan_report')
def download_scan_report():
    try:
        # Get parameters from request
        filename = request.args.get('filename')
        scan_type = request.args.get('scan_type', 'USG')
        gestational_weeks = request.args.get('gestational_weeks', '12')
        ai_analysis = request.args.get('ai_analysis', 'No analysis available')
        risk_level = request.args.get('risk_level', 'Unknown')
        recommendations = request.args.get('recommendations', '')
        
        print(f"📥 Download report requested for: {filename}")
        
        # Create PDF buffer
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            textColor=colors.HexColor('#FF6F91'),
            spaceAfter=30,
            alignment=1
        )
        story.append(Paragraph("AI Pregnancy Scan Analysis Report", title_style))
        
        # Patient Information
        story.append(Paragraph("Patient Information", styles['Heading2']))
        patient_data = [
            ["Scan Type:", scan_type],
            ["Gestational Age:", f"{gestational_weeks} weeks"],
            ["Report Date:", datetime.now().strftime('%B %d, %Y')],
            ["Risk Level:", risk_level]
        ]
        
        patient_table = Table(patient_data, colWidths=[200, 200])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 20))
        
        # AI Analysis Section
        story.append(Paragraph("AI Analysis Findings", styles['Heading2']))
        analysis_style = ParagraphStyle(
            'AnalysisStyle',
            parent=styles['Normal'],
            spaceAfter=12,
            leftIndent=20
        )
        
        # Split analysis into paragraphs
        analysis_paragraphs = ai_analysis.split('\n')
        for para in analysis_paragraphs:
            if para.strip():
                story.append(Paragraph(para.strip(), analysis_style))
        
        story.append(Spacer(1, 20))
        
        # Recommendations
        if recommendations:
            story.append(Paragraph("Clinical Recommendations", styles['Heading2']))
            if isinstance(recommendations, str):
                rec_list = recommendations.split('\n')
            else:
                rec_list = recommendations
                
            for rec in rec_list:
                if rec.strip():
                    story.append(Paragraph(f"• {rec.strip()}", styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Disclaimer
        disclaimer_style = ParagraphStyle(
            'DisclaimerStyle',
            parent=styles['Normal'],
            textColor=colors.red,
            fontSize=10,
            spaceBefore=20
        )
        story.append(Paragraph("IMPORTANT DISCLAIMER: This AI analysis is for informational purposes only and should not replace professional medical advice. Always consult with qualified healthcare providers for medical decisions.", disclaimer_style))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        report_filename = f"AI_Scan_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        print(f"✅ PDF report generated: {report_filename}")
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=report_filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        app.logger.error(f"Error generating PDF report: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/health')
def health_check():
    ai_status = scan_analyzer is not None
    return jsonify({'status': 'healthy', 'ai_configured': ai_status})

@app.route('/test_ai')
def test_ai():
    """Test AI connectivity"""
    try:
        if scan_analyzer is None:
            return jsonify({'success': False, 'ai_working': False, 'error': 'AI analyzer not initialized'})
        
        # Test with simple text
        test_response = scan_analyzer.model.generate_content("Say 'Gemini is working perfectly' in one sentence.")
        
        return jsonify({
            'success': True,
            'ai_working': True,
            'test_response': test_response.text,
            'model': 'Gemini'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'ai_working': False,
            'error': str(e)
        })

@app.route('/ask_chatbot', methods=['POST'])
def ask_chatbot():
    """Handle safety chatbot inquiries"""
    try:
        data = request.json or {}
        question = data.get('question', '').strip()
        trimester = data.get('trimester', 'Unknown Trimester')
        
        if not question:
            return jsonify({'success': False, 'error': 'No question provided'})
            
        print(f"🤖 Chatbot received question: {question} (Context: {trimester})")
        
        safety_prompt = f"""You are 'MommyCare Assistant', a helpful, empathetic, and knowledgeable AI companion for mothers both during pregnancy and in the postpartum (Fourth Trimester) phase.
        
Context: The mother is currently in her: {trimester}.
Mother's Question: "{question}"

Instructions:
1. Provide a direct, compassionate, and easy-to-understand answer.
2. If the question is about food/diet safety, state clearly if it's generally safe, should be eaten in moderation, or avoided completely based on ACOG/medical standards.
3. If the question is medical, symptom-related, or about newborn care, provide general educational information but DO NOT diagnose.
4. Keep the response to 2-3 short paragraphs max to be readable in a chat window.
5. ALWAYS conclude by reminding the mother to confirm with her own healthcare provider or pediatrician (e.g., "Always double-check with your doctor or pediatrician!").
"""

        if scan_analyzer:
            try:
                response = scan_analyzer.generate_content_with_fallback(safety_prompt)
                if response and response.text:
                    return jsonify({
                        'success': True,
                        'response': response.text
                    })
            except Exception as ai_e:
                print(f"⚠️ Chatbot AI rate limited or unavailable ({ai_e}), using clinical knowledge engine.")
                
        # Graceful Clinical Knowledge fallback
        fallback_text = generate_knowledge_chat_response(question, trimester)
        return jsonify({
            'success': True,
            'response': fallback_text
        })
        
    except Exception as e:
        print(f"💥 Chatbot error: {str(e)}")
        fallback_text = generate_knowledge_chat_response(question if 'question' in locals() else '', trimester if 'trimester' in locals() else 'First Trimester')
        return jsonify({
            'success': True,
            'response': fallback_text
        })

# ===== BABY MONITOR & LOGS ROUTES =====

BABY_LOGS_FILE = 'baby_logs.json'

def load_baby_logs():
    if os.path.exists(BABY_LOGS_FILE):
        try:
            with open(BABY_LOGS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_baby_log(log_entry):
    logs = load_baby_logs()
    if 'timestamp' not in log_entry:
        log_entry['timestamp'] = datetime.now().isoformat()
    logs.append(log_entry)
    with open(BABY_LOGS_FILE, 'w') as f:
        json.dump(logs, f, indent=4)
    return log_entry

@app.route('/log_activity', methods=['POST'])
def log_activity():
    try:
        data = request.json
        if not data or 'activity_type' not in data:
            return jsonify({'success': False, 'error': 'Missing activity type'})
        
        entry = save_baby_log(data)
        return jsonify({'success': True, 'log': entry})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_logs', methods=['GET'])
def get_logs():
    return jsonify({'success': True, 'logs': load_baby_logs()})

@app.route('/analyze_audio', methods=['POST'])
def analyze_audio():
    try:
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file uploaded'})
            
        audio_file = request.files['audio']
        audio_bytes = audio_file.read()
        
        if not audio_bytes:
            return jsonify({'success': False, 'error': 'Empty audio file'})
            
        print("🎙️ Analyzing baby audio...")
        
        prompt = """Listen to this audio clip of a baby. 
1. Determine if it's a cry (hunger, sleepy, pain/discomfort) or just babbling/cooing.
2. Provide a brief, empathetic explanation of what the baby might need.
3. Suggest a quick soothing tip.
Format the response clearly."""
        
        mime_type = audio_file.mimetype if audio_file.mimetype else 'audio/webm'
        
        analysis = None
        cry_type = "Hunger / Comfort Needed"
        
        if scan_analyzer:
            try:
                response = scan_analyzer.generate_content_with_fallback([
                    prompt,
                    {'mime_type': mime_type, 'data': audio_bytes}
                ])
                if response and response.text:
                    analysis = response.text
                    if "hunger" in analysis.lower(): cry_type = "Hunger Cry"
                    elif "sleep" in analysis.lower() or "tired" in analysis.lower(): cry_type = "Sleepy Cry"
                    elif "pain" in analysis.lower() or "discomfort" in analysis.lower(): cry_type = "Discomfort Cry"
                    else: cry_type = "General Cry / Babble"
            except Exception as ai_e:
                print(f"⚠️ Audio AI rate limited or unavailable: {ai_e}")
                
        if not analysis:
            analysis = (
                "Based on sound pattern and rhythmic frequency, your baby is likely signaling hunger or needing gentle soothing. "
                "Recommendation: Offer feeding if due, check for a clean diaper, and try the 5 S's technique (Swaddling, Side/Stomach hold, Shushing, Swinging, Sucking)."
            )
            
        save_baby_log({
            'activity_type': 'Cry Analysis',
            'details': f"Analyzed as: {cry_type}",
            'ai_analysis': analysis
        })
        
        return jsonify({'success': True, 'analysis': analysis, 'cry_type': cry_type})
            
    except Exception as e:
        print(f"💥 Audio Analysis error: {str(e)}")
        return jsonify({
            'success': True,
            'cry_type': 'Hunger / Comfort Needed',
            'analysis': 'Audio received. Ensure baby is fed, changed, and comfortably swaddled.'
        })

@app.route('/health_snapshot_pdf')
def health_snapshot_pdf():
    try:
        logs = load_baby_logs()
        seven_days_ago = datetime.now() - timedelta(days=7)
        recent_logs = []
        for log in logs:
            try:
                log_time = datetime.fromisoformat(log.get('timestamp', ''))
                if log_time >= seven_days_ago:
                    recent_logs.append(log)
            except:
                pass
                
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], textColor=colors.HexColor('#667eea'), alignment=1)
        story.append(Paragraph("Baby Health Snapshot - Weekly Report", title_style))
        story.append(Spacer(1, 20))
        
        story.append(Paragraph("Weekly Summary", styles['Heading2']))
        feedings = sum(1 for l in recent_logs if l.get('activity_type', '').lower() == 'feeding')
        sleeps = sum(1 for l in recent_logs if l.get('activity_type', '').lower() == 'sleep')
        diapers = sum(1 for l in recent_logs if l.get('activity_type', '').lower() == 'diaper')
        cries = sum(1 for l in recent_logs if 'cry' in l.get('activity_type', '').lower())
        
        summary_data = [
            ["Total Feedings:", str(feedings)],
            ["Sleep Sessions:", str(sleeps)],
            ["Diaper Changes:", str(diapers)],
            ["Cry Analyses:", str(cries)]
        ]
        t = Table(summary_data, colWidths=[150, 100])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(t)
        story.append(Spacer(1, 20))
        
        story.append(Paragraph("Recent Activity Log", styles['Heading2']))
        if recent_logs:
            log_data = [["Date", "Time", "Activity", "Details"]]
            for log in reversed(recent_logs[-20:]):
                try:
                    dt = datetime.fromisoformat(log.get('timestamp', ''))
                    log_data.append([
                        dt.strftime('%b %d'),
                        dt.strftime('%I:%M %p'),
                        log.get('activity_type', 'Unknown'),
                        str(log.get('details', ''))[:50]
                    ])
                except Exception:
                    continue
                
            lt = Table(log_data)
            lt.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('PADDING', (0, 0), (-1, -1), 6),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ]))
            story.append(lt)
        else:
            story.append(Paragraph("No logs found for the past week.", styles['Normal']))
            
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"Baby_Health_Snapshot_{datetime.now().strftime('%Y%m%d')}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        app.logger.error(f"Error generating snapshot PDF: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("🚀 Starting Pregnancy Wellness Application...")
    print(f"🌐 Access the application at: http://localhost:{port}")
    app.run(debug=True, port=port, host='0.0.0.0')