from flask import Flask, render_template, request, redirect, url_for, flash
import pickle
import os

app = Flask(__name__)
app.secret_key = "supersecretkey" # Required for flash messages
model = pickle.load(open("model.pkl", "rb"))

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")

@app.route('/send_message', methods=['POST'])
def send_message():
    name = request.form['name']
    email = request.form['email']
    message = request.form['message']
    
    # Save to file
    with open("messages.txt", "a") as f:
        f.write(f"Name: {name}\nEmail: {email}\nMessage: {message}\n-------------------\n")
    
    flash("Message sent successfully! We will contact you soon.")
    return redirect(url_for('contact'))

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'GET':
        return redirect(url_for('home'))

    area = float(request.form['area'])
    rooms = int(request.form['rooms'])

    prediction = model.predict([[area, rooms]])
    price = int(prediction[0])

    
    # Custom Indian Numbering Format logic
    s = str(price)
    if len(s) > 3:
        formatted_price = s[:-3]
        formatted_price = ",".join([formatted_price[max(i-2, 0):i] for i in range(len(formatted_price), 0, -2)][::-1])
        formatted_price = formatted_price + "," + s[-3:]
    else:
        formatted_price = s

    city = request.form['city']
    locality = request.form['locality']
    location = f"{locality}, {city}"

    # Future Value Projection (ROI Calculation)
    # Assuming conservative 7% annual appreciation for Indian Metro Cities
    growth_rate = 0.07
    price_5yr_val = int(price * ((1 + growth_rate) ** 5))
    price_10yr_val = int(price * ((1 + growth_rate) ** 10))

    # EMI Calculation (Standard Home Loan: 8.5% for 20 Years)
    P = price
    R = 8.5 / 12 / 100 # Monthly Interest Rate
    N = 20 * 12 # Tenure in Months
    emi_val = int((P * R * ((1 + R)**N)) / (((1 + R)**N) - 1))

    # Format Future Prices & EMI
    def format_indian(num):
        s = str(num)
        if len(s) > 3:
            formatted = s[:-3]
            formatted = ",".join([formatted[max(i-2, 0):i] for i in range(len(formatted), 0, -2)][::-1])
            formatted = formatted + "," + s[-3:]
            return formatted
        else:
            return s

    price_5yr = format_indian(price_5yr_val)
    price_10yr = format_indian(price_10yr_val)
    emi = format_indian(emi_val)

    return render_template("index.html", 
                         prediction_text=f"Predicted House Price: ₹ {formatted_price}", 
                         price=formatted_price, 
                         location=location,
                         price_5yr=price_5yr,
                         price_10yr=price_10yr,
                         emi=emi)

if __name__ == "__main__":
    app.run(debug=True, port=5001)

