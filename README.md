# ?? MommyCare - AI Pregnancy & Postpartum Care Assistant ??

[![Live Demo](https://img.shields.io/badge/Live_Demo-Render_Deployment-blueviolet?style=for-the-badge&logo=render)](https://ai-mommy-care-assistant.onrender.com)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Google Gemini AI](https://img.shields.io/badge/Google_Gemini-2.5_/_3.7-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

> **An intelligent, empathetic, and full-featured pregnancy wellness companion powered by Google Gemini AI and clinical prenatal knowledge.**

---

## ?? ?? Live Website & Public Access

- ?? **Live Production URL (Render)**: [https://ai-mommy-care-assistant.onrender.com](https://ai-mommy-care-assistant.onrender.com)
- ?? **Alternative Quick Link**: [https://material-displayed-improvements-subscriptions.trycloudflare.com](https://material-displayed-improvements-subscriptions.trycloudflare.com)

---

## ? Key Features

### ?? 1. Smart Gestational & Trimester Tracker
- Automatically calculates conception date, current gestational age in weeks/days, trimester phase (1st, 2nd, 3rd, and **4th Trimester Postpartum**), and countdown to due date.
- Real-time progress bar syncing data across all tabs automatically.

### ?? 2. Baby Growth & Fruit Scale
- Visualizes baby's size week-by-week using adorable fruit comparisons (from poppy seed to watermelon).
- Delivers cute, encouraging developmental milestone messages directly from baby!

### ?? 3. Comprehensive Diet & Nutrition Planner
- Trimester-by-trimester personalized dietary recommendations:
  - ?? Vegetarian & Plant-Based Superfoods
  - ?? High-Protein Non-Vegetarian Meals
  - ?? Nutrient-dense Dry Fruits & Nuts
  - ?? Fresh Fruit Recommendations
  - ?? Detailed Foods to Avoid (e.g. unpasteurized cheeses, raw meats, mercury fish)

### ????? 4. Safe Trimester-Specific Exercises
- Curated physical activities tailored to each stage of pregnancy with duration and safety benefits.

### ?? 5. AI Ultrasound Scan Analyzer & Clinical PDF Reports
- Upload 2D/3D pregnancy ultrasound scans (JPEG, PNG).
- Powered by Google Gemini Vision with clinical reference fallbacks.
- Identifies gestational landmarks, biometrics, risk levels, and generates downloadable **PDF Clinical Health Reports**.

### ?? 6. 24/7 AI Safety Chatbot
- Instant answers to pregnancy questions, food safety inquiries, morning sickness management, symptom checks, and postpartum recovery.
- Multi-model failover with clinical knowledge engine fallback.

### ??? 7. Smart Baby Monitor & Cry Analyzer
- **Voice Assistant**: Hands-free logging of feedings, sleep sessions, and diaper changes via speech recognition.
- **Audio Cry Analysis**: 5-second acoustic analysis to classify baby needs (Hunger, Sleepy, Discomfort).
- **Export Weekly Snapshot**: 1-click downloadable PDF summary of all logged infant activities.

---

## ??? Tech Stack

- **Backend**: Python 3.12, Flask, Werkzeug, ReportLab (PDF Generation), Pillow (Image Processing)
- **AI Core**: Google Gemini Generative AI (`gemini-flash-lite-latest`, `gemini-flash-latest`, `gemini-2.5-flash`, `gemini-3.7-flash`)
- **Frontend**: Responsive Tailwind CSS, Glassmorphism UI, FontAwesome Icons, Google Web Fonts
- **Deployment**: Render Web Service, Gunicorn WSGI, Cloudflare Tunnel

---

## ?? Local Development Setup

### 1. Clone the repository
```bash
git clone https://github.com/reeshasayana-commits/Ai-Mommy-Care-Assistant-.git
cd Ai-Mommy-Care-Assistant-
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Run the application
```bash
python app.py
```
Open [http://localhost:5000](http://localhost:5000) in your browser.

---

## ?? Deploying on Render

1. Fork or push this repository to GitHub.
2. Sign in to [Render](https://dashboard.render.com/) and click **New + > Web Service**.
3. Select this repository: `reeshasayana-commits/Ai-Mommy-Care-Assistant-`.
4. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment Variable**: `GOOGLE_API_KEY` = *your Gemini API Key*
5. Click **Deploy Web Service**!

---

## ?? Medical Disclaimer
*MommyCare Assistant is an educational and supportive wellness tool. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult your obstetrician, gynecologist, pediatrician, or qualified healthcare provider with any medical questions.*
