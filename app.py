from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime, timedelta
import json
import os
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
load_dotenv()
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

# Enhanced AI Scan Analyzer Class
class PregnancyScanAnalyzer:
    def __init__(self):  # ✅ FIXED: Changed from _init_ to __init__
        print("🤖 Initializing AI Analyzer")
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize with the exact model you specified"""
        try:
            # Use an available model from the API
            working_model = 'models/gemini-2.5-flash'  # ✅ FIXED: Changed to available model
            print(f"🔄 Initializing with working model: {working_model}")
            self.model = genai.GenerativeModel(working_model)
            
            # Test with a simple request
            test_response = self.model.generate_content("Hello, respond with 'AI Ready' if you're working.")
            if test_response and test_response.text:
                print(f"✅ Model '{working_model}' initialized successfully")
                print(f"🤖 Test response: {test_response.text}")
            else:
                raise ValueError("Test response failed")
                
        except Exception as e:
            print(f"❌ Working model failed: {e}")
            # Fallback to other models
            try:
                print("🔄 Trying fallback: gemini-1.5-flash")
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                test_response = self.model.generate_content("Test")
                if test_response and test_response.text:
                    print("✅ Fallback model 'gemini-1.5-flash' initialized successfully")
                    return
            except Exception as e2:
                print(f"❌ Fallback also failed: {e2}")
            raise Exception("❌ No working Gemini models found.")
    
    def analyze_scan_image(self, image_path, scan_type, gestational_age):
        """Analyze pregnancy scan images using Gemini 2.5 Flash"""
        try:
            print(f"🤖 AI Analysis started for {scan_type} at {gestational_age} weeks")
            
            if self.model is None:
                raise ValueError("AI model not initialized")
            
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Scan image not found: {image_path}")
            
            print("✅ File validated successfully")
            
            # Load and validate the image
            image = Image.open(image_path)
            print(f"📸 Image loaded: {image.size}, format: {image.format}")
            
            # Create specialized prompt for Gemini 2.5 Flash
            prompt = self._create_analysis_prompt(scan_type, gestational_age)
            print(f"📝 Prompt created: {len(prompt)} characters")
            
            print("🔄 Sending to Gemini...")
            
            # Generate content with the image
            response = self.model.generate_content([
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
            print(f"💥 AI Analysis error: {str(e)}")
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e),
                'scan_type': scan_type,
                'gestational_age': gestational_age
            }
    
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
        last_period_date = datetime.strptime(data['conception_date'], '%Y-%m-%d')
        today = datetime.now()
        
        # Calculate from FIXED conception date
        days_pregnant = (today - last_period_date).days
        weeks_pregnant = days_pregnant // 7
        remaining_days = days_pregnant % 7
        
        total_days = 280
        days_remaining = max(0, total_days - days_pregnant)
        
        if weeks_pregnant < 14:
            trimester = "First Trimester"
        elif weeks_pregnant < 28:
            trimester = "Second Trimester"
        else:
            trimester = "Third Trimester"
        
        # Due date is fixed based on conception date
        due_date = last_period_date + timedelta(days=280)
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
            'conception_date': last_period_date.strftime('%B %d, %Y')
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

if __name__ == '__main__':
    print("🚀 Starting Pregnancy Wellness Application...")
    print("🌐 Access the application at: http://localhost:5000")
    app.run(debug=True, port=5000, host='0.0.0.0')