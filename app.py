from flask import Flask, render_template_string, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = '193d1b76a70f4c93e3d5d0a1c1813f63'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///donation.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Sample data (replace with DB in production)
donors = []
recipients = []

# Dummy users for login with roles
users = {
    "admin": {"password": "admin123", "role": "admin"},
    "hospital": {"password": "hospital123", "role": "hospital"},
    "bloodbank": {"password": "bloodbank123", "role": "bloodbank"},
}

# Base template with Google Fonts and CSS
base_template = '''
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap" rel="stylesheet">
    <style>
body { background: linear-gradient(-45deg, #8B0000, #800000, #B22222, #A52A2A, #FF0000, #FF4500, #DC143C, #FF6347, #FF7F7F); background-size: 400% 400%; animation: bloodflow 12s ease infinite; }
@keyframes bloodflow { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }        header { background: #d32f2f; padding: 20px; color: white; }
        header h1 { margin: 0; font-size: 2rem; }            
        nav { background: #b71c1c; padding: 10px 20px; }
        nav a { margin-right: 15px; color: white; text-decoration: none; font-weight: 600; }
        nav a:hover { text-decoration: underline; }
        .hero { background: transparent; color: red; text-align: center; padding: 100px 20px; }
        .hero h2 { font-size: 3rem; margin-bottom: 10px; }
        .hero p { font-size: 1.2rem; margin-bottom: 20px; }
        .btn { padding: 12px 25px; background: #c62828; color: white; border: none; border-radius: 5px; font-size: 1rem; margin: 5px; cursor: pointer; text-decoration: none; display: inline-block; }
        .btn:hover { background: #b71c1c; }
        .stats { display: flex; justify-content: center; padding: 50px 20px; background: silver; }
        .stat-box { margin: 0 20px; text-align: center; }
        .stat-box h3 { font-size: 2rem; color: #d32f2f; margin: 0; }
        .features { padding: 50px 20px; background: #f9f9f9; text-align: center; }
        .feature-box { margin: 20px; display: inline-block; width: 250px; vertical-align: top; }
        .feature-box h3 { color: #d32f2f; }
        .container { padding: 30px; max-width: 1000px; margin: auto; }
        form label { display: block; margin-top: 15px; font-weight: 600; }
        form input, form select { width: 100%; padding: 8px; margin-top: 5px; box-sizing: border-box; border-radius: 4px; border: 1px solid #ccc; }
        form button { margin-top: 20px; }
        .alert { color: red; margin-top: 10px; }
        footer { text-align: center; padding: 15px; background: #b71c1c; color: white; margin-top: 40px; }
    </style>
</head>
    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f8f9fa;
        }
        .site-header {
            display: flex;
            align-items: center;
            background: #b30000;
            color: white;
            padding: 10px 20px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }
        .site-header .logo {
            height: 60px;      /* fix logo size */
            width: auto;       /* keep aspect ratio */
            margin-right: 15px;
            border-radius: 8px;
        }
        .site-title {
            font-size: 2rem;
            font-weight: bold;
            letter-spacing: 2px;
        }
    </style>
<body>
    <header class="site-header">
        <img src="{{ url_for('static', filename='logo.png') }}" alt="Blood-First Logo" class="logo">
        <h1 class="site-title">ONLINE BLOOD DONER AND RICIPTIANT CONNECTION SYSTEM</h1>
    </header>
    <nav>
        <a href="{{ url_for('home') }}">Home</a>
        <a href="{{ url_for('donor') }}">Donor</a>
        <a href="{{ url_for('recipient') }}">Recipient</a>
        <a href="{{ url_for('awareness') }}">Awareness</a>
        {% if 'user' in session %}
            {% if session['role'] == 'admin' %}
                <a href="{{ url_for('dashboard', role='admin') }}">Admin Dashboard</a>
            {% elif session['role'] == 'hospital' %}
                <a href="{{ url_for('dashboard', role='hospital') }}">Hospital Dashboard</a>
            {% elif session['role'] == 'bloodbank' %}
                <a href="{{ url_for('dashboard', role='bloodbank') }}">Blood Bank Dashboard</a>
            {% endif %}
            <a href="{{ url_for('logout') }}">Logout ({{ session['user'] }})</a>
        {% else %}
            <a href="{{ url_for('login') }}">Login</a>
        {% endif %}
    </nav>

    <div class="container">
        {{ content|safe }}
    </div>

    <footer>
        &copy; 2025 Blood & Organ Donation System. All rights reserved.
    </footer>
</body>
</html>
'''

# Home page with hero, stats, features
@app.route('/')
def home():
    total_donors = len(donors)
    total_banks = 12  # Example static data
    lives_saved = 326

    content = f"""
    <div class="hero">
      <h2>GIVE THE GIFT OF LIFE</h2>
      <p>Find Blood Donors Near You Or Register To Donate Now.</p>
      <a href='/recipient' class='btn'>Find a Donor</a>
      <a href='/donor' class='btn'>Register Now</a>
    </div>

    <div class="stats">
      <div class="stat-box"><h3>{total_donors}</h3><p>Registered Donors</p></div>
      <div class="stat-box"><h3>{total_banks}</h3><p>Blood Banks</p></div>
      <div class="stat-box"><h3>{lives_saved}</h3><p>Lives Saved</p></div>
    </div>

    <div class="features">
      <h2>Why Choose Our Platform?</h2>
      <div class="feature-box">
        <h3>Instant Matching</h3><p>Find compatible donors instantly based on location and blood group.</p>
      </div>
      <div class="feature-box">
        <h3>Real-Time Alerts</h3><p>Get urgent alerts when there's a need for blood or organs.</p>
      </div>
      <div class="feature-box">
        <h3>Trusted Network</h3><p>Verified donors, hospitals and blood banks across the country.</p>
      </div>
    </div>
    """

    return render_template_string(base_template, title="Home | Blood Bank System", content=content)

# Donor registration & management (simplified)
@app.route('/donor', methods=['GET', 'POST'])
def donor():
    message = ""
    if request.method == 'POST':
        donor_data = {
            "name": request.form.get('name'),
            "blood_group": request.form.get('blood_group'),
            "organ_pledge": request.form.get('organ_pledge'),
            "contact": request.form.get('contact'),
            "location": request.form.get('location'),
        }
        donors.append(donor_data)
        message = "Thank you for registering as a donor!"
    form_html = '''
    <h2>Donor Registration</h2>
    <form method="post">
        <label>Name:</label><input name="name" required>
        <label>Blood Group:</label>
        <select name="blood_group" required>
            <option value="">Select</option>
            <option value="A+">A+</option><option value="A-">A-</option>
            <option value="B+">B+</option><option value="B-">B-</option>
            <option value="O+">O+</option><option value="O-">O-</option>
            <option value="AB+">AB+</option><option value="AB-">AB-</option>
        </select>
        <label>Organ Pledge:</label>
        <select name="organ_pledge" required>
            <option value="">Select</option>
            <option value="Kidney">Kidney</option>
            <option value="Liver">Liver</option>
            <option value="Heart">Heart</option>
            <option value="Lungs">Lungs</option>
            <option value="Pancreas">Pancreas</option>
            <option value="None">None</option>
        </select>
        <label>Contact:</label><input name="contact" required>
        <label>Location (City):</label><input name="location" required>
        <button type="submit" class="btn">Register</button>
    </form>
    <p style="color:green;">{message}</p>
    '''.format(message=message)
    return render_template_string(base_template, title="Donor Registration", content=form_html)

# Recipient search and emergency request (simplified)
@app.route('/recipient', methods=['GET', 'POST'])
def recipient():
    results = []
    message = ""
    if request.method == 'POST':
        bg = request.form.get('blood_group')
        organ = request.form.get('organ_type')
        city = request.form.get('city')
        # Search donors matching criteria
        results = [d for d in donors if
                   (bg == "" or d['blood_group'] == bg) and
                   (organ == "" or d['organ_pledge'] == organ) and
                   (city == "" or d['location'].lower() == city.lower())]
        if 'emergency' in request.form:
            message = "Emergency request raised! Notifications sent to donors in your area."
    form_html = '''
    <h2>Recipient Search & Emergency Request</h2>
    <form method="post">
        <label>Blood Group:</label>
        <select name="blood_group">
            <option value="">Any</option>
            <option value="A+">A+</option><option value="A-">A-</option>
            <option value="B+">B+</option><option value="B-">B-</option>
            <option value="O+">O+</option><option value="O-">O-</option>
            <option value="AB+">AB+</option><option value="AB-">AB-</option>
        </select>
        <label>Organ Type:</label>
        <select name="organ_type">
            <option value="">Any</option>
            <option value="Kidney">Kidney</option>
            <option value="Liver">Liver</option>
            <option value="Heart">Heart</option>
            <option value="Lungs">Lungs</option>
            <option value="Pancreas">Pancreas</option>
        </select>
        <label>City:</label><input name="city">
        <button type="submit" class="btn">Search</button>
        <button type="submit" name="emergency" value="1" class="btn" style="background:#d32f2f;">Emergency Request</button>
    </form>
    <p style="color:green;">{message}</p>
    '''.format(message=message)

    if results:
        form_html += "<h3>Matching Donors:</h3><ul>"
        for r in results:
            form_html += f"<li>{r['name']} - {r['blood_group']} - {r['organ_pledge']} - {r['location']} - Contact: {r['contact']}</li>"
        form_html += "</ul>"
    elif request.method == 'POST':
        form_html += "<p>No donors found matching your criteria.</p>"

    return render_template_string(base_template, title="Recipient Search", content=form_html)

# Awareness & Information page
@app.route('/awareness')
def awareness():
    content = '''
    <h2>Why Donate?</h2> 
    <p>Blood and organ donation saves lives. You can be a hero by signing up today.</p> 
    <h2>FAQs</h2> 
    <p><b>Q:</b> Who can donate blood?<br><b>A:</b> Anyone healthy aged 18-65.</p> 
    <p><b>Q:</b> Is organ donation legal?<br><b>A:</b> Yes, it is strictly regulated and voluntary.</p> 
     <p><b>Q:</b> Who can donte organ?<br><b>A:</b> Only the died people can donate organ or if an emergency they also donate wit varification.</p> 

    <h2>Legal Info</h2> 
    <p>All donations comply with the National Organ Transplant Act.</p>
    '''
    return render_template_string(base_template, title="Awareness & Info", content=content)

# Login route with role selection
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ""
    if request.method == 'POST':
        uname = request.form.get('username')
        pwd = request.form.get('password')
        selected_role = request.form.get('role')

        user = users.get(uname)
        if user and user['password'] == pwd and user['role'] == selected_role:
            session['user'] = uname
            session['role'] = user['role']
            return redirect(url_for('dashboard', role=user['role']))
        else:
            error = 'Invalid credentials or role.'

    form_html = '''
    <h2>Login</h2>
    <form method="post">
        <label>Username:</label>
        <input name="username" required>
        <label>Password:</label>
        <input type="password" name="password" required>
        <label>Role:</label>
        <select name="role" required>
            <option value="">-- Select Role --</option>
            <option value="admin">Admin</option>
            <option value="hospital">Hospital</option>
            <option value="bloodbank">Blood Bank</option>
        </select>
        <button type="submit" class="btn">Login</button>
        <div class="alert">{error}</div>
    </form>
    '''.format(error=error)
    return render_template_string(base_template, title="Login", content=form_html)

@app.route('/dashboard/<role>', methods=['GET', 'POST'])
def dashboard(role):
    if 'role' not in session or session['role'] != role:
        return redirect(url_for('login'))

    # --- ADMIN DASHBOARD ---
    if role == "admin":
        donor_list = "<ul>"
        for d in donors:
            donor_list += f"<li>{d['name']} | {d['blood_group']} | {d['organ_pledge']} | {d['location']} | {d['contact']}</li>"
        donor_list += "</ul>" if donors else "<p>No donors yet.</p>"

        recipient_list = "<ul>"
        for r in recipients:
            recipient_list += f"<li>{r}</li>"
        recipient_list += "</ul>" if recipients else "<p>No recipient requests yet.</p>"

        content = f"""
        <h2>Admin Dashboard</h2>
        <p>Welcome, {session['user']}!</p>
        <h3>Registered Donors</h3>
        {donor_list}
        <h3>Recipient Requests</h3>
        {recipient_list}
        """

    # --- HOSPITAL DASHBOARD ---
    elif role == "hospital":
        if request.method == "POST":
            bg = request.form.get("blood_group")
            organ = request.form.get("organ_type")
            matches = [d for d in donors if (bg == "" or d["blood_group"] == bg) and (organ == "" or d["organ_pledge"] == organ)]
            match_html = "<ul>" + "".join([f"<li>{m['name']} | {m['blood_group']} | {m['organ_pledge']} | {m['location']} | {m['contact']}</li>" for m in matches]) + "</ul>" if matches else "<p>No matches found.</p>"
        else:
            match_html = ""

        content = f"""
        <h2>Hospital Dashboard</h2>
        <p>Welcome, {session['user']}!</p>
        <h3>Search Donors</h3>
        <form method="post">
            <label>Blood Group:</label>
            <select name="blood_group">
                <option value="">Any</option>
                <option value="A+">A+</option><option value="A-">A-</option>
                <option value="B+">B+</option><option value="B-">B-</option>
                <option value="O+">O+</option><option value="O-">O-</option>
                <option value="AB+">AB+</option><option value="AB-">AB-</option>
            </select>
            <label>Organ:</label>
            <select name="organ_type">
                <option value="">Any</option>
                <option value="Kidney">Kidney</option>
                <option value="Liver">Liver</option>
                <option value="Heart">Heart</option>
                <option value="Lungs">Lungs</option>
                <option value="Pancreas">Pancreas</option>
            </select>
            <button type="submit" class="btn">Search</button>
        </form>
        {match_html}
        """

    # --- BLOOD BANK DASHBOARD ---
    elif role == "bloodbank":
        if "stock" not in session:
            session["stock"] = {}
        if request.method == "POST":
            bg = request.form.get("blood_group")
            units = int(request.form.get("units", 0))
            session["stock"][bg] = session["stock"].get(bg, 0) + units

        stock_html = "<ul>" + "".join([f"<li>{bg}: {u} units</li>" for bg, u in session["stock"].items()]) + "</ul>" if session["stock"] else "<p>No stock added yet.</p>"

        content = f"""
        <h2>Blood Bank Dashboard</h2>
        <p>Welcome, {session['user']}!</p>
        <h3>Update Stock</h3>
        <form method="post">
            <label>Blood Group:</label>
            <input name="blood_group" required>
            <label>Units:</label>
            <input type="number" name="units" required>
            <button type="submit" class="btn">Add</button>
        </form>
        <h3>Current Stock</h3>
        {stock_html}
        <h3>Official Blood Bank Links</h3>
        <ul>
            <li><a href="https://www.eraktkosh.mohfw.gov.in" target="_blank">e-RaktKosh (Govt of India)</a></li>
            <li><a href="https://www.indianredcross.org/ircs/bloodbank" target="_blank">Indian Red Cross</a></li>
            <li><a href="https://www.naco.gov.in/blood-banks" target="_blank">NACO Directory</a></li>
        </ul>
        """

    else:
        content = "<p>Invalid role</p>"

    return render_template_string(base_template, title=f"{role.capitalize()} Dashboard", content=content)


# Logout route
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
