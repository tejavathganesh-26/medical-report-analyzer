from flask import Flask, render_template, request, jsonify, session, redirect
from flask_cors import CORS
import pytesseract
from PIL import Image
import PyPDF2
import io
import re
import json
import os
from werkzeug.utils import secure_filename
import hashlib
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.permanent_session_lifetime = timedelta(days=7)
CORS(app)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Medical terms database (simplified)
MEDICAL_TERMS = {
    'hemoglobin': {
        'simple': 'A protein in red blood cells that carries oxygen',
        'normal_range': '13.5-17.5 g/dL (men), 12.0-15.5 g/dL (women)',
        'risk_indicators': {
            'low': 'May indicate anemia, iron deficiency, or blood loss',
            'high': 'May indicate dehydration or lung disease'
        }
    },
    'glucose': {
        'simple': 'Sugar in your blood that gives you energy',
        'normal_range': '70-99 mg/dL (fasting)',
        'risk_indicators': {
            'low': 'Hypoglycemia - can cause dizziness and weakness',
            'high': 'May indicate diabetes or pre-diabetes'
        }
    },
    'cholesterol': {
        'simple': 'A waxy substance in your blood that builds cells',
        'normal_range': '<200 mg/dL (total cholesterol)',
        'risk_indicators': {
            'high': 'Increases risk of heart disease and stroke'
        }
    },
    'ldl': {
        'simple': 'Bad cholesterol that can clog arteries',
        'normal_range': '<100 mg/dL',
        'risk_indicators': {
            'high': 'Can lead to plaque buildup in arteries'
        }
    },
    'hdl': {
        'simple': 'Good cholesterol that helps remove bad cholesterol',
        'normal_range': '>40 mg/dL (men), >50 mg/dL (women)',
        'risk_indicators': {
            'low': 'Less protection against heart disease'
        }
    },
    'triglycerides': {
        'simple': 'Type of fat in your blood used for energy',
        'normal_range': '<150 mg/dL',
        'risk_indicators': {
            'high': 'May increase risk of heart disease'
        }
    },
    'wbc': {
        'simple': 'White blood cells that fight infection',
        'normal_range': '4,500-11,000 cells/mcL',
        'risk_indicators': {
            'low': 'May indicate bone marrow problems',
            'high': 'May indicate infection or inflammation'
        }
    },
    'rbc': {
        'simple': 'Red blood cells that carry oxygen',
        'normal_range': '4.5-5.9 million cells/mcL (men), 4.1-5.1 million (women)',
        'risk_indicators': {
            'low': 'May indicate anemia',
            'high': 'May indicate dehydration'
        }
    },
    'platelets': {
        'simple': 'Cells that help blood clot',
        'normal_range': '150,000-450,000/mcL',
        'risk_indicators': {
            'low': 'Risk of bleeding',
            'high': 'Risk of blood clots'
        }
    }
}

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text

def extract_text_from_image(file):
    """Extract text from image using OCR"""
    image = Image.open(file)
    text = pytesseract.image_to_string(image)
    return text

def analyze_medical_text(text):
    """Analyze medical text and extract key information"""
    findings = []
    risks = []
    recommendations = []
    
    # Convert to lowercase for matching
    text_lower = text.lower()
    
    # Search for medical terms
    for term, info in MEDICAL_TERMS.items():
        if term in text_lower:
            # Try to extract value
            value_pattern = rf'{term}[\s:]*([\d.]+)'
            match = re.search(value_pattern, text_lower)
            
            finding = {
                'term': term,
                'simple_explanation': info['simple'],
                'normal_range': info['normal_range'],
                'value': match.group(1) if match else 'Value not found',
                'risk_indicators': info['risk_indicators']
            }
            findings.append(finding)
            
            # Check for risks
            if match:
                try:
                    value = float(match.group(1))
                    if term == 'glucose' and value > 100:
                        risks.append({
                            'term': term,
                            'risk': 'Elevated blood sugar',
                            'advice': 'Consider consulting a doctor for diabetes screening'
                        })
                    elif term == 'hemoglobin' and value < 12:
                        risks.append({
                            'term': term,
                            'risk': 'Low hemoglobin',
                            'advice': 'May indicate anemia. Consider iron-rich foods'
                        })
                except:
                    pass
    
    # Generate recommendations
    if risks:
        recommendations = [
            "Consult with your healthcare provider about these results",
            "Bring this report to your next doctor's appointment"
        ]
    else:
        recommendations = ["Your results appear normal"]
    
    return {
        'findings': findings,
        'risks': risks,
        'recommendations': recommendations
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        print(f"Login attempt - Email: {email}")  # Debug log
        
        # ===== FIX: ANY EMAIL WILL WORK =====
        # డెవలప్‌మెంట్ కోసం - ఏ ఇమెయిల్ అయినా, ఏ పాస్‌వర్డ్ అయినా వర్క్ అవుతుంది
        if email and password:  # ఏదైనా ఇమెయిల్, ఏదైనా పాస్‌వర్డ్
            # Set session
            session.permanent = True
            session['user'] = email
            session['user_name'] = email.split('@')[0].title()
            session['user_id'] = 'USR' + str(hash(email) % 1000)
            
            return jsonify({
                'success': True,
                'redirect': '/upload',
                'message': 'Login successful!'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Please enter email and password'
            })
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Simple registration - any email works
        session.permanent = True
        session['user'] = email
        session['user_name'] = name or email.split('@')[0].title()
        session['user_id'] = 'USR' + str(hash(email) % 1000)
        
        return jsonify({
            'success': True,
            'redirect': '/upload',
            'message': 'Registration successful!'
        })
    
    return render_template('register.html')

@app.route('/demo-login')
def demo_login():
    session.permanent = True
    session['user'] = 'demo@example.com'
    session['user_name'] = 'Demo User'
    session['user_id'] = 'USR001'
    return redirect('/upload')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/upload')
def upload():
    if 'user' not in session:
        return redirect('/login')
    return render_template('upload.html')

@app.route('/process_report', methods=['POST'])
def process_report():
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        # Extract text based on file type
        if file.filename.endswith('.pdf'):
            text = extract_text_from_pdf(file)
        elif file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            text = extract_text_from_image(file)
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Analyze the text
        analysis = analyze_medical_text(text)
        
        # Store in session for next pages
        session['analysis'] = analysis
        session['original_text'] = text
        
        return jsonify({'success': True, 'redirect': '/analysis'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analysis')
def analysis():
    if 'user' not in session:
        return redirect('/login')
    
    analysis_data = session.get('analysis', {
        'findings': [],
        'risks': [],
        'recommendations': ['No analysis data']
    })
    return render_template('analysis.html', analysis=analysis_data)

@app.route('/explanation')
def explanation():
    if 'user' not in session:
        return redirect('/login')
    
    analysis_data = session.get('analysis', {})
    original_text = session.get('original_text', '')
    
    return render_template('explanation.html', 
                         analysis=analysis_data, 
                         original=original_text)

@app.route('/consultation')
def consultation():
    if 'user' not in session:
        return redirect('/login')
    
    analysis_data = session.get('analysis', {})
    return render_template('consultation.html', analysis=analysis_data)

@app.route('/reminders')
def reminders():
    if 'user' not in session:
        return redirect('/login')
    
    # For demo, return empty list
    user_reminders = []
    return render_template('reminders.html', reminders=user_reminders)

@app.route('/add_reminder', methods=['POST'])
def add_reminder():
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    # For demo, just return success
    return jsonify({'success': True, 'id': 1})

@app.route('/delete_reminder/<int:reminder_id>', methods=['DELETE'])
def delete_reminder(reminder_id):
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # For demo, just return success
    return jsonify({'success': True})

@app.route('/diet_recommendations')
def diet_recommendations():
    if 'user' not in session:
        return redirect('/login')
    
    analysis_data = session.get('analysis', {})
    return render_template('diet_recommendations.html', analysis=analysis_data)

@app.route('/demo_report')
def demo_report():
    """Generate a demo report for testing"""
    demo_text = """
    Patient: John Doe
    Date: 2024-01-15
    
    Complete Blood Count:
    Hemoglobin: 11.2 g/dL
    WBC: 8,500 cells/mcL
    Platelets: 250,000/mcL
    
    Lipid Panel:
    Cholesterol: 210 mg/dL
    LDL: 140 mg/dL
    HDL: 45 mg/dL
    Triglycerides: 150 mg/dL
    
    Glucose (fasting): 105 mg/dL
    """
    
    analysis = analyze_medical_text(demo_text)
    session['analysis'] = analysis
    session['original_text'] = demo_text
    session['user'] = 'demo@example.com'
    session['user_name'] = 'Demo User'
    
    return render_template('analysis.html', analysis=analysis)

if __name__ == '__main__':
    print("="*50)
    print("🚀 MedSense AI Server Starting...")
    print("="*50)
    print("✅ Demo User: demo@example.com / password123")
    print("✅ ANY email/password will work (auto-create)")
    print("✅ Demo Login URL: http://localhost:5000/demo-login")
    print("="*50)
    print("📱 Access the app at: http://localhost:5000")
    print("="*50)
    app.run(debug=True)