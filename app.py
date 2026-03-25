from flask import Flask, render_template, request, send_from_directory, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin(
    username TEXT,
    password TEXT
)
""")

# Default admin (sirf 1 baar insert hoga)
from flask import Flask, render_template, request, send_from_directory, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin(
    username TEXT,
    password TEXT
)
""")

# Default admin (sirf 1 baar insert hoga)
cursor.execute("SELECT * FROM admin")
if not cursor.fetchone():
    cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", "1234"))

conn.commit()
conn.close()

# Upload folder setup
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username'].strip()
        password = request.form['password'].strip()

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()
        if user:
            session['logged_in'] = True
            return redirect('/admin')
        else:
            return "Invalid Credentials"
        

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/login')


# ---------------- REPORT PAGE ----------------
@app.route('/report')
def report():
    return render_template("report.html")


# ---------------- SUBMIT ----------------
@app.route('/submit', methods=['POST'])
def submit():

    description = request.form['description']
    latitude = request.form['latitude']
    longitude = request.form['longitude']
    image = request.files['image']

    image_name = ""

    if image and image.filename != "":
        image_name = image.filename
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_name)
        image.save(image_path)

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints(
        id INTEGER PRIMARY KEY,
        description TEXT,
        image TEXT,
        latitude TEXT,
        longitude TEXT,
        status TEXT
    )
    """)

    cursor.execute(
        "INSERT INTO complaints(description,image,latitude,longitude,status) VALUES(?,?,?,?,?)",
        (description, image_name, latitude, longitude, "Pending")
    )

    conn.commit()
    conn.close()

    return render_template("success.html")


# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # 🔥 IMPORTANT FIX (missing part)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints(
        id INTEGER PRIMARY KEY,
        description TEXT,
        image TEXT,
        latitude TEXT,
        longitude TEXT,
        status TEXT
    )
    """)

    # All complaints
    cursor.execute("SELECT * FROM complaints")
    data = cursor.fetchall()

    total = len(data)

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'")
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'")
    resolved = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        complaints=data,
        total=total,
        pending=pending,
        resolved=resolved
    )

# ---------------- IMAGE SHOW ----------------
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ---------------- RESOLVE ----------------
@app.route('/resolve/<int:id>')
def resolve(id):

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect('/admin')

@app.route('/change-password', methods=['GET', 'POST'])
def change_password():

    if not session.get('logged_in'):
        return redirect('/login')

    if request.method == 'POST':
        new_password = request.form['new_password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM admin")
        cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", new_password))
        
        #cursor.execute("UPDATE admin SET password=?", (new_password,))
        conn.commit()
        conn.close()

        return "Password Updated Successfully"

    return render_template("change_password.html")

@app.route('/delete/<int:id>')
def delete(id):

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM complaints WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect('/admin')

# ---------------- RUN ----------------
cursor.execute("SELECT * FROM admin WHERE username='admin'")
if not cursor.fetchone():
    cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", "1234"))
    
conn.commit()
conn.close()

# Upload folder setup
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username'].strip()
        password = request.form['password'].strip()

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()
        if user:
            session['logged_in'] = True
            return redirect('/admin')
        else:
            return "Invalid Credentials"
        

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/login')


# ---------------- REPORT PAGE ----------------
@app.route('/report')
def report():
    return render_template("report.html")


# ---------------- SUBMIT ----------------
@app.route('/submit', methods=['POST'])
def submit():

    description = request.form['description']
    latitude = request.form['latitude']
    longitude = request.form['longitude']
    image = request.files['image']

    image_name = ""

    if image and image.filename != "":
        image_name = image.filename
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_name)
        image.save(image_path)

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints(
        id INTEGER PRIMARY KEY,
        description TEXT,
        image TEXT,
        latitude TEXT,
        longitude TEXT,
        status TEXT
    )
    """)

    cursor.execute(
        "INSERT INTO complaints(description,image,latitude,longitude,status) VALUES(?,?,?,?,?)",
        (description, image_name, latitude, longitude, "Pending")
    )

    conn.commit()
    conn.close()

    return render_template("success.html")


# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # 🔥 IMPORTANT FIX (missing part)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints(
        id INTEGER PRIMARY KEY,
        description TEXT,
        image TEXT,
        latitude TEXT,
        longitude TEXT,
        status TEXT
    )
    """)

    # All complaints
    cursor.execute("SELECT * FROM complaints")
    data = cursor.fetchall()

    total = len(data)

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'")
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'")
    resolved = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        complaints=data,
        total=total,
        pending=pending,
        resolved=resolved
    )

# ---------------- IMAGE SHOW ----------------
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ---------------- RESOLVE ----------------
@app.route('/resolve/<int:id>')
def resolve(id):

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect('/admin')

@app.route('/change-password', methods=['GET', 'POST'])
def change_password():

    if not session.get('logged_in'):
        return redirect('/login')

    if request.method == 'POST':
        new_password = request.form['new_password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM admin")
        cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", new_password))
        
        #cursor.execute("UPDATE admin SET password=?", (new_password,))
        conn.commit()
        conn.close()

        return "Password Updated Successfully"

    return render_template("change_password.html")

@app.route('/delete/<int:id>')
def delete(id):

    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM complaints WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect('/admin')

# ---------------- RUN ----------------

    