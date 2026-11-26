# ==========================================================
# חנות ספרים - גרסת API עם Flask (פרויקט 4.12)
# השרת קורא ספרים מקובץ CSV ומחכה לבקשות דרך כתובות (routes).
# כל תשובה חוזרת בפורמט JSON.
#
# הכתובות:
#   GET  /books            - כל הספרים
#   GET  /search?q=dune    - חיפוש לפי שם / סופר / ז'אנר
#   GET  /cart             - מה יש בעגלה
#   POST /cart             - הוספת ספר לעגלה  (שולחים: {"book_id": 7})
#   POST /checkout         - תשלום וריקון העגלה
# ==========================================================

import csv
from flask import Flask, jsonify, request  # pip install flask

app = Flask(__name__)  # יוצרים את אפליקציית השרת

BOOKS_FILE = "books.csv"
books = []  # כל הספרים (משתנה גלובלי, נטען פעם אחת כשהשרת עולה)
cart = []   # העגלה


# ==========================================================
# פונקציות נתונים - אותן פונקציות כמו בגרסה המקומית
# ==========================================================

def load_books():
    """קוראת את books.csv לתוך הרשימה הגלובלית books."""
    books.clear()
    try:
        with open(BOOKS_FILE, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                row["id"] = int(row["id"])
                row["price"] = float(row["price"])
                books.append(row)
    except FileNotFoundError:
        print(f"File '{BOOKS_FILE}' not found.")


def search_books(keyword):
    """מחזירה ספרים שהמילה מופיעה בשם, בסופר או בז'אנר שלהם."""
    keyword = keyword.lower()
    return [book for book in books
            if keyword in book["title"].lower()
            or keyword in book["author"].lower()
            or keyword in book["genre"].lower()]


def find_book_by_id(book_id):
    """מחזירה את הספר עם ה-id, או None אם אין כזה."""
    for book in books:
        if book["id"] == book_id:
            return book
    return None


# ==========================================================
# Routes - הכתובות שהשרת עונה עליהן
# ==========================================================

@app.route("/books")  # ברירת המחדל היא GET = "תביא לי מידע"
def get_books():
    return jsonify(books)  # jsonify הופך רשימה/מילון לתשובת JSON


@app.route("/search")
def search():
    # request.args = מה שמופיע בכתובת אחרי סימן השאלה, למשל /search?q=dune
    # אם אין q, מקבלים מחרוזת ריקה ואז כל הספרים מתאימים
    keyword = request.args.get("q", "")
    return jsonify(search_books(keyword))


@app.route("/cart", methods=["GET"])
def view_cart():
    total = sum(book["price"] for book in cart)
    return jsonify({"items": cart, "total": round(total, 2)})


@app.route("/cart", methods=["POST"])  # POST = "אני שולחת לך מידע לשמור"
def add_to_cart():
    # request.get_json() = גוף הבקשה שהלקוח שלח, למשל {"book_id": 7}
    data = request.get_json(silent=True) or {}
    try:
        book_id = int(data["book_id"])
    except (KeyError, ValueError, TypeError):
        # 400 = הבקשה לא תקינה (חסר book_id או שהוא לא מספר)
        return jsonify({"error": "Please send a valid book_id"}), 400

    book = find_book_by_id(book_id)
    if book is None:
        # 404 = לא נמצא
        return jsonify({"error": "Book not found"}), 404

    cart.append(book)
    # 201 = נוצר משהו חדש (ספר נוסף לעגלה)
    return jsonify({"message": "Book added to cart", "book": book}), 201


@app.route("/checkout", methods=["POST"])
def checkout_cart():
    if not cart:
        return jsonify({"error": "Cart is empty"}), 400
    total = round(sum(book["price"] for book in cart), 2)
    count = len(cart)
    cart.clear()  # מרוקנים את העגלה אחרי התשלום
    return jsonify({"message": "Thank you for your purchase!",
                    "items": count, "total": total})


# ==========================================================
# הפעלת השרת
# ==========================================================

if __name__ == "__main__":
    load_books()
    print(f"Loaded {len(books)} books")
    # debug=True: השרת מתעדכן לבד כששומרים את הקובץ ומראה שגיאות מפורטות
    app.run(host="0.0.0.0", port=5000, debug=True)
