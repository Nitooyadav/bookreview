from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import requests

from database import init_db, db  
from model import User           
app = Flask(__name__)
app.secret_key = "8600479086"

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
init_db(app)

# signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    message = ""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if email and password:
            if User.query.filter_by(email=email).first():
                message = "Email already exists!"
            else:
                hashed_password = generate_password_hash(password)
                new_user = User(email=email, password=hashed_password)
                db.session.add(new_user)
                db.session.commit()
                return redirect(url_for("login"))
        else:
            message = "Please fill out all fields."
    return render_template("signup.html", message=message)

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if email and password:
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                session["user"] = email
                return redirect(url_for("index"))
            else:
                message = "Invalid email or password!"
        else:
            message = "Please fill out all fields."
    return render_template("login.html", message=message)

#  LOGOUT
@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# BOOK SEARCH
GOOGLE_BOOKS_API_URL = "https://www.googleapis.com/books/v1/volumes"

def fetch_books(query, max_results=10):
    books = []
    params = {'q': query, 'maxResults': max_results}
    response = requests.get(GOOGLE_BOOKS_API_URL, params=params)
    if response.status_code == 200:
        data = response.json()
        for item in data.get('items', []):
            volume = item.get('volumeInfo', {})
            sale_info = item.get('saleInfo', {})

            title = volume.get('title', 'N/A')
            authors = ', '.join(volume.get('authors', ['N/A']))
            description = volume.get('description', 'No description')
            rating = volume.get('averageRating', 0)
            thumbnail = volume.get('imageLinks', {}).get('thumbnail', '')

            price = 'N/A'
            list_price = sale_info.get('listPrice')
            retail_price = sale_info.get('retailPrice')
            if retail_price:
                price = f"{retail_price.get('amount')} {retail_price.get('currencyCode')}"
            elif list_price:
                price = f"{list_price.get('amount')} {list_price.get('currencyCode')}"

            books.append({
                'title': title,
                'authors': authors,
                'description': description,
                'rating': rating,
                'price': price,
                'buy_link': sale_info.get('buyLink', ''),
                'thumbnail': thumbnail
            })
    return books

@app.route('/', methods=['GET', 'POST'])
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    query = ''
    show_all = False

    if request.method == "POST":
        query = request.form.get('search')
        show_all = request.form.get('show_all')

    if show_all or not query:
        query = "bestsellers"

    books = fetch_books(query)
    return render_template('bookindex.html', books=books, query=query)

# ----------------- BOOK DETAIL PAGE -----------------
@app.route('/book/<title>')
def book_detail(title):
    if "user" not in session:
        return redirect(url_for("login"))

    # Fetch books with the title query
    books = fetch_books(title, max_results=5)  # small search to find exact match
    book = next((b for b in books if b['title'].lower() == title.lower()), None)

    if not book:
        return "Book not found", 404

    return render_template('book_detail.html', book=book)

if __name__ == '__main__':
    app.run(debug=True)
