from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
import pickle
import pandas as pd

app = Flask(__name__)
app.secret_key = "secret123"

# ================= LOAD MODELS =================
crop_model = pickle.load(open("crop_model.pkl", "rb"))
fert_model = pickle.load(open("fertilizer_model.pkl", "rb"))
irr_model = pickle.load(open("irrigation_model.pkl", "rb"))

fert_target = pickle.load(open("target_encoder.pkl", "rb"))
irr_target = pickle.load(open("irrigation_target.pkl", "rb"))
encoders = pickle.load(open("encoders.pkl", "rb"))
irr_encoders = pickle.load(open("irrigation_encoders.pkl", "rb"))

# Dummy user storage
users = {}

@app.route('/images/<path:filename>')
def project_image(filename):
    return send_from_directory('images', filename)

def get_bg_image_url():
    return url_for('project_image', filename='bg _home.png')

# ================= HOME =================
@app.route('/')
def index():
    return render_template("index.html", bg_image_url=get_bg_image_url())

# ================= SIGNUP =================
@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        name = request.form['full_name']
        email = request.form['email']
        password = request.form['password']

        users[email] = {"name": name, "password": password}
        return redirect(url_for('login'))

    return render_template("signup.html", bg_image_url=get_bg_image_url())

# ================= LOGIN =================
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users and users[email]['password'] == password:
            session['user'] = users[email]['name']
            return redirect(url_for('dashboard'))
        else:
            return render_template("login.html", error="Invalid login",
                                   bg_image_url=get_bg_image_url())

    return render_template("login.html", bg_image_url=get_bg_image_url())

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

# ================= DASHBOARD =================
@app.route('/dashboard', methods=['GET','POST'])
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    # ✅ Safe conversion function
    def safe_float(value, default):
        try:
            return float(value)
        except:
            return default

    analysis = {}

    # Default form values
    form_data = {
        "soil_type": "Clay",
        "ph": 6.5,
        "temperature": 25,
        "humidity": 70,
        "rainfall": 100,
        "soil_moisture": 50
    }

    if request.method == 'POST':
        try:
            # ✅ SAFE INPUT HANDLING (FIXED)
            soil_type = request.form.get('soil_type', 'Clay')
            ph = safe_float(request.form.get('ph'), 6.5)
            temperature = safe_float(request.form.get('temperature'), 25)
            humidity = safe_float(request.form.get('humidity'), 60)
            rainfall = safe_float(request.form.get('rainfall'), 100)
            soil_moisture = safe_float(request.form.get('soil_moisture'), 50)

            # ✅ Convert form data properly
            form_data = request.form.to_dict()

            # ===== 🌾 CROP =====
            crop_input = pd.DataFrame(
                [[50, 40, 40, temperature, humidity, ph, rainfall]],
                columns=['N','P','K','temperature','humidity','ph','rainfall']
            )
            crop = crop_model.predict(crop_input)[0]

            # ===== 🧪 FERTILIZER =====
            if ph < 5.5:
                fertilizer = "Lime + Compost"
            elif ph > 7.5:
                fertilizer = "Gypsum"
            elif soil_type == "Sandy":
                fertilizer = "Urea"
            else:
                fertilizer = "DAP"

            # ===== 💧 IRRIGATION =====
            if rainfall < 50:
                irrigation = "High"
            elif rainfall < 100:
                irrigation = "Medium"
            else:
                irrigation = "Low"

            # ===== 📊 RESULT =====
            analysis = {
                "crop": crop,
                "fertilizer": fertilizer,
                "irrigation_level": irrigation,
                "sustainability_score": 85,
                "weather_summary": f"Temp {temperature}°C, Humidity {humidity}%",
                "confidence": 90,
                "water_efficiency": 78,
                "soil_health": "Good",
                "sustainable_practice": "Crop rotation recommended",
                "moisture_status": "Optimal"
            }

        except Exception as e:
            print("ERROR:", e)

    return render_template(
        "dashboard.html",
        user_name=session['user'],
        analysis=analysis,
        form_data=form_data,
        soil_types=["Clay", "Sandy", "Silt"],
        moisture=form_data.get("soil_moisture", 50),
        bg_image_url=get_bg_image_url()
    )

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)