# ==========================================================
# לקוח לחנות הספרים - מדבר עם השרת (app.py) דרך ה-API
# אותו תפריט כמו בגרסה המקומית, אבל במקום לקרוא את הקובץ
# בעצמו, הוא שולח בקשות לשרת ומקבל תשובות ב-JSON.
#
# קודם מריצים את app.py בטרמינל אחד, ואז את הקובץ הזה בטרמינל שני.
# ==========================================================

import requests  # pip install requests

BASE_URL = "http://127.0.0.1:5000"  # הכתובת של השרת שלנו (המחשב הזה, פורט 5000)


def print_book(book):
    print(f"  [{book['id']}] {book['title']} - {book['author']} "
          f"({book['genre']}) - {book['price']:.2f} ILS")


def search_menu():
    query = input("Search (title / author / genre), or Enter to show all: ")
    # params הופך ל- ?q=... בסוף הכתובת
    response = requests.get(f"{BASE_URL}/search", params={"q": query})
    results = response.json()  # הופכים את תשובת ה-JSON לרשימה של פייתון
    if results:
        print(f"Found {len(results)} book(s):")
        for book in results:
            print_book(book)
    else:
        print("No books found")


def add_to_cart_menu():
    choice = input("Enter book ID to add to cart, or press Enter to go back: ")
    if not choice:
        return
    # json= שולח את המילון כגוף הבקשה בפורמט JSON
    response = requests.post(f"{BASE_URL}/cart", json={"book_id": choice})
    data = response.json()
    # status_code = קוד התשובה: 201 הצליח, 400/404 שגיאה
    if response.status_code == 201:
        print(data["message"])
    else:
        print(data["error"])


def view_cart_menu():
    data = requests.get(f"{BASE_URL}/cart").json()
    if not data["items"]:
        print("Your cart is empty")
        return
    print("Your cart:")
    for book in data["items"]:
        print_book(book)
    print(f"Total: {data['total']:.2f} ILS")


def checkout_menu():
    view_cart_menu()
    if input("Confirm purchase? (y/n): ").lower() != "y":
        print("Checkout cancelled")
        return
    response = requests.post(f"{BASE_URL}/checkout")
    data = response.json()
    if response.status_code == 200:
        print(f"{data['message']} You paid {data['total']:.2f} ILS")
    else:
        print(data["error"])


def menu():
    while True:
        print("\n===== Book Store (API) =====")
        print("1. Search books")
        print("2. Add book to cart")
        print("3. View cart")
        print("4. Checkout")
        print("5. Exit")
        choice = input("> ")
        try:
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
                break
            else:
                print("Invalid choice, try again")
        except requests.exceptions.ConnectionError:
            # קורה כשהשרת לא רץ
            print("Can't connect to the server. Did you run app.py?")


if __name__ == "__main__":
    menu()
