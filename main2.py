import sqlite3
import tkinter as tk
from tkinter import messagebox

# ---------------- DATABASE ----------------
var = sqlite3.connect("dominos1.db")
cor = var.cursor()

cor.execute("""
CREATE TABLE IF NOT EXISTS CUSTOMER (
    CNAME TEXT PRIMARY KEY,
    PASSWORD TEXT,
    MAILID TEXT,
    MOBILENUM INTEGER
)
""")

cor.execute("""
CREATE TABLE IF NOT EXISTS PURCHASE (
    CNAME TEXT,
    CARTVALUE INTEGER
)
""")

var.commit()

# ---------------- MENU (UNCHANGED) ----------------
menu_items = {
    "Veg": {
        "Margherita Pizza": 99,
        "Cheese n Corn Pizza": 169,
        "Peppy Paneer Pizza": 229,
        "Paneer Makhani Pizza": 249,
        "Veg Extravaganza Pizza": 299,
        "Farmhouse Pizza": 289,
        "Veggie Paradise Pizza": 259,
    },
    "Non-Veg": {
        "Barbeque Chicken Pizza": 599
    }
}

# ---------------- APP ----------------
class Dominos:
    data = {}
    food_items = None
    cart_value = 0
    username = None

    def __init__(self, root):
        self.root = root
        self.root.title("Dominos App")
        self.login_screen()

    # -------- LOGIN --------
    def login_screen(self):
        self.clear()

        tk.Label(self.root, text="LOGIN", font=("Arial", 16, "bold")).pack(pady=5)

        tk.Label(self.root, text="Username").pack()
        self.l_user = tk.Entry(self.root)
        self.l_user.pack()

        tk.Label(self.root, text="Password").pack()
        self.l_pass = tk.Entry(self.root, show="*")
        self.l_pass.pack()

        tk.Button(self.root, text="LOGIN", command=self.login).pack(pady=5)
        tk.Button(self.root, text="SIGNUP", command=self.signup_screen).pack()

    def login(self):
        name = self.l_user.get()
        password = self.l_pass.get()

        result = cor.execute(
            "SELECT CNAME FROM CUSTOMER WHERE CNAME=? AND PASSWORD=?",
            (name, password)
        ).fetchone()

        if result:
            Dominos.username = name
            self.menu()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

    # -------- SIGNUP --------
    def signup_screen(self):
        self.clear()

        tk.Label(self.root, text="SIGNUP", font=("Arial", 16, "bold")).pack(pady=5)

        tk.Label(self.root, text="Username").pack()
        self.s_user = tk.Entry(self.root)
        self.s_user.pack()

        tk.Label(self.root, text="Password").pack()
        self.s_pass = tk.Entry(self.root, show="*")
        self.s_pass.pack()

        tk.Label(self.root, text="Email").pack()
        self.s_mail = tk.Entry(self.root)
        self.s_mail.pack()

        tk.Label(self.root, text="Mobile Number").pack()
        self.s_mob = tk.Entry(self.root)
        self.s_mob.pack()

        tk.Button(self.root, text="CREATE ACCOUNT", command=self.signup).pack(pady=5)
        tk.Button(self.root, text="BACK", command=self.login_screen).pack()

    def signup(self):
        try:
            cor.execute(
                "INSERT INTO CUSTOMER VALUES (?,?,?,?)",
                (
                    self.s_user.get(),
                    self.s_pass.get(),
                    self.s_mail.get(),
                    int(self.s_mob.get())
                )
            )
            var.commit()
            messagebox.showinfo("Success", "Signup Successful")
            self.login_screen()
        except:
            messagebox.showerror("Error", "Username already exists")

    # -------- MENU --------
    def menu(self):
        self.clear()

        tk.Label(self.root, text="MENU", font=("Arial", 16, "bold")).pack(pady=5)

        tk.Button(self.root, text="VEG",
                  width=25,
                  command=lambda: self.show_items("Veg")).pack(pady=2)

        tk.Button(self.root, text="NON-VEG",
                  width=25,
                  command=lambda: self.show_items("Non-Veg")).pack(pady=2)

        tk.Button(self.root, text="VIEW CART",
                  width=25,
                  command=self.cart).pack(pady=10)

    # -------- SHOW ITEMS --------
    def show_items(self, category):
        Dominos.food_items = category
        self.clear()

        tk.Label(self.root,
                 text=f"{category} ITEMS",
                 font=("Arial", 16, "bold")).pack(pady=5)

        for item, price in menu_items[category].items():
            tk.Button(
                self.root,
                text=f"{item}  -  Rs {price}",
                width=35,
                anchor="w",
                command=lambda i=item: self.add_item(i)
            ).pack(pady=2)

        tk.Button(self.root, text="BACK TO MENU",
                  command=self.menu).pack(pady=10)

    def add_item(self, item):
        if item not in Dominos.data:
            Dominos.data[item] = 1
        else:
            Dominos.data[item] += 1

        messagebox.showinfo("Added", f"{item} added to cart")

    # -------- CART --------
    def cart(self):
        self.clear()
        Dominos.cart_value = 0

        tk.Label(self.root, text="CART SUMMARY",
                 font=("Arial", 16, "bold")).pack(pady=5)

        if not Dominos.data:
            tk.Label(self.root, text="Cart is empty").pack()
            tk.Button(self.root, text="BACK", command=self.menu).pack()
            return

        for item, qty in Dominos.data.items():
            price = qty * menu_items[Dominos.food_items][item]
            Dominos.cart_value += price
            tk.Label(self.root,
                     text=f"{item}  x {qty} = Rs {price}").pack()

        tk.Label(self.root,
                 text=f"TOTAL = Rs {Dominos.cart_value}",
                 font=("Arial", 12, "bold")).pack(pady=5)

        tk.Button(self.root, text="CHECKOUT",
                  command=self.checkout).pack(pady=2)

        tk.Button(self.root, text="BACK TO MENU",
                  command=self.menu).pack(pady=2)

    def checkout(self):
        cor.execute(
            "INSERT INTO PURCHASE VALUES (?,?)",
            (Dominos.username, Dominos.cart_value)
        )
        var.commit()

        messagebox.showinfo("Success", "Order Placed Successfully")
        Dominos.data = {}
        self.menu()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# ---------------- RUN ----------------
root = tk.Tk()
root.geometry("400x520")
Dominos(root)
root.mainloop()
