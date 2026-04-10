import customtkinter as ctk
import sqlite3

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------- DATABASE ----------
conn = sqlite3.connect("bank.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    acc_no TEXT PRIMARY KEY,
    name TEXT,
    pin TEXT,
    balance REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    acc_no TEXT,
    type TEXT,
    amount REAL
)
""")

conn.commit()

# ---------- APP ----------
class BankApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Ultra Pro Bank App")
        self.geometry("900x600")

        self.current_user = None

        self.login_screen()

    # ---------- LOGIN ----------
    def login_screen(self):
        self.clear()

        frame = ctk.CTkFrame(self, width=350, height=400, corner_radius=15)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(frame, text="🏦 Welcome Back",
                     font=("Arial", 22, "bold")).pack(pady=20)

        self.acc = ctk.CTkEntry(frame, placeholder_text="Account Number")
        self.acc.pack(pady=10)

        self.pin = ctk.CTkEntry(frame, placeholder_text="PIN", show="*")
        self.pin.pack(pady=10)

        ctk.CTkButton(frame, text="Login", command=self.login).pack(pady=10)
        ctk.CTkButton(frame, text="Create Account",
                      command=self.create_account_screen).pack()

    def login(self):
        cursor.execute("SELECT * FROM accounts WHERE acc_no=? AND pin=?",
                       (self.acc.get(), self.pin.get()))
        user = cursor.fetchone()

        if user:
            self.current_user = self.acc.get()
            self.dashboard()

    # ---------- CREATE ACCOUNT ----------
    def create_account_screen(self):
        self.clear()

        frame = ctk.CTkFrame(self, width=350, height=400, corner_radius=15)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(frame, text="Create Account",
                     font=("Arial", 20, "bold")).pack(pady=20)

        self.name = ctk.CTkEntry(frame, placeholder_text="Full Name")
        self.name.pack(pady=10)

        self.acc = ctk.CTkEntry(frame, placeholder_text="Account Number")
        self.acc.pack(pady=10)

        self.pin = ctk.CTkEntry(frame, placeholder_text="PIN")
        self.pin.pack(pady=10)

        ctk.CTkButton(frame, text="Create", command=self.create_account).pack(pady=10)
        ctk.CTkButton(frame, text="Back", command=self.login_screen).pack()

    def create_account(self):
        try:
            cursor.execute("INSERT INTO accounts VALUES (?, ?, ?, ?)",
                           (self.acc.get(), self.name.get(), self.pin.get(), 0))
            conn.commit()
            self.login_screen()
        except:
            pass

    # ---------- DASHBOARD ----------
    def dashboard(self):
        self.clear()

        # Sidebar
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.pack(side="left", fill="y")

        ctk.CTkLabel(sidebar, text="🏦 My Bank",
                     font=("Arial", 18, "bold")).pack(pady=20)

        ctk.CTkButton(sidebar, text="Dashboard", command=self.dashboard).pack(pady=5)
        ctk.CTkButton(sidebar, text="Deposit", command=self.deposit_screen).pack(pady=5)
        ctk.CTkButton(sidebar, text="Withdraw", command=self.withdraw_screen).pack(pady=5)
        ctk.CTkButton(sidebar, text="Transfer", command=self.transfer_screen).pack(pady=5)
        ctk.CTkButton(sidebar, text="Transactions", command=self.transactions_screen).pack(pady=5)
        ctk.CTkButton(sidebar, text="Logout", command=self.login_screen).pack(pady=20)

        # Main Area
        main = ctk.CTkFrame(self)
        main.pack(side="right", expand=True, fill="both", padx=20, pady=20)

        # Balance Card
        cursor.execute("SELECT balance FROM accounts WHERE acc_no=?",
                       (self.current_user,))
        balance = cursor.fetchone()[0]

        card = ctk.CTkFrame(main, height=150, corner_radius=15)
        card.pack(fill="x", pady=20)

        ctk.CTkLabel(card, text="Available Balance",
                     font=("Arial", 14)).pack(pady=10)

        ctk.CTkLabel(card, text=f"₹ {balance}",
                     font=("Arial", 28, "bold")).pack()

    # ---------- DEPOSIT ----------
    def deposit_screen(self):
        self.amount_screen("Deposit", self.deposit)

    def deposit(self):
        amount = float(self.amount.get())

        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE acc_no=?",
                       (amount, self.current_user))
        cursor.execute("INSERT INTO transactions (acc_no, type, amount) VALUES (?, ?, ?)",
                       (self.current_user, "Deposit", amount))
        conn.commit()
        self.dashboard()

    # ---------- WITHDRAW ----------
    def withdraw_screen(self):
        self.amount_screen("Withdraw", self.withdraw)

    def withdraw(self):
        amount = float(self.amount.get())

        cursor.execute("SELECT balance FROM accounts WHERE acc_no=?",
                       (self.current_user,))
        balance = cursor.fetchone()[0]

        if balance >= amount:
            cursor.execute("UPDATE accounts SET balance = balance - ? WHERE acc_no=?",
                           (amount, self.current_user))
            cursor.execute("INSERT INTO transactions (acc_no, type, amount) VALUES (?, ?, ?)",
                           (self.current_user, "Withdraw", amount))
            conn.commit()

        self.dashboard()

    # ---------- TRANSFER ----------
    def transfer_screen(self):
        self.clear()

        frame = ctk.CTkFrame(self)
        frame.pack(expand=True)

        self.to_acc = ctk.CTkEntry(frame, placeholder_text="Receiver Account")
        self.to_acc.pack(pady=10)

        self.amount = ctk.CTkEntry(frame, placeholder_text="Amount")
        self.amount.pack(pady=10)

        ctk.CTkButton(frame, text="Send", command=self.transfer).pack(pady=10)

    def transfer(self):
        amount = float(self.amount.get())

        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE acc_no=?",
                       (amount, self.current_user))
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE acc_no=?",
                       (amount, self.to_acc.get()))
        conn.commit()

        self.dashboard()

    # ---------- TRANSACTIONS ----------
    def transactions_screen(self):
        self.clear()

        frame = ctk.CTkScrollableFrame(self)
        frame.pack(expand=True, fill="both")

        cursor.execute("SELECT type, amount FROM transactions WHERE acc_no=?",
                       (self.current_user,))

        for t in cursor.fetchall():
            ctk.CTkLabel(frame, text=f"{t[0]} - ₹{t[1]}").pack(anchor="w", pady=5)

    # ---------- COMMON ----------
    def amount_screen(self, title, action):
        self.clear()

        frame = ctk.CTkFrame(self)
        frame.pack(expand=True)

        ctk.CTkLabel(frame, text=title,
                     font=("Arial", 18, "bold")).pack(pady=20)

        self.amount = ctk.CTkEntry(frame, placeholder_text="Enter Amount")
        self.amount.pack(pady=10)

        ctk.CTkButton(frame, text="Submit", command=action).pack(pady=10)

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()


# ---------- RUN ----------
app = BankApp()
app.mainloop()