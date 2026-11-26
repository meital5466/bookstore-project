# ==========================================================
# חנות ספרים מקומית - Local BookStore
# התוכנית קוראת ספרים מקובץ CSV, מאפשרת לחפש ספרים,
# להוסיף אותם לעגלה, לצפות בעגלה ולבצע תשלום.
# ==========================================================

import csv  # ספרייה מובנית לקריאה וכתיבה של קבצי CSV

BOOKS_FILE = "books.csv"  # שם הקובץ שבו שמורים הספרים


# ==========================================================
# פונקציות נתונים - עושות את "העבודה", בלי להדפיס למשתמש
# ==========================================================

def load_books(filename):
    """קוראת את קובץ ה-CSV ומחזירה רשימה של ספרים (כל ספר הוא מילון)."""
    books = []
    try:
        # with סוגר את הקובץ לבד בסוף. encoding כדי שגם עברית תעבוד
        with open(filename, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)  # כל שורה הופכת למילון לפי הכותרות
            for row in reader:
                # ב-CSV הכול טקסט, אז ממירים id למספר שלם ומחיר למספר עשרוני
                row["id"] = int(row["id"])
                row["price"] = float(row["price"])
                books.append(row)
    except FileNotFoundError:
        # אם הקובץ לא קיים - לא קורסים, אלא מודיעים ומחזירים רשימה ריקה
        print(f"File '{filename}' not found.")
    return books


def search_books(books, query):
    """מחפשת ספרים שהטקסט מופיע בשם, בסופר או בז'אנר שלהם."""
    query = query.lower()  # אותיות קטנות, כדי ש-"dune" ימצא גם "Dune"
    results = []
    for book in books:
        if (query in book["title"].lower()
                or query in book["author"].lower()
                or query in book["genre"].lower()):
            results.append(book)
    return results


def find_book_by_id(books, book_id):
    """מחזירה את הספר עם ה-id המבוקש, או None אם אין כזה."""
    for book in books:
        if book["id"] == book_id:
            return book
    return None


def add_to_cart(book_id, cart):
    """מוסיפה ספר לעגלה. מחזירה True אם הצליח, False אם הספר לא נמצא."""
    book = find_book_by_id(books, book_id)
    if book is None:
        return False
    cart.append(book)
    return True


def cart_total(cart):
    """מחשבת את הסכום הכולל של העגלה."""
    return sum(book["price"] for book in cart)


def print_book(book):
    """מדפיסה ספר אחד בשורה מסודרת."""
    print(f"  [{book['id']}] {book['title']} - {book['author']} "
          f"({book['genre']}) - {book['price']:.2f} ILS")


# ==========================================================
# פונקציות תפריט - מדברות עם המשתמש (קלט והדפסות)
# ==========================================================

def menu():
    """התפריט הראשי. רץ בלולאה עד שהמשתמש בוחר לצאת."""
    while True:
        print("\n===== Book Store =====")
        print("1. Search books")
        print("2. Add book to cart")
        print("3. View cart")
        print("4. Checkout")
        print("5. Exit")
        choice = input("> ")

        # לפי הבחירה קוראים לפונקציה המתאימה
        if choice == "1":
            search_menu()
        elif choice == "2":
            add_to_cart_menu()
        elif choice == "3":
            view_cart_menu()
        elif choice == "4":
            checkout_menu()
        elif choice == "5":
            print("Goodbye!")
            break  # יציאה מהלולאה = סוף התוכנית
        else:
            print("Invalid choice, try again")


def search_menu():
    """מבקשת מילת חיפוש ומציגה את התוצאות."""
    query = input("Search (title / author / genre), or Enter to show all: ")
    # אם לחצו רק Enter - מציגים את כל הספרים
    results = search_books(books, query) if query else books
    if results:
        print(f"Found {len(results)} book(s):")
        for book in results:
            print_book(book)
    else:
        print("No books found")


def add_to_cart_menu():
    """מבקשת id של ספר ומוסיפה אותו לעגלה (זו הפונקציה מהסרטון)."""
    print("Enter book ID to add to cart, or press Enter to go back")
    choice = input("> ")
    if choice:  # מחרוזת ריקה = False, כלומר לחצו רק Enter
        try:
            book_id = int(choice)  # אם הקלידו אותיות - תיזרק ValueError
            if add_to_cart(book_id, cart):
                print("Book added to cart")
            else:
                print("Book not found")
        except ValueError:
            print("Invalid input")
    else:
        pass  # לא עושים כלום, חוזרים לתפריט


def view_cart_menu():
    """מציגה את מה שיש בעגלה ואת הסכום."""
    if not cart:  # רשימה ריקה = False
        print("Your cart is empty")
        return
    print("Your cart:")
    for book in cart:
        print_book(book)
    print(f"Total: {cart_total(cart):.2f} ILS")


def checkout_menu():
    """מציגה סיכום, מבקשת אישור ומרוקנת את העגלה."""
    if not cart:
        print("Your cart is empty, nothing to checkout")
        return
    view_cart_menu()
    confirm = input("Confirm purchase? (y/n): ")
    if confirm.lower() == "y":
        print(f"Thank you! You paid {cart_total(cart):.2f} ILS")
        cart.clear()  # מרוקנים את העגלה אחרי התשלום
    else:
        print("Checkout cancelled")


# ==========================================================
# הפעלת התוכנית
# ==========================================================

# הקוד כאן רץ רק כשמריצים את הקובץ ישירות (ולא כשמייבאים אותו)
if __name__ == "__main__":
    books = load_books(BOOKS_FILE)  # טוענים את הספרים לזיכרון פעם אחת
    cart = []                       # העגלה מתחילה ריקה
    print(f"Loaded {len(books)} books")
    menu()
