import codecs

head_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MommyCare - AI Pregnancy Assistant</title>
    <link href="https://fonts.googleapis.com/css2?family=Parisienne&family=Quicksand:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Quicksand', 'sans-serif'],
                        cursive: ['Parisienne', 'cursive'],
                    },
                    colors: {
                        brand: {
                            100: '#FFE4EC',
                            200: '#FFC2D6',
                            300: '#FF8EAB',
                            400: '#FF6F91',
                            500: '#F43F5E',
                            600: '#E11D48',
                        },
                        secondary: {
                            DEFAULT: '#667eea',
                            hover: '#5a67d8'
                        }
                    },
                    animation: {
                        'gradient-flow': 'gradientFlow 15s ease infinite',
                        'float': 'float 6s ease-in-out infinite',
                        'float-delayed': 'float 6s ease-in-out 3s infinite',
                    },
                    keyframes: {
                        gradientFlow: {
                            '0%, 100%': { backgroundPosition: '0% 50%' },
                            '50%': { backgroundPosition: '100% 50%' },
                        },
                        float: {
                            '0%, 100%': { transform: 'translateY(0px)' },
                            '50%': { transform: 'translateY(-20px)' },
                        }
                    }
                }
            }
        }
    </script>
    <style>
        .bg-animated-mesh {
            background: linear-gradient(135deg, #FFE4EC, #E6F7FF, #FDF6E3, #F3E8FF);
            background-size: 400% 400%;
            animation: gradientFlow 15s ease infinite;
        }
        .glass-panel {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.5);
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
        }
        .tab-content { display: none; opacity: 0; transform: translateY(15px); transition: all 0.4s ease; }
        .tab-content.active { display: block; opacity: 1; transform: translateY(0); }
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 4px; }
        ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
        
        .notification {
            transform: translateX(120%);
            transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }
        .notification.show { transform: translateX(0); }
        
        .bot { border-radius: 20px 20px 20px 4px; }
        .user { border-radius: 20px 20px 4px 20px; }
    </style>
</head>
<body class="bg-animated-mesh min-h-screen font-sans text-gray-800 antialiased overflow-x-hidden p-4 md:p-8 relative">
    
    <!-- Floating Decorative Blobs -->
    <div class="fixed w-32 h-32 md:w-64 md:h-64 rounded-full bg-brand-300/20 blur-3xl animate-float top-10 left-10 -z-10 pointer-events-none"></div>
    <div class="fixed w-48 h-48 md:w-80 md:h-80 rounded-full bg-blue-400/20 blur-3xl animate-float-delayed bottom-20 right-10 -z-10 pointer-events-none"></div>
    <div class="fixed w-32 h-32 rounded-full bg-amber-400/20 blur-3xl animate-float top-1/2 right-1/4 -z-10 pointer-events-none"></div>

    <!-- Notification System -->
    <div id="notification" class="notification fixed top-6 right-6 px-6 py-4 rounded-xl text-white font-semibold z-50 shadow-xl max-w-sm flex items-center gap-3"></div>

    <div class="glass-panel w-full max-w-6xl mx-auto rounded-[2rem] p-6 md:p-10 relative z-10 transition-all duration-500 hover:shadow-[0_15px_50px_rgba(0,0,0,0.12)]">
        
        <!-- Header -->
        <h1 class="font-cursive text-5xl md:text-6xl text-center text-brand-400 drop-shadow-sm mb-6 pb-2">
            MommyCare
            <span class="inline-flex items-center align-middle bg-gradient-to-r from-secondary to-purple-500 text-white text-sm font-sans font-semibold px-4 py-1.5 rounded-full shadow-lg ml-2 animate-pulse">
                <i class="fas fa-sparkles mr-2 text-xs"></i> AI Assistant
            </span>
        </h1>
        
        <!-- Navigation Tabs -->
        <div class="flex flex-wrap justify-center gap-3 mb-10">
            <button class="tab-btn active px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="dashboard">
                <i class="fas fa-home"></i> Dashboard
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="baby-growth">
                <i class="fas fa-baby"></i> Baby Growth
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="diet-planner">
                <i class="fas fa-apple-alt"></i> Diet Planner
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="exercises">
                <i class="fas fa-running"></i> Exercises
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="scan-reports">
                <i class="fas fa-camera"></i> Scan Analyzer
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="ai-chatbot">
                <i class="fas fa-comments"></i> Safety Chat
            </button>
            <button class="tab-btn px-6 py-3 bg-white border border-brand-200 text-brand-500 font-semibold rounded-full hover:bg-brand-50 hover:shadow-md transition-all duration-300 [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-lg [&.active]:shadow-brand-300/50 flex items-center gap-2" data-tab="baby-monitor">
                <i class="fas fa-microphone"></i> Baby Monitor
            </button>
        </div>

        <!-- Dashboard Tab -->
        <div id="dashboard" class="tab-content active px-2">
            <div class="bg-gradient-to-r from-brand-400 to-brand-300 text-white rounded-3xl p-8 mb-8 text-center shadow-lg transform transition hover:scale-[1.01]">
                <h2 class="text-3xl font-bold mb-2">Welcome to AI-Mommy care assistant 👶</h2>
                <p class="text-white/90 text-lg">Track your pregnancy progress and get personalized recommendations magically</p>
            </div>

            <div class="bg-white/60 p-6 rounded-2xl border border-gray-100 shadow-sm mb-6">
                <label class="block text-gray-700 font-semibold mb-2">Enter Your Conception Date:</label>
                <div class="flex flex-col sm:flex-row gap-4">
                    <input type="date" id="conceptionDate" class="flex-1 w-full p-4 rounded-xl border border-gray-200 focus:border-brand-400 focus:ring-4 focus:ring-brand-100 outline-none transition-all text-gray-700 bg-white shadow-sm">
                    <button id="calculateBtn" class="bg-gradient-to-r from-brand-400 to-brand-300 text-white px-8 py-4 rounded-xl font-bold shadow-md hover:shadow-xl hover:-translate-y-1 transition-all whitespace-nowrap">
                        Calculate Progress
                    </button>
                </div>
            </div>

            <div id="pregnancyResults" style="display: none;" class="mt-8 animate-fade-in-up">
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                    <div class="bg-white rounded-2xl p-6 text-center border border-gray-100 shadow-sm hover:shadow-md transition-shadow group">
                        <div class="w-16 h-16 bg-brand-50 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-brand-100 transition-colors">
                            <i class="fas fa-calendar-alt text-3xl text-brand-400"></i>
                        </div>
                        <div class="text-4xl font-bold text-gray-800 mb-1" id="weeksPregnant">0</div>
                        <p class="text-gray-500 font-medium" id="weeksLabel">Weeks Pregnant</p>
                    </div>
                    <div class="bg-white rounded-2xl p-6 text-center border border-gray-100 shadow-sm hover:shadow-md transition-shadow group">
                        <div class="w-16 h-16 bg-blue-50 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-blue-100 transition-colors">
                            <i class="fas fa-baby text-3xl text-blue-500"></i>
                        </div>
                        <div class="text-4xl font-bold text-gray-800 mb-1" id="trimester">First</div>
                        <p class="text-gray-500 font-medium">Trimester</p>
                    </div>
                    <div class="bg-white rounded-2xl p-6 text-center border border-gray-100 shadow-sm hover:shadow-md transition-shadow group">
                        <div class="w-16 h-16 bg-purple-50 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-purple-100 transition-colors">
                            <i class="fas fa-birthday-cake text-3xl text-purple-500"></i>
                        </div>
                        <div class="text-2xl font-bold text-gray-800 mb-1 mt-2 tracking-tight" id="dueDate">-</div>
                        <p class="text-gray-500 font-medium mt-2">Due Date</p>
                    </div>
                    <div class="bg-white rounded-2xl p-6 text-center border border-gray-100 shadow-sm hover:shadow-md transition-shadow group">
                        <div class="w-16 h-16 bg-amber-50 rounded-full flex items-center justify-center mx-auto mb-4 group-hover:bg-amber-100 transition-colors">
                            <i class="fas fa-clock text-3xl text-amber-500"></i>
                        </div>
                        <div class="text-4xl font-bold text-gray-800 mb-1" id="daysRemaining">280</div>
                        <p class="text-gray-500 font-medium" id="daysLabel">Days Remaining</p>
                    </div>
                </div>

                <div class="bg-white rounded-2xl p-8 border border-gray-100 shadow-sm">
                    <h3 class="text-xl font-bold text-gray-800 mb-4">Pregnancy Progress</h3>
                    <div class="w-full h-5 bg-gray-100 rounded-full overflow-hidden mb-3 p-0.5">
                        <div class="h-full bg-gradient-to-r from-brand-300 to-brand-500 rounded-full transition-all duration-1000 ease-out shadow-[0_0_10px_rgba(244,63,94,0.5)]" id="progressFill" style="width: 0%"></div>
                    </div>
                    <div class="flex justify-between text-sm font-semibold text-gray-500">
                        <span>Start</span>
                        <span id="progressPercentage" class="text-brand-500 bg-brand-50 px-3 py-1 rounded-full">0%</span>
                        <span>Due Date</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Baby Growth Tab -->
        <div id="baby-growth" class="tab-content px-2">
            <div class="text-center mb-8">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">Baby Growth Tracker 👶</h2>
                <p class="text-gray-500">See how your baby is growing week by week</p>
            </div>
            
            <div class="flex flex-wrap justify-center gap-3 mb-10 p-2 bg-gray-50/50 rounded-2xl">
                <button class="week-btn active px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="8">Week 8</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="12">Week 12</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="16">Week 16</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="20">Week 20</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="24">Week 24</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="28">Week 28</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="32">Week 32</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="36">Week 36</button>
                <button class="week-btn px-5 py-2.5 bg-white border border-brand-200 text-brand-500 font-semibold rounded-xl hover:bg-brand-50 transition-all [&.active]:bg-brand-400 [&.active]:text-white [&.active]:shadow-md" data-week="40">Week 40</button>
            </div>
            
            <div class="bg-white rounded-[2rem] p-10 text-center shadow-lg border border-gray-100 max-w-2xl mx-auto relative overflow-hidden group">
                <div class="absolute top-0 right-0 w-40 h-40 bg-brand-100 rounded-full blur-3xl -z-10 group-hover:bg-brand-200 transition-colors"></div>
                <div class="w-64 h-64 mx-auto bg-gradient-to-br from-brand-100 to-pink-50 rounded-full flex items-center justify-center relative shadow-inner mb-8 overflow-hidden border-8 border-white p-4">
                    <img id="fruitImage" src="/static/fruit/strawberry.jpg" alt="Baby size fruit" class="w-full h-full object-cover rounded-full shadow-md object-center transition duration-500 group-hover:scale-110 group-hover:rotate-3">
                </div>
                <h3 id="fruitName" class="text-3xl font-bold text-gray-800 mb-4 drop-shadow-sm">Size of a Strawberry</h3>
                <div class="bg-brand-50 text-brand-600 rounded-xl p-5 italic text-lg font-medium shadow-sm" id="babyMessage">
                    "I'm growing so fast! My tiny fingers and toes are forming." 💖
                </div>
            </div>
        </div>
"""

body_content = """        
        <!-- Diet Planner Tab -->
        <div id="diet-planner" class="tab-content px-2">
            <div class="text-center mb-8">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">Nutrition & Diet Planner 🍎</h2>
                <p class="text-gray-500">Get personalized delicious diet recommendations for your trimester</p>
            </div>
            
            <div class="bg-white/60 p-6 rounded-2xl border border-gray-100 shadow-sm mb-8 flex flex-col sm:flex-row gap-4">
                <div class="flex-1 w-full">
                    <label class="block text-gray-700 font-semibold mb-2">Select Your Trimester:</label>
                    <select id="trimesterSelect" class="w-full p-4 rounded-xl border border-gray-200 focus:border-brand-400 focus:ring-4 focus:ring-brand-100 outline-none transition-all text-gray-700 bg-white/80 cursor-pointer appearance-none shadow-sm font-semibold">
                        <option value="First Trimester">First Trimester</option>
                        <option value="Second Trimester">Second Trimester</option>
                        <option value="Third Trimester">Third Trimester</option>
                        <option value="Fourth Trimester">Fourth Trimester (Postpartum)</option>
                    </select>
                </div>
                <div class="flex items-end">
                    <button id="loadDietBtn" class="w-full sm:w-auto bg-gradient-to-r from-emerald-400 to-teal-500 text-white px-8 py-4 rounded-xl font-bold shadow-md hover:shadow-xl hover:-translate-y-1 transition-all flex items-center justify-center gap-2">
                        <i class="fas fa-sync-alt"></i> Load Diet Plan
                    </button>
                </div>
            </div>
            
            <div id="dietContent">
                <!-- Diet content mapped by JS -->
            </div>
        </div>

        <!-- Exercises Tab -->
        <div id="exercises" class="tab-content px-2">
            <div class="text-center mb-8">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">Pregnancy Exercises 🤸‍♀️</h2>
                <p class="text-gray-500">Stay active with safe and effective exercises for each trimester</p>
            </div>
            
            <div class="bg-white/60 p-6 rounded-2xl border border-gray-100 shadow-sm mb-8 flex flex-col sm:flex-row gap-4">
                <div class="flex-1 w-full">
                    <label class="block text-gray-700 font-semibold mb-2">Select Your Trimester:</label>
                    <select id="exerciseTrimesterSelect" class="w-full p-4 rounded-xl border border-gray-200 focus:border-brand-400 focus:ring-4 focus:ring-brand-100 outline-none transition-all text-gray-700 bg-white/80 cursor-pointer appearance-none shadow-sm font-semibold">
                        <option value="First Trimester">First Trimester</option>
                        <option value="Second Trimester">Second Trimester</option>
                        <option value="Third Trimester">Third Trimester</option>
                        <option value="Fourth Trimester">Fourth Trimester (Postpartum)</option>
                    </select>
                </div>
                <div class="flex items-end">
                    <button id="loadExercisesBtn" class="w-full sm:w-auto bg-gradient-to-r from-violet-400 to-purple-500 text-white px-8 py-4 rounded-xl font-bold shadow-md hover:shadow-xl hover:-translate-y-1 transition-all flex items-center justify-center gap-2">
                        <i class="fas fa-play-circle"></i> Load Exercises
                    </button>
                </div>
            </div>
            
            <div id="exerciseContent">
                <!-- Exercise content loaded here -->
            </div>
        </div>

        <!-- AI Scan Analyzer Tab -->
        <div id="scan-reports" class="tab-content px-2">
            <div class="text-center mb-8">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">AI Pregnancy Scan Analyzer 📷</h2>
                <p class="text-gray-500">Upload your ultrasound scans for instant expert AI analysis</p>
            </div>
            
            <div class="bg-white border border-gray-100 shadow-[0_8px_30px_rgb(0,0,0,0.04)] rounded-[2rem] p-8">
                <div class="flex items-center gap-3 mb-6">
                    <div class="w-12 h-12 rounded-full bg-secondary text-white flex items-center justify-center shrink-0">
                        <i class="fas fa-robot text-xl"></i>
                    </div>
                    <div>
                        <h3 class="text-2xl font-bold text-gray-800">New AI Analysis Request</h3>
                        <p class="text-sm text-gray-500">Secure & confidental processing</p>
                    </div>
                </div>
                
                <form id="aiScanForm" enctype="multipart/form-data">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                        <div>
                            <label class="block text-gray-700 font-semibold mb-2">Scan Type:</label>
                            <select name="scan_type" id="scanType" class="w-full p-4 rounded-xl border border-gray-200 focus:border-secondary focus:ring-4 focus:ring-indigo-100 outline-none transition-all text-gray-700 font-medium" required>
                                <option value="USG Scan">Ultrasound (USG)</option>
                                <option value="NT Scan">NT Scan</option>
                                <option value="Anatomy Scan">Anatomy Scan</option>
                                <option value="Growth Scan">Growth Scan</option>
                                <option value="Doppler Scan">Doppler Study</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-gray-700 font-semibold mb-2">Gestational Weeks:</label>
                            <input type="number" name="gestational_age" id="gestationalWeeks" class="w-full p-4 rounded-xl border border-gray-200 focus:border-secondary focus:ring-4 focus:ring-indigo-100 outline-none transition-all text-gray-700 font-semibold" min="6" max="42" value="12" required>
                        </div>
                    </div>
                    
                    <div class="mb-8">
                        <label class="block text-gray-700 font-semibold mb-2">Upload Scan Image:</label>
                        <div class="relative overflow-hidden block w-full rounded-2xl border-3 border-dashed border-secondary/40 bg-indigo-50/50 hover:bg-indigo-50 transition-colors cursor-pointer group">
                            <input type="file" name="file" id="scanFile" accept="image/*" required class="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10">
                            <div class="p-12 text-center">
                                <i class="fas fa-cloud-upload-alt text-6xl text-secondary mb-4 group-hover:-translate-y-2 transition-transform duration-300"></i>
                                <div class="text-xl font-bold text-gray-700 mb-1">Click or drag image to upload</div>
                                <p class="text-sm text-gray-500 font-medium">Supported formats: JPG, PNG, JPEG (Max 16MB)</p>
                            </div>
                        </div>
                        <div id="fileName" class="hidden mt-4 bg-indigo-100 text-indigo-700 px-4 py-3 rounded-lg font-semibold flex items-center gap-2 border border-indigo-200"><i class="fas fa-check-circle"></i> <span></span></div>
                    </div>
                    
                    <button type="submit" class="w-full bg-gradient-to-r from-secondary to-purple-600 text-white py-4 rounded-xl font-bold text-lg shadow-lg hover:shadow-xl hover:-translate-y-1 transition-all flex items-center justify-center gap-3 disabled:opacity-70 disabled:cursor-not-allowed" id="analyzeBtn">
                        <i class="fas fa-robot text-xl"></i> Analyze Scan with AI
                    </button>
                </form>
                
                <!-- Results View -->
                <div id="aiResults" class="hidden mt-10 p-8 bg-gradient-to-b from-blue-50 to-white rounded-2xl border border-blue-100 shadow-inner">
                    <h4 class="text-2xl font-bold text-blue-700 mb-6 flex items-center gap-3">
                        <i class="fas fa-brain"></i> AI Analysis Results
                    </h4>
                    
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                        <div class="bg-white p-5 rounded-xl border-l-4 border-emerald-500 shadow-sm flex justify-between items-center">
                            <strong class="text-gray-700">Risk Level:</strong> 
                            <span id="riskLevel" class="px-4 py-1.5 rounded-full text-white font-bold tracking-wide text-sm bg-emerald-500">Low</span>
                        </div>
                        <div class="bg-white p-5 rounded-xl border-l-4 border-blue-500 shadow-sm flex justify-between items-center">
                            <strong class="text-gray-700">Confidence Score:</strong> 
                            <span id="confidenceScore" class="text-lg font-bold text-blue-700">85%</span>
                        </div>
                    </div>
                    
                    <div class="mb-8">
                        <h5 class="text-lg font-bold text-gray-700 mb-3 flex items-center gap-2"><i class="fas fa-clipboard-list text-brand-400"></i> Detailed Analysis:</h5>
                        <div id="aiAnalysis" class="bg-white p-6 rounded-xl border border-gray-200 text-gray-600 leading-relaxed whitespace-pre-wrap shadow-sm h-auto max-h-96 overflow-y-auto font-medium"></div>
                    </div>
                    
                    <div class="mb-8">
                        <h5 class="text-lg font-bold text-gray-700 mb-3 flex items-center gap-2"><i class="fas fa-user-md text-amber-500"></i> Clinical Recommendations:</h5>
                        <ul id="recommendationsList" class="bg-white p-6 rounded-xl border border-gray-200 shadow-sm flex flex-col gap-3 font-medium text-gray-700">
                        </ul>
                    </div>
                    
                    <div class="text-center pt-4">
                        <button class="bg-brand-500 hover:bg-brand-600 text-white px-8 py-3 rounded-full font-bold shadow-md hover:shadow-lg transition-all inline-flex items-center gap-2" id="downloadReportBtn">
                            <i class="fas fa-download"></i> Download Official AI Report
                        </button>
                    </div>
                </div>
            </div>
            
            <div class="mt-8 bg-white border border-gray-100 shadow-sm rounded-[2rem] p-8">
                <h3 class="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3"><i class="fas fa-calendar-check text-brand-400"></i> Standard Scan Schedule</h3>
                <div class="flex flex-col gap-4">
                    <div class="flex flex-col sm:flex-row justify-between sm:items-center p-4 bg-gray-50 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition">
                        <span class="font-bold text-lg"><span class="text-brand-500 w-24 inline-block">6-8 Weeks</span> Dating Scan</span>
                        <span class="text-gray-500 font-medium">Confirm pregnancy and due date</span>
                    </div>
                    <div class="flex flex-col sm:flex-row justify-between sm:items-center p-4 bg-gray-50 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition">
                        <span class="font-bold text-lg"><span class="text-brand-500 w-24 inline-block">11-14 Wks</span> NT Scan</span>
                        <span class="text-gray-500 font-medium">Nuchal translucency screening</span>
                    </div>
                    <div class="flex flex-col sm:flex-row justify-between sm:items-center p-4 bg-gray-50 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition">
                        <span class="font-bold text-lg"><span class="text-brand-500 w-24 inline-block">18-22 Wks</span> Anomaly Scan</span>
                        <span class="text-gray-500 font-medium">Detailed baby anatomy check</span>
                    </div>
                    <div class="flex flex-col sm:flex-row justify-between sm:items-center p-4 bg-gray-50 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition">
                        <span class="font-bold text-lg"><span class="text-brand-500 w-24 inline-block">28-32 Wks</span> Growth Scan</span>
                        <span class="text-gray-500 font-medium">Monitor baby's growth and position</span>
                    </div>
                    <div class="flex flex-col sm:flex-row justify-between sm:items-center p-4 bg-gray-50 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition">
                        <span class="font-bold text-lg"><span class="text-brand-500 w-24 inline-block">36-40 Wks</span> Position Scan</span>
                        <span class="text-gray-500 font-medium">Check baby's position for delivery</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- AI Chatbot Tab -->
        <div id="ai-chatbot" class="tab-content px-2 h-full">
            <div class="text-center mb-6">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">Mommy Safety Guide <i class="fas fa-heart text-brand-400"></i></h2>
                <p class="text-gray-500">Ask our AI assistant about food safety, symptoms, or general pregnancy advice.</p>
            </div>
            
            <div class="bg-white rounded-3xl overflow-hidden border border-gray-200 shadow-xl flex flex-col h-[600px] max-w-4xl mx-auto">
                <div class="bg-gradient-to-r from-brand-400 to-rose-400 text-white p-5 flex items-center gap-4 shadow-sm">
                    <div class="w-12 h-12 bg-white/20 rounded-full flex items-center justify-center backdrop-blur-sm">
                        <i class="fas fa-user-nurse text-2xl"></i>
                    </div>
                    <div>
                        <h3 class="font-bold text-xl drop-shadow-sm">MommyCare Assistant</h3>
                        <p class="text-sm text-white/80 font-medium"><i class="fas fa-circle text-[10px] text-green-300 animate-pulse"></i> Online & Ready to help</p>
                    </div>
                </div>
                
                <div class="flex-grow p-6 overflow-y-auto flex flex-col gap-4 bg-gray-50/50" id="chatMessages">
                    <div class="bot bg-white border border-gray-100 shadow-sm text-gray-700 self-start p-4 max-w-[85%] leading-relaxed font-medium">
                        Hi Mommy! 👋 I'm your AI pregnancy assistant. How can I help you today? You can ask me things like "Is it safe to eat sushi?" or "What helps with morning sickness?".
                    </div>
                    <div class="typing-indicator hidden bot bg-gray-100 text-gray-500 self-start p-4 italic" id="chatbotTyping">
                        <i class="fas fa-circle-notch fa-spin mr-2"></i> MommyCare is typing...
                    </div>
                </div>
                
                <div class="p-4 bg-white border-t border-gray-100 flex gap-3 pb-6">
                    <input type="text" id="chatInput" class="flex-grow p-4 bg-gray-50 border border-gray-200 rounded-full focus:outline-none focus:border-brand-400 focus:ring-4 focus:ring-brand-100 transition-all font-medium placeholder-gray-400 group" placeholder="Type your question here...">
                    <button id="chatSendBtn" class="w-14 h-14 bg-gradient-to-br from-brand-400 to-rose-500 text-white rounded-full flex items-center justify-center shadow-md hover:shadow-xl hover:-translate-y-1 hover:scale-105 transition-all text-xl shrink-0">
                        <i class="fas fa-paper-plane mr-1 mt-1"></i>
                    </button>
                </div>
            </div>
            <p class="text-center text-xs text-gray-400 mt-4 mx-auto max-w-2xl font-semibold"><i class="fas fa-info-circle mr-1"></i> This AI provides general educational guidance based on verified data, not official medical diagnoses. Always consult your healthcare provider.</p>
        </div>

        <!-- Baby Monitor & Logs Tab -->
        <div id="baby-monitor" class="tab-content px-2">
            <div class="text-center mb-8">
                <h2 class="text-3xl font-bold text-gray-800 mb-2">Baby Monitor & Activity Logs <i class="fas fa-microphone-alt text-brand-400"></i></h2>
                <p class="text-gray-500">Log activities hands-free or use AI to analyze your baby's cries</p>
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
                <div class="bg-white rounded-3xl p-8 border border-gray-100 shadow-md hover:shadow-xl transition-all cursor-pointer group text-center" onclick="toggleVoiceAssistant()">
                    <div class="w-20 h-20 bg-indigo-50 rounded-full flex items-center justify-center mx-auto mb-6 group-hover:bg-indigo-100 transition-colors">
                        <i id="voiceAssistIcon" class="fas fa-microphone text-4xl text-secondary"></i>
                    </div>
                    <h3 id="voiceAssistStatus" class="text-2xl font-bold text-gray-800 mb-2">Voice Assistant: OFF</h3>
                    <p class="text-gray-500 font-medium">Click to toggle hands-free tracking.<br><strong class="text-indigo-500">Tip: Say "Log feeding" or "Log sleep"</strong></p>
                </div>
                
                <div class="bg-white rounded-3xl p-8 border border-gray-100 shadow-md hover:shadow-xl transition-all cursor-pointer group text-center" onclick="recordCry()">
                    <div class="w-20 h-20 bg-rose-50 rounded-full flex items-center justify-center mx-auto mb-6 group-hover:bg-rose-100 transition-colors">
                        <i id="recordCryIcon" class="fas fa-record-vinyl text-4xl text-brand-400"></i>
                    </div>
                    <h3 id="recordCryStatus" class="text-2xl font-bold text-gray-800 mb-2">Record Baby Cry</h3>
                    <p class="text-gray-500 font-medium">Click to record 5 secs of audio.<br><strong class="text-brand-500">MommyCare AI will analyze the cry type.</strong></p>
                </div>
            </div>
            
            <div id="cryAnalysisResult" class="hidden bg-gradient-to-br from-indigo-50 to-purple-50 rounded-3xl p-8 border border-indigo-100 shadow-sm mb-10">
                <h4 class="text-2xl font-bold text-indigo-800 mb-4 flex items-center gap-3"><i class="fas fa-brain"></i> Cry Analysis Result</h4>
                <div class="flex items-center gap-4 mb-4 text-lg">
                    <strong class="text-gray-700">Detected Emotion/Need:</strong> 
                    <span id="cryCategory" class="px-5 py-2 font-bold text-sm text-white bg-indigo-500 rounded-full">Unknown</span>
                </div>
                <div id="cryDetails" class="bg-white p-5 rounded-2xl border border-indigo-100 text-gray-600 font-medium shadow-sm"></div>
            </div>

            <div class="bg-white rounded-3xl border border-gray-100 shadow-sm overflow-hidden">
                <div class="p-6 md:p-8 bg-gray-50 border-b border-gray-100 flex flex-col md:flex-row justify-between items-center gap-4">
                    <h3 class="text-2xl font-bold text-gray-800 flex items-center gap-3"><i class="fas fa-list text-secondary"></i> Recent Activity Logs</h3>
                    <button class="bg-white border-2 border-secondary text-secondary hover:bg-secondary hover:text-white px-6 py-2.5 rounded-full font-bold shadow-sm hover:shadow-md transition-all whitespace-nowrap" onclick="downloadHealthSnapshot()">
                        <i class="fas fa-file-pdf mr-2"></i> Download Weekly PDF
                    </button>
                </div>
                
                <div class="overflow-x-auto">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="bg-white border-b-2 border-gray-100 text-gray-500">
                                <th class="p-5 font-bold uppercase tracking-wider text-sm">Date & Time</th>
                                <th class="p-5 font-bold uppercase tracking-wider text-sm">Activity Type</th>
                                <th class="p-5 font-bold uppercase tracking-wider text-sm">Details</th>
                            </tr>
                        </thead>
                        <tbody id="babyLogsTableBody" class="divide-y divide-gray-100 font-medium">
                            <tr><td colspan="3" class="p-10 text-center text-gray-400">Loading logs from database...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
"""

with codecs.open("templates/index.bak.html", "r", "utf-8") as f:
    orig = f.read()

# Extract javascript section from old file
js_start = orig.find("<script>")
if js_start == -1:
    js_content = ""
else:
    js_content = orig[js_start:]

import re
# Notification class logic with welcome styling
js_content = js_content.replace(
    "notification.className = 'notification ' + type + ' show';",
    """
    let bgClass = 'bg-gray-800';
    let icon = '<i class=\"fas fa-info-circle\"></i>';
    if(type === 'welcome') { bgClass = 'bg-gradient-to-r from-brand-400 via-pink-500 to-purple-500'; icon = '<i class=\"fas fa-heart text-white animate-pulse text-lg\"></i>'; }
    else if(type === 'success') { bgClass = 'bg-gradient-to-r from-emerald-500 to-teal-500'; icon = '<i class=\"fas fa-check-circle\"></i>'; }
    else if(type === 'error') { bgClass = 'bg-gradient-to-r from-red-500 to-rose-600'; icon = '<i class=\"fas fa-exclamation-triangle\"></i>'; }
    else if(type === 'info') { bgClass = 'bg-gradient-to-r from-blue-500 to-indigo-600'; }
    notification.innerHTML = icon + ' <span>' + message + '</span>';
    notification.className = 'notification fixed top-6 right-6 px-6 py-4 rounded-xl text-white font-bold z-50 shadow-2xl max-w-sm flex items-center gap-3 ' + bgClass + ' show';
    """
)

# Update tab buttons
js_content = js_content.replace(
    "document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));",
    "document.querySelectorAll('.tab-btn').forEach(btn => {btn.classList.remove('active'); btn.classList.remove('shadow-lg'); btn.classList.remove('bg-brand-400'); btn.classList.remove('text-white'); });"
)

# Make calculations and tab sync silent-aware
js_content = js_content.replace(
    "document.getElementById('calculateBtn').addEventListener('click', calculatePregnancy);",
    "document.getElementById('calculateBtn').addEventListener('click', () => calculatePregnancy(false));"
)
js_content = js_content.replace(
    "function calculatePregnancy() {",
    "function calculatePregnancy(silent = false) {"
)
js_content = js_content.replace(
    "showNotification('Pregnancy progress calculated successfully!');",
    "if (!silent) { showNotification('Pregnancy progress calculated successfully!'); }"
)
js_content = js_content.replace(
    "syncPregnancyData(data.weeks, data.trimester);",
    "syncPregnancyData(data.weeks, data.trimester, silent);"
)
js_content = js_content.replace(
    "function syncPregnancyData(weeks, trimester) {",
    "function syncPregnancyData(weeks, trimester, silent = false) {"
)
js_content = js_content.replace(
    "loadDietPlan();",
    "loadDietPlan(silent);"
)
js_content = js_content.replace(
    "loadExercises();",
    "loadExercises(silent);"
)

# Diet plan silent aware
js_content = js_content.replace(
    "document.getElementById('loadDietBtn').addEventListener('click', loadDietPlan);",
    "document.getElementById('loadDietBtn').addEventListener('click', () => loadDietPlan(false));"
)
js_content = js_content.replace(
    "function loadDietPlan() {",
    "function loadDietPlan(silent = false) {"
)
js_content = js_content.replace(
    "showNotification('Diet plan loaded successfully!');",
    "if (!silent) { showNotification('Diet plan loaded successfully!'); }"
)

# Exercises silent aware
js_content = js_content.replace(
    "document.getElementById('loadExercisesBtn').addEventListener('click', loadExercises);",
    "document.getElementById('loadExercisesBtn').addEventListener('click', () => loadExercises(false));"
)
js_content = js_content.replace(
    "function loadExercises() {",
    "function loadExercises(silent = false) {"
)
js_content = js_content.replace(
    "showNotification('Exercises loaded successfully!');",
    "if (!silent) { showNotification('Exercises loaded successfully!'); }"
)

# UI styling replacements
js_content = js_content.replace(
    "html += '<div class=\"diet-card\">';",
    "html += '<div class=\"bg-white rounded-2xl overflow-hidden shadow-sm hover:shadow-md border border-gray-100 transition-all\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-header\"><h3><i class=\"fas fa-carrot\"></i> Vegetarian Foods</h3></div>';",
    "html += '<div class=\"bg-gradient-to-r from-emerald-400 to-green-500 text-white p-5 font-bold text-xl\"><i class=\"fas fa-carrot mr-2\"></i> Vegetarian Foods</div>';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-header\"><h3><i class=\"fas fa-drumstick-bite\"></i> Non-Vegetarian Foods</h3></div>';",
    "html += '<div class=\"bg-gradient-to-r from-rose-400 to-red-500 text-white p-5 font-bold text-xl\"><i class=\"fas fa-drumstick-bite mr-2\"></i> Non-Vegetarian Foods</div>';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-header\" style=\"background: linear-gradient(135deg, #FFB74D, #FF9800);\">';",
    "html += '<div class=\"bg-gradient-to-r from-amber-400 to-orange-500 text-white p-5 font-bold text-xl\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-header\" style=\"background: linear-gradient(135deg, #4CAF50, #45a049);\">';",
    "html += '<div class=\"bg-gradient-to-r from-green-400 to-emerald-600 text-white p-5 font-bold text-xl\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-header\" style=\"background: linear-gradient(135deg, #f44336, #d32f2f);\">';",
    "html += '<div class=\"bg-gradient-to-r from-red-500 to-rose-700 text-white p-5 font-bold text-xl\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"diet-content\">';",
    "html += '<div class=\"p-5 flex flex-col gap-3\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"food-item\">';",
    "html += '<div class=\"flex justify-between items-center py-2 border-b border-gray-50 last:border-0\">';"
)
js_content = js_content.replace("class=\"food-name\"", "class=\"font-bold text-gray-800\"")
js_content = js_content.replace("class=\"food-benefit\"", "class=\"text-sm text-gray-500 font-medium\"")

js_content = js_content.replace(
    "html += '<div class=\"diet-cards\">';",
    "html += '<div class=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6\">';"
)

js_content = js_content.replace(
    "html += '<div class=\"exercise-cards\">';",
    "html += '<div class=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"exercise-card\">';",
    "html += '<div class=\"bg-white p-6 rounded-2xl shadow-sm hover:shadow-lg border border-gray-100 transition-all group\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"exercise-header\">';",
    "html += '<div class=\"flex items-center gap-4 mb-4\">';"
)
js_content = js_content.replace(
    "html += '<div class=\"exercise-icon\"><i class=\"fas fa-running\"></i></div>';",
    "html += '<div class=\"w-12 h-12 bg-indigo-50 text-indigo-500 rounded-full flex items-center justify-center group-hover:bg-indigo-500 group-hover:text-white transition-colors\"><i class=\"fas fa-running text-xl\"></i></div>';"
)
js_content = js_content.replace("<h3>' + exercise.name + '</h3>'", "<h3 class=\"text-xl font-bold text-gray-800\">' + exercise.name + '</h3>'")
js_content = js_content.replace("<p><strong>Duration:</strong>", "<p class=\"text-gray-600 mb-2 font-medium\"><strong class=\"text-gray-800\">⏱ Duration:</strong>")
js_content = js_content.replace("<p><strong>Benefits:</strong>", "<p class=\"text-gray-600 font-medium\"><strong class=\"text-gray-800\">✨ Benefits:</strong>")

js_content = js_content.replace(
    "bubble.classList.add('chat-bubble');",
    "bubble.className = 'p-4 max-w-[85%] leading-relaxed font-medium shadow-sm';"
)
js_content = js_content.replace(
    "bubble.classList.add(isUser ? 'user' : 'bot');",
    "if(isUser) { bubble.classList.add('user', 'bg-brand-400', 'text-white', 'self-end'); } else { bubble.classList.add('bot', 'bg-white', 'border', 'border-gray-100', 'text-gray-700', 'self-start'); }"
)
js_content = js_content.replace(
    "document.getElementById('fileName').className = 'file-info';",
    "document.getElementById('fileName').className = 'mt-4 bg-indigo-100 text-indigo-700 px-4 py-3 rounded-lg font-semibold flex items-center gap-2 border border-indigo-200';"
)
js_content = js_content.replace(
    "document.getElementById('fileName').style.display = 'block';",
    "document.getElementById('fileName').classList.remove('hidden');"
)
js_content = js_content.replace(
    "document.getElementById('fileName').style.display = 'none';",
    "document.getElementById('fileName').classList.add('hidden');"
)

# DOMContentLoaded welcome notification
js_content = js_content.replace(
    "calculatePregnancy();",
    "calculatePregnancy(true);\\n            showNotification('Welcome to AI-Mommy care assistant', 'welcome');"
)
js_content = js_content.replace(
    "showNotification('🤖 Gemini AI is ready!', 'success');",
    "// AI ready notification silent on load"
)

final_html = head_content + body_content + js_content

with codecs.open("templates/index.html", "w", "utf-8") as f:
    f.write(final_html)

print("SUCCESS: Wrote new UI to templates/index.html")

