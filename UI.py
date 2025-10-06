import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading
import time
from PIL import Image, ImageTk
import io
import base64

class CryptoATMUI:
    def __init__(self, root, atm_system):
        self.root = root
        self.atm = atm_system
        self.current_user = None
        self.current_session = None
        
        # Configure main window
        self.root.title("Crypto ATM System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e2e')
        
        # Style configuration
        self.setup_styles()
        
        # Create main container
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Show login screen initially
        self.show_login_screen()
    
    def setup_styles(self):
        """Configure modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        bg_color = '#1e1e2e'
        fg_color = '#cdd6f4'
        accent_color = '#cba6f7'
        success_color = '#a6e3a1'
        warning_color = '#f9e2af'
        error_color = '#f38ba8'
        
        style.configure('TFrame', background=bg_color)
        style.configure('TLabel', background=bg_color, foreground=fg_color, font=('Arial', 10))
        style.configure('Title.TLabel', background=bg_color, foreground=accent_color, font=('Arial', 16, 'bold'))
        style.configure('TButton', font=('Arial', 10), background=accent_color)
        style.configure('Accent.TButton', background=accent_color, foreground=bg_color)
        style.configure('Success.TButton', background=success_color)
        style.configure('TEntry', font=('Arial', 10))
        style.configure('TCombobox', font=('Arial', 10))
        
    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Display login/registration screen"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="Crypto ATM System", style='Title.TLabel')
        title_label.pack(pady=20)
        
        # Login frame
        login_frame = ttk.Frame(self.main_frame)
        login_frame.pack(pady=20, fill=tk.X, padx=100)
        
        ttk.Label(login_frame, text="Username:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(login_frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(login_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Buttons
        button_frame = ttk.Frame(login_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Login", command=self.login, style='Accent.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Register", command=self.show_registration).pack(side=tk.LEFT, padx=10)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda e: self.login())
    
    def show_registration(self):
        """Display registration dialog"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Register New User")
        reg_window.geometry("400x300")
        reg_window.configure(bg='#1e1e2e')
        
        ttk.Label(reg_window, text="Username:").pack(pady=5)
        username_entry = ttk.Entry(reg_window, width=30)
        username_entry.pack(pady=5)
        
        ttk.Label(reg_window, text="Password:").pack(pady=5)
        password_entry = ttk.Entry(reg_window, width=30, show="*")
        password_entry.pack(pady=5)
        
        ttk.Label(reg_window, text="Email:").pack(pady=5)
        email_entry = ttk.Entry(reg_window, width=30)
        email_entry.pack(pady=5)
        
        ttk.Label(reg_window, text="Phone:").pack(pady=5)
        phone_entry = ttk.Entry(reg_window, width=30)
        phone_entry.pack(pady=5)
        
        def register():
            if self.atm.register_user(username_entry.get(), password_entry.get(), 
                                    email_entry.get(), phone_entry.get() or None):
                messagebox.showinfo("Success", "Registration successful! Please login.")
                reg_window.destroy()
            else:
                messagebox.showerror("Error", "Registration failed. Username may already exist.")
        
        ttk.Button(reg_window, text="Register", command=register, style='Accent.TButton').pack(pady=20)
    
    def login(self):
        """Handle user login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        success, result = self.atm.login(username, password)
        if success:
            self.current_session = result
            self.current_user = username
            self.show_dashboard()
        else:
            messagebox.showerror("Login Failed", result)
    
    def show_dashboard(self):
        """Display main dashboard"""
        self.clear_frame()
        self.root.unbind('<Return>')
        
        # Header
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(header_frame, text=f"Welcome, {self.current_user}!", style='Title.TLabel').pack(side=tk.LEFT)
        ttk.Button(header_frame, text="Logout", command=self.logout, style='TButton').pack(side=tk.RIGHT)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create tabs
        self.create_dashboard_tab(notebook)
        self.create_buy_tab(notebook)
        self.create_sell_tab(notebook)
        self.create_wallet_tab(notebook)
        self.create_market_tab(notebook)
        
        # Start price updates
        self.start_price_updates()
    
    def create_dashboard_tab(self, notebook):
        """Create dashboard tab with portfolio overview"""
        dashboard_frame = ttk.Frame(notebook)
        notebook.add(dashboard_frame, text="Dashboard")
        
        # Portfolio summary
        summary_frame = ttk.LabelFrame(dashboard_frame, text="Portfolio Summary", padding=10)
        summary_frame.pack(fill=tk.X, pady=5)
        
        self.portfolio_label = ttk.Label(summary_frame, text="Loading...", font=('Arial', 12))
        self.portfolio_label.pack()
        
        # Quick actions
        actions_frame = ttk.LabelFrame(dashboard_frame, text="Quick Actions", padding=10)
        actions_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(actions_frame, text="Buy Crypto", 
                  command=lambda: notebook.select(1), style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="Sell Crypto", 
                  command=lambda: notebook.select(2), style='TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="View Wallet", 
                  command=lambda: notebook.select(3), style='TButton').pack(side=tk.LEFT, padx=5)
        
        # Portfolio chart
        chart_frame = ttk.LabelFrame(dashboard_frame, text="Portfolio Distribution", padding=10)
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_portfolio_chart(chart_frame)
        
        # Recent transactions
        trans_frame = ttk.LabelFrame(dashboard_frame, text="Recent Transactions", padding=10)
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.transactions_text = scrolledtext.ScrolledText(trans_frame, height=8, width=80)
        self.transactions_text.pack(fill=tk.BOTH, expand=True)
        self.transactions_text.config(state=tk.DISABLED)
        
        self.update_dashboard()
    
    def create_buy_tab(self, notebook):
        """Create buy cryptocurrency tab"""
        buy_frame = ttk.Frame(notebook)
        notebook.add(buy_frame, text="Buy Crypto")
        
        # Currency selection
        currency_frame = ttk.Frame(buy_frame)
        currency_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(currency_frame, text="Fiat Currency:").pack(side=tk.LEFT, padx=5)
        self.fiat_var = tk.StringVar(value='USD')
        fiat_combo = ttk.Combobox(currency_frame, textvariable=self.fiat_var, 
                                 values=list(self.atm.fiat_currencies.keys()), state='readonly')
        fiat_combo.pack(side=tk.LEFT, padx=5)
        fiat_combo.bind('<<ComboboxSelected>>', self.update_prices_display)
        
        # Crypto selection
        crypto_frame = ttk.LabelFrame(buy_frame, text="Select Cryptocurrency", padding=10)
        crypto_frame.pack(fill=tk.X, pady=5)
        
        self.crypto_var = tk.StringVar()
        crypto_buttons_frame = ttk.Frame(crypto_frame)
        crypto_buttons_frame.pack()
        
        for i, crypto in enumerate(self.atm.crypto_prices.keys()):
            btn = ttk.Radiobutton(crypto_buttons_frame, text=crypto, variable=self.crypto_var, 
                                 value=crypto, command=self.update_prices_display)
            btn.grid(row=i//3, column=i%3, sticky=tk.W, padx=10, pady=5)
        
        # Price display
        price_frame = ttk.Frame(buy_frame)
        price_frame.pack(fill=tk.X, pady=5)
        
        self.price_label = ttk.Label(price_frame, text="Select a cryptocurrency", font=('Arial', 12))
        self.price_label.pack()
        
        # Amount input
        amount_frame = ttk.Frame(buy_frame)
        amount_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(amount_frame, text="Amount to spend:").pack(side=tk.LEFT)
        self.buy_amount_var = tk.StringVar()
        amount_entry = ttk.Entry(amount_frame, textvariable=self.buy_amount_var, width=20)
        amount_entry.pack(side=tk.LEFT, padx=5)
        ttk.Label(amount_frame, textvariable=self.fiat_var).pack(side=tk.LEFT)
        
        # Preview
        preview_frame = ttk.Frame(buy_frame)
        preview_frame.pack(fill=tk.X, pady=5)
        
        self.preview_label = ttk.Label(preview_frame, text="")
        self.preview_label.pack()
        
        # Buy button
        ttk.Button(buy_frame, text="Buy Now", command=self.execute_buy, style='Success.TButton').pack(pady=10)
        
        # Bind amount change
        self.buy_amount_var.trace('w', self.update_buy_preview)
    
    def create_sell_tab(self, notebook):
        """Create sell cryptocurrency tab"""
        sell_frame = ttk.Frame(notebook)
        notebook.add(sell_frame, text="Sell Crypto")
        
        # Wallet balances
        balances_frame = ttk.LabelFrame(sell_frame, text="Your Balances", padding=10)
        balances_frame.pack(fill=tk.X, pady=5)
        
        self.balances_text = scrolledtext.ScrolledText(balances_frame, height=6, width=80)
        self.balances_text.pack(fill=tk.BOTH, expand=True)
        self.balances_text.config(state=tk.DISABLED)
        
        # Sell form
        form_frame = ttk.LabelFrame(sell_frame, text="Sell Cryptocurrency", padding=10)
        form_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(form_frame, text="Cryptocurrency:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.sell_crypto_var = tk.StringVar()
        sell_crypto_combo = ttk.Combobox(form_frame, textvariable=self.sell_crypto_var, 
                                        values=list(self.atm.crypto_prices.keys()), state='readonly')
        sell_crypto_combo.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Amount to sell:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.sell_amount_var = tk.StringVar()
        sell_amount_entry = ttk.Entry(form_frame, textvariable=self.sell_amount_var, width=20)
        sell_amount_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Preview
        self.sell_preview_label = ttk.Label(form_frame, text="")
        self.sell_preview_label.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Sell button
        ttk.Button(form_frame, text="Sell Now", command=self.execute_sell, style='TButton').grid(row=3, column=0, columnspan=2, pady=10)
        
        # Bind changes
        self.sell_crypto_var.trace('w', self.update_sell_preview)
        self.sell_amount_var.trace('w', self.update_sell_preview)
        
        self.update_balances()
    
    def create_wallet_tab(self, notebook):
        """Create wallet management tab"""
        wallet_frame = ttk.Frame(notebook)
        notebook.add(wallet_frame, text="Wallet")
        
        # Wallet info
        info_frame = ttk.LabelFrame(wallet_frame, text="Wallet Information", padding=10)
        info_frame.pack(fill=tk.X, pady=5)
        
        self.wallet_info_text = scrolledtext.ScrolledText(info_frame, height=4, width=80)
        self.wallet_info_text.pack(fill=tk.BOTH, expand=True)
        self.wallet_info_text.config(state=tk.DISABLED)
        
        # QR Code section
        qr_frame = ttk.LabelFrame(wallet_frame, text="Receive Funds", padding=10)
        qr_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(qr_frame, text="Select cryptocurrency:").pack(side=tk.LEFT, padx=5)
        self.qr_crypto_var = tk.StringVar()
        qr_crypto_combo = ttk.Combobox(qr_frame, textvariable=self.qr_crypto_var, 
                                      values=list(self.atm.crypto_prices.keys()), state='readonly')
        qr_crypto_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(qr_frame, text="Generate QR Code", command=self.generate_qr, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        
        self.qr_label = ttk.Label(qr_frame)
        self.qr_label.pack(pady=10)
        
        # Transaction history
        history_frame = ttk.LabelFrame(wallet_frame, text="Transaction History", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=10, width=80)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        self.history_text.config(state=tk.DISABLED)
        
        self.update_wallet_info()
    
    def create_market_tab(self, notebook):
        """Create market data tab"""
        market_frame = ttk.Frame(notebook)
        notebook.add(market_frame, text="Market Data")
        
        # Price table
        table_frame = ttk.LabelFrame(market_frame, text="Current Prices", padding=10)
        table_frame.pack(fill=tk.X, pady=5)
        
        # Create treeview for prices
        columns = ('crypto', 'price_usd', 'price_eur', 'price_gbp', 'change')
        self.price_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=8)
        
        self.price_tree.heading('crypto', text='Cryptocurrency')
        self.price_tree.heading('price_usd', text='Price (USD)')
        self.price_tree.heading('price_eur', text='Price (EUR)')
        self.price_tree.heading('price_gbp', text='Price (GBP)')
        self.price_tree.heading('change', text='24h Change')
        
        self.price_tree.column('crypto', width=120)
        self.price_tree.column('price_usd', width=100)
        self.price_tree.column('price_eur', width=100)
        self.price_tree.column('price_gbp', width=100)
        self.price_tree.column('change', width=100)
        
        self.price_tree.pack(fill=tk.BOTH, expand=True)
        
        # Price chart
        chart_frame = ttk.LabelFrame(market_frame, text="Price Chart", padding=10)
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.create_price_chart(chart_frame)
        
        self.update_market_data()
    
    def create_portfolio_chart(self, parent):
        """Create portfolio pie chart"""
        fig = Figure(figsize=(6, 4), dpi=100, facecolor='#1e1e2e')
        self.portfolio_ax = fig.add_subplot(111)
        self.portfolio_ax.set_facecolor('#1e1e2e')
        
        self.portfolio_canvas = FigureCanvasTkAgg(fig, parent)
        self.portfolio_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_price_chart(self, parent):
        """Create price history chart"""
        fig = Figure(figsize=(8, 5), dpi=100, facecolor='#1e1e2e')
        self.price_ax = fig.add_subplot(111)
        self.price_ax.set_facecolor('#1e1e2e')
        
        self.price_canvas = FigureCanvasTkAgg(fig, parent)
        self.price_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_dashboard(self):
        """Update dashboard data"""
        try:
            # Get user's wallet
            user_wallets = [w for w in self.atm.wallets.values() 
                          if hasattr(w, 'owner') and w.owner == self.current_user]
            
            if user_wallets:
                wallet = user_wallets[0]
                portfolio = self.atm.get_portfolio_value(wallet.wallet_id)
                
                if portfolio['success']:
                    # Update portfolio summary
                    total = portfolio['total_value']
                    self.portfolio_label.config(
                        text=f"Total Portfolio Value: ${total:,.2f} USD"
                    )
                    
                    # Update portfolio chart
                    self.update_portfolio_chart(portfolio)
                    
                    # Update transactions
                    self.update_transactions_display(wallet)
            
            # Schedule next update
            self.root.after(5000, self.update_dashboard)
            
        except Exception as e:
            print(f"Dashboard update error: {e}")
            self.root.after(5000, self.update_dashboard)
    
    def update_portfolio_chart(self, portfolio):
        """Update portfolio pie chart"""
        self.portfolio_ax.clear()
        
        cryptos = []
        values = []
        colors = ['#cba6f7', '#f38ba8', '#a6e3a1', '#f9e2af', '#89b4fa']
        
        for crypto, data in portfolio['breakdown'].items():
            if data['value_usd'] > 0:
                cryptos.append(crypto)
                values.append(data['value_usd'])
        
        if values:
            self.portfolio_ax.pie(values, labels=cryptos, autopct='%1.1f%%', colors=colors[:len(values)])
            self.portfolio_ax.set_title('Portfolio Distribution', color='white')
        else:
            self.portfolio_ax.text(0.5, 0.5, 'No portfolio data', ha='center', va='center', 
                                  transform=self.portfolio_ax.transAxes, color='white')
        
        self.portfolio_canvas.draw()
    
    def update_transactions_display(self, wallet):
        """Update transactions display"""
        self.transactions_text.config(state=tk.NORMAL)
        self.transactions_text.delete(1.0, tk.END)
        
        # Show recent transactions (last 10)
        recent_tx = wallet.transaction_history[-10:] if wallet.transaction_history else []
        
        if not recent_tx:
            self.transactions_text.insert(tk.END, "No transactions yet.")
        else:
            for tx in reversed(recent_tx):
                amount = f"+{tx['amount']}" if tx['amount'] > 0 else str(tx['amount'])
                self.transactions_text.insert(tk.END, 
                    f"{tx['timestamp'][:16]} | {tx['type']} | {amount} {tx['crypto']}\n")
        
        self.transactions_text.config(state=tk.DISABLED)
    
    def update_prices_display(self, event=None):
        """Update price display in buy tab"""
        crypto = self.crypto_var.get()
        if crypto:
            price_usd = self.atm.crypto_prices[crypto]
            fiat = self.fiat_var.get()
            price_fiat = price_usd * self.atm.fiat_currencies[fiat]
            
            self.price_label.config(
                text=f"1 {crypto} = ${price_usd:,.2f} USD / {price_fiat:,.2f} {fiat}"
            )
    
    def update_buy_preview(self, *args):
        """Update buy preview"""
        try:
            crypto = self.crypto_var.get()
            amount_str = self.buy_amount_var.get()
            
            if crypto and amount_str:
                amount = float(amount_str)
                fiat = self.fiat_var.get()
                usd_amount = amount / self.atm.fiat_currencies[fiat]
                price = self.atm.crypto_prices[crypto]
                crypto_amount = usd_amount / price
                fee = usd_amount * self.atm.transaction_fee
                
                self.preview_label.config(
                    text=f"Preview: {crypto_amount:.6f} {crypto} (Fee: ${fee:.2f})"
                )
            else:
                self.preview_label.config(text="")
        except ValueError:
            self.preview_label.config(text="Invalid amount")
    
    def update_sell_preview(self, *args):
        """Update sell preview"""
        try:
            crypto = self.sell_crypto_var.get()
            amount_str = self.sell_amount_var.get()
            
            if crypto and amount_str:
                amount = float(amount_str)
                price = self.atm.crypto_prices[crypto]
                usd_value = amount * price
                fee = usd_value * self.atm.transaction_fee
                net_usd = usd_value - fee
                
                self.sell_preview_label.config(
                    text=f"Preview: ${net_usd:.2f} USD (Fee: ${fee:.2f})"
                )
            else:
                self.sell_preview_label.config(text="")
        except ValueError:
            self.sell_preview_label.config(text="Invalid amount")
    
    def update_balances(self):
        """Update balances in sell tab"""
        user_wallets = [w for w in self.atm.wallets.values() 
                       if hasattr(w, 'owner') and w.owner == self.current_user]
        
        if user_wallets:
            wallet = user_wallets[0]
            self.balances_text.config(state=tk.NORMAL)
            self.balances_text.delete(1.0, tk.END)
            
            for crypto, balance in wallet.balances.items():
                if balance > 0:
                    value = balance * self.atm.crypto_prices[crypto]
                    self.balances_text.insert(tk.END, 
                        f"{crypto}: {balance:.6f} (${value:.2f})\n")
            
            if self.balances_text.get(1.0, tk.END).strip() == "":
                self.balances_text.insert(tk.END, "No balances yet.")
            
            self.balances_text.config(state=tk.DISABLED)
    
    def update_wallet_info(self):
        """Update wallet information"""
        user_wallets = [w for w in self.atm.wallets.values() 
                       if hasattr(w, 'owner') and w.owner == self.current_user]
        
        if user_wallets:
            wallet = user_wallets[0]
            
            # Wallet info
            self.wallet_info_text.config(state=tk.NORMAL)
            self.wallet_info_text.delete(1.0, tk.END)
            self.wallet_info_text.insert(tk.END, 
                f"Wallet ID: {wallet.wallet_id}\n"
                f"Address: {getattr(wallet, 'wallet_address', 'N/A')}\n"
                f"Daily Limit: ${getattr(wallet, 'transaction_limits', {}).get('daily_limit', 0):.2f}\n"
                f"Limit Used: ${getattr(wallet, 'transaction_limits', {}).get('daily_used', 0):.2f}"
            )
            self.wallet_info_text.config(state=tk.DISABLED)
            
            # Transaction history
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete(1.0, tk.END)
            
            if wallet.transaction_history:
                for tx in reversed(wallet.transaction_history):
                    self.history_text.insert(tk.END, 
                        f"{tx['timestamp'][:19]} | {tx['type']} | {tx['amount']} {tx['crypto']}\n")
            else:
                self.history_text.insert(tk.END, "No transaction history.")
            
            self.history_text.config(state=tk.DISABLED)
    
    def update_market_data(self):
        """Update market data tab"""
        # Update price table
        for item in self.price_tree.get_children():
            self.price_tree.delete(item)
        
        for crypto, price in self.atm.crypto_prices.items():
            # Simulate price changes
            change = random.uniform(-5, 5)
            change_text = f"{change:+.1f}%"
            
            self.price_tree.insert('', tk.END, values=(
                crypto,
                f"${price:,.2f}",
                f"€{price * self.atm.fiat_currencies['EUR']:,.2f}",
                f"£{price * self.atm.fiat_currencies['GBP']:,.2f}",
                change_text
            ))
        
        # Update price chart
        self.update_price_chart()
        
        # Schedule next update
        self.root.after(10000, self.update_market_data)
    
    def update_price_chart(self):
        """Update price history chart"""
        self.price_ax.clear()
        
        # Simulate price history (in real app, this would come from API)
        days = 30
        for crypto, current_price in list(self.atm.crypto_prices.items())[:3]:  # Show first 3
            prices = [current_price * (1 + random.uniform(-0.5, 0.5) * i/days) 
                     for i in range(days, 0, -1)]
            self.price_ax.plot(range(days), prices, label=crypto, linewidth=2)
        
        self.price_ax.set_title('Price History (30 Days)', color='white')
        self.price_ax.set_xlabel('Days Ago', color='white')
        self.price_ax.set_ylabel('Price (USD)', color='white')
        self.price_ax.legend()
        self.price_ax.grid(True, alpha=0.3)
        self.price_ax.tick_params(colors='white')
        
        self.price_canvas.draw()
    
    def execute_buy(self):
        """Execute buy order"""
        crypto = self.crypto_var.get()
        amount_str = self.buy_amount_var.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        if not amount_str:
            messagebox.showerror("Error", "Please enter an amount")
            return
        
        try:
            amount = float(amount_str)
            fiat = self.fiat_var.get()
            
            result = self.atm.enhanced_buy_crypto(self.current_session, crypto, amount, fiat)
            
            if result['success']:
                messagebox.showinfo("Success", f"Purchase completed!\n"
                                        f"Received: {result['transaction']['crypto_amount']:.6f} {crypto}")
                self.update_dashboard()
                self.update_balances()
                self.update_wallet_info()
                self.buy_amount_var.set("")
            else:
                messagebox.showerror("Error", result['error'])
                
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")
    
    def execute_sell(self):
        """Execute sell order"""
        crypto = self.sell_crypto_var.get()
        amount_str = self.sell_amount_var.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        if not amount_str:
            messagebox.showerror("Error", "Please enter an amount")
            return
        
        try:
            amount = float(amount_str)
            
            # Get user's wallet
            user_wallets = [w for w in self.atm.wallets.values() 
                          if hasattr(w, 'owner') and w.owner == self.current_user]
            
            if user_wallets:
                wallet = user_wallets[0]
                result = self.atm.sell_crypto(wallet.wallet_id, crypto, amount)
                
                if result['success']:
                    messagebox.showinfo("Success", f"Sale completed!\n"
                                            f"Received: ${result['transaction']['net_usd']:.2f} USDT")
                    self.update_dashboard()
                    self.update_balances()
                    self.update_wallet_info()
                    self.sell_amount_var.set("")
                else:
                    messagebox.showerror("Error", result['error'])
        
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")
    
    def generate_qr(self):
        """Generate QR code for wallet address"""
        crypto = self.qr_crypto_var.get()
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        result = self.atm.generate_deposit_qr(self.current_session, crypto)
        if result['success']:
            # In a real implementation, you'd display the actual QR image
            # For this example, we'll show a placeholder
            self.qr_label.config(text=f"QR Code for {crypto}\nAddress: {result['wallet_address'][:20]}...")
        else:
            messagebox.showerror("Error", result['error'])
    
    def start_price_updates(self):
        """Start background price updates"""
        def update_prices():
            while self.current_user:  # Continue while user is logged in
                try:
                    # Simulate price changes
                    for crypto in self.atm.crypto_prices:
                        change = random.uniform(-0.01, 0.01)
                        self.atm.crypto_prices[crypto] *= (1 + change)
                    
                    time.sleep(10)  # Update every 10 seconds
                except Exception as e:
                    print(f"Price update error: {e}")
                    time.sleep(10)
        
        price_thread = threading.Thread(target=update_prices, daemon=True)
        price_thread.start()
    
    def logout(self):
        """Handle user logout"""
        if self.current_session:
            self.atm.auth_system.logout(self.current_session)
        
        self.current_user = None
        self.current_session = None
        self.show_login_screen()

# Main application
def main():
    # Create enhanced ATM system
    from enhanced_crypto_atm import EnhancedCryptoATM  # Import from previous code
    
    # Initialize ATM system
    atm_system = EnhancedCryptoATM()
    
    # Create demo data
    setup_demo_data(atm_system)
    
    # Create UI
    root = tk.Tk()
    app = CryptoATMUI(root, atm_system)
    
    # Start application
    root.mainloop()

def setup_demo_data(atm_system):
    """Setup demo data for the UI"""
    # Register demo user
    atm_system.register_user("demo", "password123", "demo@example.com", "+1234567890")
    
    # Login and create wallet
    success, session = atm_system.login("demo", "password123")
    if success:
        atm_system.create_wallet_for_user(session)
        
        # Add some demo balance
        user_wallets = [w for w in atm_system.wallets.values() 
                       if hasattr(w, 'owner') and w.owner == "demo"]
        if user_wallets:
            wallet = user_wallets[0]
            wallet.deposit('BTC', 0.1)
            wallet.deposit('ETH', 2.5)
            wallet.deposit('USDT', 1000.0)

if __name__ == "__main__":
    main()