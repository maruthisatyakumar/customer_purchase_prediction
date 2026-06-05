from flask import Flask, render_template, request, redirect, session
import sqlite3
import numpy as np
import joblib

app = Flask(__name__)
app.secret_key = "secret123"

# Load ML Model
model = joblib.load("purchase_model.pkl")
scaler = joblib.load("scaler.pkl")

# -----------------------------
# Home Page
# -----------------------------
@app.route('/')
def home():
    return render_template('index.html')

# -----------------------------
# Register
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('customer.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username,email,password) VALUES (?,?,?)",
            (username, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')
# -----------------------------
# Login
# -----------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    error = None

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('customer.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = user[1]
            return redirect('/dashboard')

        else:
            error = "Invalid Email or Password"

    return render_template(
        'login.html',
        error=error
    )
# -----------------------------
# Logout
# -----------------------------
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')

# -----------------------------
# Dashboard
# -----------------------------
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('customer.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM predictions WHERE category='High Potential Customer'"
    )
    high_customers = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM predictions WHERE category='Low Potential Customer'"
    )
    low_customers = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_predictions=total_predictions,
        high_customers=high_customers,
        low_customers=low_customers
    )
# -----------------------------
# Predict
# -----------------------------
@app.route('/predict', methods=['POST'])
def predict():

    age = int(request.form['Age'])
    income = int(request.form['Income'])
    pages = int(request.form['Pages_Visited'])
    time_spent = int(request.form['Time_Spent_Minutes'])
    cart = int(request.form['Cart_Activity'])

    user_data = np.array([[
        age,
        income,
        pages,
        time_spent,
        cart
    ]])

    # Scale Data
    user_data = scaler.transform(user_data)

    # Predict
    prediction = model.predict(user_data)

    if prediction[0] == 1:
        result = 'Likely To Purchase'
        category = 'High Potential Customer'
        recommendation = 'Premium Products'
    else:
        result = 'Not Likely To Purchase'
        category = 'Low Potential Customer'
        recommendation = 'Discount Products'

    # Save To Database
    conn = sqlite3.connect('customer.db')
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO predictions (
            age,
            income,
            pages_visited,
            time_spent,
            cart_activity,
            prediction,
            category
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            age,
            income,
            pages,
            time_spent,
            cart,
            result,
            category
        )
    )

    conn.commit()
    conn.close()

    return render_template(
        'result.html',
        prediction=result,
        category=category,
        recommendation=recommendation
    )

# -----------------------------
# Run Server
# -----------------------------
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)