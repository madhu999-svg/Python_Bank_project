import mysql.connector
from datetime import date
db = mysql.connector.connect(
    host="localhost",
    user="root",   
    password="root123",   
    database="restaurant_db"
)

if db.is_connected():
    print("✅ Connected to MySQL Database")
cursor = db.cursor()


def admin_login():
    username = input("Enter Admin Username: ")
    password = input("Enter Admin Password: ")
    cursor.execute("SELECT * FROM Admins WHERE username=%s AND password=%s", (username, password))
    if cursor.fetchone():
        print("Login Successful ✅")
        admin_menu()
    else:
        print("Invalid Credentials ❌")

def admin_menu():
    while True:
        print("\n--- Admin Menu ---")
        print("1. Add Menu")
        print("2. Delete Menu")
        print("3. Modify Menu")
        print("4. View Orders")
        print("5. Day-wise Profit")
        print("6. Logout")
        choice = input("Enter choice: ")

        if choice == "1":
            add_menu()
        elif choice == "2":
            delete_menu()
        elif choice == "3":
            modify_menu()
        elif choice == "4":
            view_orders()
        elif choice == "5":
            daywise_profit()
        elif choice == "6":   
            break

def add_menu():
    item_name = input("Enter Item Name: ")
    category = input("Enter Category: ")
    price = float(input("Enter Price: "))
    cursor.execute("INSERT INTO Menu (item_name, category, price) VALUES (%s, %s, %s)", 
                   (item_name, category, price))
    db.commit()
    print("Item Added ✅")

def delete_menu():
    cursor.execute("SELECT * FROM Menu")
    for row in cursor.fetchall():
        print(row)
    item_id = int(input("Enter Item ID to Delete: "))
    cursor.execute("DELETE FROM Menu WHERE item_id=%s", (item_id,))
    db.commit()
    print("Item Deleted ✅")

def modify_menu():
    cursor.execute("SELECT * FROM Menu")
    for row in cursor.fetchall():
        print(row)
    item_id = int(input("Enter Item ID to Modify: "))
    new_name = input("Enter New Name: ")
    new_price = float(input("Enter New Price: "))
    cursor.execute("UPDATE Menu SET item_name=%s, price=%s WHERE item_id=%s", 
                   (new_name, new_price, item_id))
    db.commit()
    print("Item Updated ✅")

def view_orders():
    cursor.execute("SELECT * FROM Orders")
    for row in cursor.fetchall():
        print(row)

def daywise_profit():         
    query = """
    SELECT DATE(order_date) AS order_day, SUM(Menu.price * OrderDetails.quantity) AS total_profit
    FROM Orders
    JOIN OrderDetails ON Orders.order_id = OrderDetails.order_id
    JOIN Menu ON OrderDetails.item_id = Menu.item_id
    GROUP BY order_day;
    """
    cursor.execute(query)
    for row in cursor.fetchall():
        print("Date:", row[0], " Profit: ₹", row[1])



def user_register():
    print("\n--- User Registration ---")
    name = input("Enter Your Name: ")
    mobile = input("Enter Your Mobile Number: ")
    password = input("Create Password: ")

    cursor.execute("SELECT * FROM Users WHERE mobile=%s", (mobile,))
    if cursor.fetchone():
        print("⚠️ User already exists! Please login instead.")
        return

    cursor.execute("INSERT INTO Users (name, mobile, password) VALUES (%s, %s, %s)", 
                   (name, mobile, password))
    db.commit()
    print("✅ Registration Successful! Please login to continue.")

def user_login():
    print("\n--- User Login ---")
    mobile = input("Enter Mobile Number: ")
    password = input("Enter Password: ")

    cursor.execute("SELECT user_id, name FROM Users WHERE mobile=%s AND password=%s", 
                   (mobile, password))
    user = cursor.fetchone()

    if user:
        user_id, name = user
        print(f"✅ Welcome {name}!")
        user_menu(user_id, name)
    else:
        print("❌ Invalid credentials. Try again or Register.")

def user_menu(user_id, name):
    cart = []  
    while True:
        print(f"\n--- User Menu ({name}) ---")
        print("1. View Menu")
        print("2. Add to Cart")
        print("3. View Bill & Checkout")
        print("4. Logout")
        choice = input("Enter choice: ")

        if choice == "1":
            cursor.execute("SELECT * FROM Menu")
            for row in cursor.fetchall():
                print(row)
        elif choice == "2":
            add_to_cart(cart)
        elif choice == "3":
            view_bill(cart, user_id, name)
        elif choice == "4":
            break  

def add_to_cart(cart):
    cursor.execute("SELECT * FROM Menu")
    for row in cursor.fetchall():
        print(row)
    item_id = int(input("Enter Item ID to Add: "))
    qty = int(input("Enter Quantity: "))
    cart.append((item_id, qty))
    print("Item Added to Cart ✅")

def view_bill(cart, user_id, name):
    if not cart:
        print("Cart is empty ❌")
        return

    total = 0
    print("\n--- Itemized Bill ---")
    for item_id, qty in cart:
        cursor.execute("SELECT item_name, price FROM Menu WHERE item_id=%s", (item_id,))
        item = cursor.fetchone()
        if item:
            item_name, price = item
            cost = price * qty
            total += cost
            print(f"{item_name} x {qty} = ₹{cost}")
    
    print(f"\nDear Customer: {name}")
    print("Total Bill = ₹", total)

    # Save order in DB
    cursor.execute("INSERT INTO Orders (user_id) VALUES (%s)", (user_id,))
    db.commit()
    order_id = cursor.lastrowid

    for item_id, qty in cart:
        cursor.execute("INSERT INTO OrderDetails (order_id, item_id, quantity) VALUES (%s, %s, %s)",
                       (order_id, item_id, qty))
    db.commit()
    print("Order Placed Successfully ✅")
    cart.clear()

#main
while True:
    print("\nRestaurant Management System")
    print("1. Admin Login")
    print("2. User Registration")
    print("3. User Login")
    print("4. Exit")
    option = input("Enter choice: ")
    if option == "1":
        admin_login()
    elif option == "2":
        user_register()
    elif option == "3":
        user_login()
    elif option == "4":
        break
