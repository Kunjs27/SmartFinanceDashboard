import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

transactions = []
categories = ["Food", "Rent", "Entertainment", "Transport", "Others"]

class INDLoginForm:
    def __init__(self, root):
        self.root = root
        self.root.title("ABC Bank")
        self.root.geometry("1000x700")
        self.root.configure(bg="#e6f3ff")
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.balance_label = None
        self.admin_username = None
        self.admin_password = None
        self.new_username = None
        self.new_password = None
        self.new_pin = None
        self.logged_user = None

        self.create_database()
        self.create_main_menu()

    def create_database(self):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS users (
                        username TEXT PRIMARY KEY,
                        password TEXT NOT NULL,
                        balance REAL DEFAULT 0.0
                    )''')
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        if 'pin' not in columns:
            c.execute("ALTER TABLE users ADD COLUMN pin TEXT NOT NULL DEFAULT '0000'")
        c.execute('''CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT,
                        type TEXT,
                        amount REAL,
                        timestamp TEXT
                    )''')
        conn.commit()
        conn.close()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_styled_button(self, text, command, parent):
        btn = tk.Button(parent, text=text, command=command,
                       font=("Helvetica", 12, "bold"),
                       bg="#4a90e2", fg="white",
                       activebackground="#357abd",
                       bd=0, relief="flat",
                       padx=20, pady=10)
        btn.bind("<Enter>", lambda e: btn.config(bg="#357abd"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#4a90e2"))
        return btn

    def create_main_menu(self):
        self.clear_window()
        self.root.title("ABC Bank - Welcome")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=450)
        
        title_frame = tk.Frame(frame, bg="white")
        title_frame.pack(pady=30)
        tk.Label(title_frame, text="🏦", font=("Helvetica", 24), bg="white").pack(side="left", padx=5)
        ttk.Label(title_frame, text="ABC Bank", font=("Helvetica", 24, "bold"), foreground="#2c3e50", background="white").pack(side="left")
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=20)
        
        self.create_styled_button("👤 Admin Login", self.show_admin_login_panel, btn_frame).pack(pady=15)
        self.create_styled_button("👥 User Login", self.show_user_login_panel, btn_frame).pack(pady=15)
        self.create_styled_button("🚪 Exit", self.root.quit, btn_frame).pack(pady=15)

    def show_admin_login_panel(self):
        self.clear_window()
        self.root.title("ABC Bank - Admin Login")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=450, height=400)
        
        ttk.Label(frame, text="Admin Login", font=("Helvetica", 20, "bold"), foreground="#2c3e50", background="white").pack(pady=30)
        
        form_frame = tk.Frame(frame, bg="white")
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Username:", font=("Helvetica", 12), bg="white").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.admin_username = ttk.Entry(form_frame, width=25, font=("Helvetica", 12))
        self.admin_username.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Password:", font=("Helvetica", 12), bg="white").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.admin_password = ttk.Entry(form_frame, show="*", width=25, font=("Helvetica", 12))
        self.admin_password.grid(row=1, column=1, padx=10, pady=10)
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=20)
        self.create_styled_button("Login", self.admin_login, btn_frame).pack(side="left", padx=10)
        self.create_styled_button("Back", self.create_main_menu, btn_frame).pack(side="left", padx=10)

    def admin_login(self):
        username = self.admin_username.get().strip()
        password = self.admin_password.get().strip()
        if username == "admin" and password == "admin123":
            self.show_all_users()
        else:
            messagebox.showerror("Login Failed", "Invalid admin credentials!")

    def show_all_users(self):
        self.clear_window()
        self.root.title("ABC Bank - Registered Users")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=600, height=500)
        
        ttk.Label(frame, text="Registered Users", font=("Helvetica", 20, "bold"), foreground="#2c3e50", background="white").pack(pady=20)
        
        scroll_frame = tk.Frame(frame, bg="white")
        scroll_frame.pack(pady=10, fill="both", expand=True)
        
        canvas = tk.Canvas(scroll_frame, bg="white")
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT username, balance, pin FROM users")
        users = c.fetchall()
        conn.close()
        
        for i, user in enumerate(users):
            tk.Label(scrollable_frame, text=f"👤 {user[0]} - Balance: ${user[1]:.2f} - PIN: {user[2]}",
                    font=("Helvetica", 12), bg="white").pack(pady=5, anchor="w", padx=20)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.create_styled_button("Back", self.create_main_menu, frame).pack(pady=20)

    def show_user_login_panel(self):
        self.clear_window()
        self.root.title("ABC Bank - User Login")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=450, height=500)
        
        ttk.Label(frame, text="User Login", font=("Helvetica", 20, "bold"), foreground="#2c3e50", background="white").pack(pady=30)
        
        form_frame = tk.Frame(frame, bg="white")
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Username:", font=("Helvetica", 12), bg="white").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.new_username = ttk.Entry(form_frame, width=25, font=("Helvetica", 12))
        self.new_username.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Password:", font=("Helvetica", 12), bg="white").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.new_password = ttk.Entry(form_frame, show="*", width=25, font=("Helvetica", 12))
        self.new_password.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="PIN:", font=("Helvetica", 12), bg="white").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.new_pin = ttk.Entry(form_frame, show="*", width=25, font=("Helvetica", 12))
        self.new_pin.grid(row=2, column=1, padx=10, pady=10)
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=20)
        self.create_styled_button("Login", self.login_account, btn_frame).pack(side="left", padx=10)
        self.create_styled_button("Register", self.create_account, btn_frame).pack(side="left", padx=10)
        self.create_styled_button("Back", self.create_main_menu, btn_frame).pack(side="left", padx=10)

    def login_account(self):
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        result = c.fetchone()
        conn.close()
        if result:
            self.logged_user = username
            self.show_user_dashboard(username)
        else:
            messagebox.showerror("Error", "Invalid credentials")

    def create_account(self):
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        pin = self.new_pin.get().strip()
        if not username or not password or not pin:
            messagebox.showerror("Error", "Username, password, and PIN cannot be empty!")
            return
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password, pin) VALUES (?, ?, ?)", (username, password, pin))
            conn.commit()
            messagebox.showinfo("Success", "Account created successfully!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")
        finally:
            conn.close()

    def open_finance_manager(self):
        finance_win = tk.Toplevel(self.root)
        finance_win.title("Personal Finance Manager")
        finance_win.geometry("900x600")
        finance_win.configure(bg='#2C3E50')
        finance_win.resizable(False, False)

        # Header Frame
        header_frame = tk.Frame(finance_win, bg="#34495E")
        header_frame.pack(fill="x", pady=(0, 10))
        ttk.Label(header_frame, text="💰 Personal Finance Manager", font=("Helvetica", 18, "bold"), 
                  foreground="#ECF0F1", background="#34495E").pack(pady=10)

        # Styling for Finance Manager only
        style = ttk.Style(finance_win)
        style.configure("Blue.TButton", font=("Helvetica", 12, "bold"), padding=10, background='#2980B9', foreground='white')
        style.configure("Red.TButton", font=("Helvetica", 12, "bold"), padding=10, background='#C0392B', foreground='white')
        style.configure("Finance.TLabel", font=("Helvetica", 12), background='#2C3E50', foreground='#ECF0F1')
        style.configure("TEntry", font=("Helvetica", 12), fieldbackground="#ECF0F1", foreground="black")

        # Main Container Frame
        main_frame = tk.Frame(finance_win, bg='#2C3E50')
        main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Transaction Input Frame
        input_frame = tk.Frame(main_frame, bg='#2C3E50', bd=2, relief="groove")
        input_frame.pack(pady=10, fill="x")

        # Category Section
        category_label = ttk.Label(input_frame, text="Category:", style="Finance.TLabel")
        category_label.grid(row=0, column=0, padx=10, pady=10, sticky="e")

        category_var = ttk.Combobox(input_frame, values=categories, font=("Helvetica", 12))
        category_var.grid(row=0, column=1, padx=10, pady=10)
        category_var.set("Food")

        category_entry = ttk.Entry(input_frame)
        category_entry.grid(row=0, column=2, padx=10, pady=10)

        add_category_btn = ttk.Button(input_frame, text="Add Category", 
                                    command=lambda: self.add_category(category_entry, category_var), 
                                    style="Blue.TButton")
        add_category_btn.grid(row=0, column=3, padx=10, pady=10)

        delete_category_btn = ttk.Button(input_frame, text="Delete Category", 
                                       command=lambda: self.delete_category(category_var), 
                                       style="Red.TButton")
        delete_category_btn.grid(row=0, column=4, padx=10, pady=10)

        # Amount Section
        amount_label = ttk.Label(input_frame, text="Amount:", style="Finance.TLabel")
        amount_label.grid(row=1, column=0, padx=10, pady=10, sticky="e")
        amount_var = tk.StringVar()
        amount_entry = ttk.Entry(input_frame, textvariable=amount_var)
        amount_entry.grid(row=1, column=1, padx=10, pady=10)

        add_transaction_btn = ttk.Button(input_frame, text="Add Transaction", 
                                       command=lambda: self.add_transaction(category_var, amount_var, ax, canvas), 
                                       style="Blue.TButton")
        add_transaction_btn.grid(row=1, column=2, padx=10, pady=10)

        delete_transaction_btn = ttk.Button(input_frame, text="Delete Transaction", 
                                          command=lambda: self.delete_transaction(category_var, ax, canvas), 
                                          style="Red.TButton")
        delete_transaction_btn.grid(row=1, column=3, padx=10, pady=10)

        # Display Frame (Chart and Chatbot)
        display_frame = tk.Frame(main_frame, bg='#2C3E50')
        display_frame.pack(pady=20, fill="both", expand=True)

        # Matplotlib Chart
        chart_frame = tk.Frame(display_frame, bg='#2C3E50', bd=2, relief="groove")
        chart_frame.pack(side="left", padx=10, pady=10)
        fig, ax = plt.subplots(figsize=(5, 5), facecolor='#34495E')
        fig.patch.set_facecolor('#34495E')
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.get_tk_widget().pack()

        # Chatbot Section
        chatbot_frame = tk.Frame(display_frame, bg='#34495E', bd=2, relief="groove")
        chatbot_frame.pack(side="right", padx=10, pady=10, fill="y")

        chatbot_label = ttk.Label(chatbot_frame, text="Chat with Finance Bot", font=("Helvetica", 14, "bold"), 
                                 background="#34495E", foreground="#ECF0F1")
        chatbot_label.pack(pady=5)

        chatbot_text = tk.Text(chatbot_frame, height=8, width=50, font=("Helvetica", 12), bg='#ECF0F1', fg='black', 
                              relief="flat", borderwidth=2)  # Increased height and width
        chatbot_text.pack(pady=5, padx=5, fill="both", expand=True)

        chatbot_entry = ttk.Entry(chatbot_frame, width=50, font=("Helvetica", 12))  # Increased width
        chatbot_entry.pack(pady=5, padx=5, fill="x")
        chatbot_entry.configure(foreground="black", background="#ECF0F1")
        chatbot_entry.bind("<Return>", lambda event: self.ask_chatbot(chatbot_entry, chatbot_text))

        chatbot_btn = ttk.Button(chatbot_frame, text="Ask", 
                               command=lambda: self.ask_chatbot(chatbot_entry, chatbot_text), 
                               style="Blue.TButton")
        chatbot_btn.pack(pady=5)

        # Initial chart update
        self.update_chart(ax, canvas)

    def add_transaction(self, category_var, amount_var, ax, canvas):
        category = category_var.get()
        amount = amount_var.get()
        
        if not amount.isdigit():
            messagebox.showerror("Invalid Input", "Amount must be a number!")
            return
        
        transactions.append((category, int(amount)))
        self.update_chart(ax, canvas)

    def delete_transaction(self, category_var, ax, canvas):
        selected_category = category_var.get()
        global transactions
        
        transactions[:] = [(cat, amt) for cat, amt in transactions if cat != selected_category]
        self.update_chart(ax, canvas)
        messagebox.showinfo("Success", f"Transactions for '{selected_category}' deleted!")

    def update_chart(self, ax, canvas):
        spending = {}
        for category, amount in transactions:
            spending[category] = spending.get(category, 0) + amount
        
        labels, values = spending.keys(), spending.values()
        
        ax.clear()
        if values:
            ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90,
                   colors=['#FF6B6B', '#FFD166', '#06D6A0', '#118AB2', '#EF476F'], 
                   textprops={'color': 'white', 'fontsize': 12})
            ax.set_title("Spending Breakdown", fontsize=14, fontweight='bold', color='#ECF0F1')
        else:
            ax.text(0.5, 0.5, "No Data", ha="center", va="center", fontsize=14, color='#ECF0F1')
        ax.set_facecolor('#34495E')
        canvas.draw()

    def add_category(self, category_entry, category_var):
        new_category = category_entry.get()
        if new_category and new_category not in categories:
            categories.append(new_category)
            category_var['values'] = categories
            messagebox.showinfo("Success", f"Category '{new_category}' added!")
        category_entry.delete(0, tk.END)

    def delete_category(self, category_var):
        selected_category = category_var.get()
        if selected_category in categories:
            categories.remove(selected_category)
            category_var['values'] = categories
            messagebox.showinfo("Success", f"Category '{selected_category}' deleted!")
        else:
            messagebox.showerror("Error", "Please select a valid category to delete!")

    def ask_chatbot(self, chatbot_entry, chatbot_text):
        user_input = chatbot_entry.get().strip().lower()
        if not user_input:
            messagebox.showerror("Error", "Please enter a question!")
            return
        
        chatbot_text.config(state="normal")
        chatbot_text.insert(tk.END, f"You: {user_input}\n")
        
        if "total expenses" in user_input:
            total_expense = sum(amount for _, amount in transactions)
            response = f"Your total expenses are ${total_expense}."
        else:
            response = "I'm here to help! Please ask about finance tips."
        
        chatbot_text.insert(tk.END, f"Bot: {response}\n\n")
        chatbot_text.config(state="disabled")
        chatbot_text.see(tk.END)
        chatbot_entry.delete(0, tk.END)

    def show_user_dashboard(self, username):
        self.clear_window()
        self.root.title(f"ABC Bank - Welcome {username}")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=600)
        
        title_frame = tk.Frame(frame, bg="white")
        title_frame.pack(pady=30)
        tk.Label(title_frame, text="🏠", font=("Helvetica", 24), bg="white").pack(side="left", padx=5)
        ttk.Label(title_frame, text=f"Welcome {username}", font=("Helvetica", 20, "bold"), foreground="#2c3e50", background="white").pack(side="left")
        
        self.balance_label = ttk.Label(frame, text="", font=("Helvetica", 16, "bold"), foreground="#27ae60", background="white")
        self.balance_label.pack(pady=20)
        self.update_balance_label()
        
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(pady=20)
        
        self.create_styled_button("💰 Deposit", self.deposit_money, btn_frame).pack(pady=10)
        self.create_styled_button("🏧 Withdraw", self.withdraw_money, btn_frame).pack(pady=10)
        self.create_styled_button("📜 History", self.view_transactions, btn_frame).pack(pady=10)
        self.create_styled_button("💼 Finance Manager", self.open_finance_manager, btn_frame).pack(pady=10)
        self.create_styled_button("🤖 Help & Support", self.open_chatbot, btn_frame).pack(pady=10)
        self.create_styled_button("🚪 Logout", self.create_main_menu, btn_frame).pack(pady=10)

    def update_balance_label(self):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT balance FROM users WHERE username=?", (self.logged_user,))
        balance = c.fetchone()[0]
        conn.close()
        self.balance_label.config(text=f"Balance: ${balance:.2f}")

    def verify_pin(self):
        pin = simpledialog.askstring("PIN Verification", "Enter your PIN:", show="*")
        if not pin:
            return False
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT pin FROM users WHERE username=?", (self.logged_user,))
        stored_pin = c.fetchone()[0]
        conn.close()
        return pin == stored_pin

    def deposit_money(self):
        if not self.verify_pin():
            messagebox.showerror("Error", "Invalid PIN!")
            return
        amount = simpledialog.askfloat("Deposit", "Enter amount to deposit:", minvalue=0.01)
        if amount:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("UPDATE users SET balance = balance + ? WHERE username = ?", (amount, self.logged_user))
            c.execute("INSERT INTO transactions (username, type, amount, timestamp) VALUES (?, ?, ?, ?)",
                      (self.logged_user, "Deposit", amount, datetime.now().strftime("%Y-%m-d %H:%M:%S")))
            conn.commit()
            conn.close()
            self.update_balance_label()
            messagebox.showinfo("Success", f"Deposited ${amount:.2f} successfully!")

    def withdraw_money(self):
        if not self.verify_pin():
            messagebox.showerror("Error", "Invalid PIN!")
            return
        amount = simpledialog.askfloat("Withdraw", "Enter amount to withdraw:", minvalue=0.01)
        if amount:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("SELECT balance FROM users WHERE username=?", (self.logged_user,))
            current_balance = c.fetchone()[0]
            if amount <= current_balance:
                c.execute("UPDATE users SET balance = balance - ? WHERE username = ?", (amount, self.logged_user))
                c.execute("INSERT INTO transactions (username, type, amount, timestamp) VALUES (?, ?, ?, ?)",
                          (self.logged_user, "Withdrawal", amount, datetime.now().strftime("%Y-%m-d %H:%M:%S")))
                conn.commit()
                conn.close()
                self.update_balance_label()
                messagebox.showinfo("Success", f"Withdrew ${amount:.2f} successfully!")
            else:
                conn.close()
                messagebox.showerror("Error", "Insufficient balance")

    def view_transactions(self):
        self.clear_window()
        self.root.title("ABC Bank - Transaction History")
        
        frame = tk.Frame(self.root, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=600, height=500)
        
        ttk.Label(frame, text="Transaction History", font=("Helvetica", 20, "bold"), foreground="#2c3e50", background="white").pack(pady=20)
        
        scroll_frame = tk.Frame(frame, bg="white")
        scroll_frame.pack(pady=10, fill="both", expand=True)
        
        canvas = tk.Canvas(scroll_frame, bg="white")
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT type, amount, timestamp FROM transactions WHERE username=? ORDER BY timestamp DESC", (self.logged_user,))
        rows = c.fetchall()
        conn.close()
        
        for i, row in enumerate(rows):
            icon = "➕" if row[0] == "Deposit" else "➖"
            color = "#27ae60" if row[0] == "Deposit" else "#e74c3c"
            tk.Label(scrollable_frame, text=f"{icon} {row[0]} - ${row[1]:.2f} on {row[2]}",
                    font=("Helvetica", 12), fg=color, bg="white").pack(pady=5, anchor="w", padx=20)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.create_styled_button("Back", lambda: self.show_user_dashboard(self.logged_user), frame).pack(pady=20)

    def open_chatbot(self):
        chatbot_win = tk.Toplevel(self.root)
        chatbot_win.title("ABC Bank - Chatbot")
        chatbot_win.geometry("500x500")
        chatbot_win.configure(bg="#e6f3ff")
        
        frame = tk.Frame(chatbot_win, bg="white", bd=0, highlightthickness=2, highlightbackground="#d9e6f2")
        frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        ttk.Label(frame, text="Banking Assistant 🤖", font=("Helvetica", 16, "bold"), foreground="#2c3e50", background="white").pack(pady=10)
        
        chat_frame = tk.Frame(frame, bg="white")
        chat_frame.pack(pady=10, fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(chat_frame)
        scrollbar.pack(side="right", fill="y")
        
        chat_text = tk.Text(chat_frame, wrap="word", height=20, width=50, bg="#f7f9fc",
                           fg="black", font=("Helvetica", 11), yscrollcommand=scrollbar.set)
        chat_text.pack(fill="both", expand=True)
        chat_text.config(state="disabled")
        scrollbar.config(command=chat_text.yview)
        
        entry_frame = tk.Frame(frame, bg="white")
        entry_frame.pack(pady=10, fill="x")
        
        chat_entry = ttk.Entry(entry_frame, width=40, font=("Helvetica", 11))
        chat_entry.pack(side="left", padx=5)
        chat_entry.bind("<Return>", lambda event: self.send_message(chat_entry, chat_text))
        
        send_btn = self.create_styled_button("Send", lambda: self.send_message(chat_entry, chat_text), entry_frame)
        send_btn.pack(side="left", padx=5)

    def send_message(self, chat_entry, chat_text):
        user_input = chat_entry.get().strip()
        if not user_input:
            return
        
        chat_text.config(state="normal")
        chat_text.insert(tk.END, f"👤 You: {user_input}\n")
        
        response = self.chatbot_response(user_input)
        chat_text.insert(tk.END, f"🤖 Bot: {response}\n\n")
        
        chat_text.config(state="disabled")
        chat_text.yview(tk.END)
        chat_entry.delete(0, tk.END)

    def chatbot_response(self, user_input):
        user_input = user_input.lower()
        if "balance" in user_input:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("SELECT balance FROM users WHERE username=?", (self.logged_user,))
            balance = c.fetchone()[0]
            conn.close()
            return f"Your current balance is ${balance:.2f}."
        elif "hello" in user_input:
            return "Hello! How can I assist you today?"
        elif "bye" in user_input:
            return "Goodbye! Have a great day!"
        elif "deposit" in user_input:
            return "To deposit money, click the 'Deposit' button on your dashboard and enter your PIN."
        elif "withdraw" in user_input:
            return "To withdraw money, click the 'Withdraw' button on your dashboard and enter your PIN."
        elif "history" in user_input or "transactions" in user_input:
            return "To view your transactions, click the 'History' button on your dashboard."
        else:
            return "I'm sorry, I didn't understand that. Try asking about balance, deposit, withdraw, or history."

if __name__ == "__main__":
    root = tk.Tk()
    app = INDLoginForm(root)
    root.mainloop()