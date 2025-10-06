import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import datetime
import hashlib
import random
import time
import threading
from PIL import Image, ImageTk
import io
import base64

# Fallback for matplotlib - use simple text-based charts if matplotlib not available
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Matplotlib not available. Using text-based charts.")

class SimpleCryptoATM:
    """Simplified ATM system for the UI"""
    def __init__(self):
        self.crypto_prices = {
            'BTC': 45000.0,
            'ETH': 3000.0,
            'LTC': 150.0,
            'USDT': 1.0
        }
        self.fiat_currencies = {
            'USD': 1.0,
            'EUR': 0.85,
            'GBP': 0.73
        }
        self.transaction_fee = 0.02
        self.users = {}
        self.wallets = {}
        self.sessions = {}
        
    def register_user(self, username, password, email, phone=None):
        if username in self.users:
            return False
        self.users[username] = {
            'password': password,  # In real app, hash this!
            'email': email,
            'phone': phone,
            'created_at': datetime.datetime.now().isoformat()
        }
        return True
    
    def login(self, username, password):
        if username not in self.users:
            return False, "User not found"
        if self.users[username]['password'] != password:
            return False, "Invalid password"
        
        session_id = hashlib.sha256(f"{username}{time.time()}".encode()).hexdigest()[:16]
        self.sessions[session_id] = {
            'username': username,
            'login_time': datetime.datetime.now().isoformat()
        }
        return True, session_id
    
    def create_wallet(self, username):
        wallet_id = hashlib.sha256(f"{username}{time.time()}".encode()).hexdigest()[:16]
        self.wallets[wallet_id] = {
            'owner': username,
            'balances': {'BTC': 0.0, 'ETH': 0.0, 'LTC': 0.0, 'USDT': 0.0},
            'transactions': [],
            'address': f"0x{hashlib.sha256(wallet_id.encode()).hexdigest()[:40]}"
        }
        return wallet_id
    
    def get_user_wallet(self, username):
        for wallet_id, wallet in self.wallets.items():
            if wallet['owner'] == username:
                return wallet_id, wallet
        return None, None
    
    def buy_crypto(self, username, crypto, fiat_amount, fiat_currency='USD'):
        wallet_id, wallet = self.get_user_wallet(username)
        if not wallet:
            return {'success': False, 'error': 'No wallet found'}
        
        if crypto not in self.crypto_prices:
            return {'success': False, 'error': 'Invalid cryptocurrency'}
        
        # Convert to USD
        usd_amount = fiat_amount / self.fiat_currencies[fiat_currency]
        fee = usd_amount * self.transaction_fee
        net_amount = usd_amount - fee
        crypto_amount = net_amount / self.crypto_prices[crypto]
        
        # Update wallet
        wallet['balances'][crypto] += crypto_amount
        
        # Record transaction
        transaction = {
            'type': 'BUY',
            'crypto': crypto,
            'fiat_amount': fiat_amount,
            'fiat_currency': fiat_currency,
            'crypto_amount': crypto_amount,
            'fee': fee,
            'timestamp': datetime.datetime.now().isoformat()
        }
        wallet['transactions'].append(transaction)
        
        return {'success': True, 'transaction': transaction}
    
    def sell_crypto(self, username, crypto, crypto_amount):
        wallet_id, wallet = self.get_user_wallet(username)
        if not wallet:
            return {'success': False, 'error': 'No wallet found'}
        
        if wallet['balances'][crypto] < crypto_amount:
            return {'success': False, 'error': 'Insufficient balance'}
        
        usd_value = crypto_amount * self.crypto_prices[crypto]
        fee = usd_value * self.transaction_fee
        net_usd = usd_value - fee
        
        # Update wallet
        wallet['balances'][crypto] -= crypto_amount
        wallet['balances']['USDT'] += net_usd
        
        transaction = {
            'type': 'SELL',
            'crypto': crypto,
            'crypto_amount': crypto_amount,
            'usd_value': usd_value,
            'net_usd': net_usd,
            'fee': fee,
            'timestamp': datetime.datetime.now().isoformat()
        }
        wallet['transactions'].append(transaction)
        
        return {'success': True, 'transaction': transaction}
    
    def get_portfolio_value(self, username):
        wallet_id, wallet = self.get_user_wallet(username)
        if not wallet:
            return {'success': False, 'error': 'No wallet found'}
        
        total_value = 0.0
        breakdown = {}
        
        for crypto, balance in wallet['balances'].items():
            value = balance * self.crypto_prices[crypto]
            breakdown[crypto] = {
                'balance': balance,
                'value_usd': value
            }
            total_value += value
        
        return {
            'success': True,
            'total_value': total_value,
            'breakdown': breakdown
        }

class CryptoATMUI:
    def __init__(self, root):
        self.root = root
        self.atm = SimpleCryptoATM()
        self.current_user = None
        self.current_session = None
        
        # Setup demo data
        self.setup_demo_data()
        
        # Configure window
        self.root.title("Crypto ATM System")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Setup styles
        self.setup_styles()
        
        # Create main container
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.show_login_screen()
    
    def setup_styles(self):
        """Setup basic styles"""
        style = ttk.Style()
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('TButton', font=('Arial', 10))
        style.configure('Accent.TButton', background='#4CAF50', foreground='white')
    
    def setup_demo_data(self):
        """Setup demo user and wallet"""
        self.atm.register_user("demo", "demo123", "demo@example.com")
        self.atm.create_wallet("demo")
        
        # Add some demo balance
        wallet_id, wallet = self.atm.get_user_wallet("demo")
        if wallet:
            wallet['balances']['BTC'] = 0.1
            wallet['balances']['ETH'] = 2.5
            wallet['balances']['USDT'] = 1000.0
    
    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Display login screen"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="Crypto ATM System", style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Login frame
        login_frame = ttk.Frame(self.main_frame)
        login_frame.pack(pady=20)
        
        ttk.Label(login_frame, text="Username:").grid(row=0, column=0, sticky=tk.W, pady=10, padx=5)
        self.username_entry = ttk.Entry(login_frame, width=25, font=('Arial', 12))
        self.username_entry.grid(row=0, column=1, pady=10, padx=5)
        self.username_entry.insert(0, "demo")  # Demo username
        
        ttk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky=tk.W, pady=10, padx=5)
        self.password_entry = ttk.Entry(login_frame, width=25, show="*", font=('Arial', 12))
        self.password_entry.grid(row=1, column=1, pady=10, padx=5)
        self.password_entry.insert(0, "demo123")  # Demo password
        
        # Buttons
        button_frame = ttk.Frame(login_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Login", command=self.login, style='Accent.TButton', 
                  width=15).pack(pady=10)
        
        ttk.Button(button_frame, text="Register", command=self.show_registration, 
                  width=15).pack(pady=5)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda e: self.login())
    
    def show_registration(self):
        """Show registration dialog"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Register")
        reg_window.geometry("350x250")
        
        ttk.Label(reg_window, text="Username:").pack(pady=5)
        username_entry = ttk.Entry(reg_window, width=25)
        username_entry.pack(pady=5)
        
        ttk.Label(reg_window, text="Password:").pack(pady=5)
        password_entry = ttk.Entry(reg_window, width=25, show="*")
        password_entry.pack(pady=5)
        
        ttk.Label(reg_window, text="Email:").pack(pady=5)
        email_entry = ttk.Entry(reg_window, width=25)
        email_entry.pack(pady=5)
        
        def register():
            if self.atm.register_user(username_entry.get(), password_entry.get(), email_entry.get()):
                messagebox.showinfo("Success", "Registration successful!")
                reg_window.destroy()
            else:
                messagebox.showerror("Error", "Username already exists")
        
        ttk.Button(reg_window, text="Register", command=register, style='Accent.TButton').pack(pady=20)
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        success, result = self.atm.login(username, password)
        if success:
            self.current_session = result
            self.current_user = username
            
            # Create wallet if doesn't exist
            wallet_id, wallet = self.atm.get_user_wallet(username)
            if not wallet:
                self.atm.create_wallet(username)
            
            self.show_dashboard()
        else:
            messagebox.showerror("Login Failed", result)
    
    def show_dashboard(self):
        """Show main dashboard"""
        self.clear_frame()
        self.root.unbind('<Return>')
        
        # Header
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(header_frame, text=f"Welcome, {self.current_user}!", 
                 style='Title.TLabel').pack(side=tk.LEFT)
        ttk.Button(header_frame, text="Logout", command=self.logout).pack(side=tk.RIGHT)
        
        # Create tabs
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.create_dashboard_tab(notebook)
        self.create_buy_tab(notebook)
        self.create_sell_tab(notebook)
        self.create_wallet_tab(notebook)
        self.create_market_tab(notebook)
        
        # Start price updates
        self.start_price_updates()
    
    def create_dashboard_tab(self, notebook):
        """Create dashboard tab"""
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Dashboard")
        
        # Portfolio summary
        summary_frame = ttk.LabelFrame(tab, text="Portfolio Summary", padding=10)
        summary_frame.pack(fill=tk.X, pady=5, padx=5)
        
        self.portfolio_text = scrolledtext.ScrolledText(summary_frame, height=8, width=80)
        self.portfolio_text.pack(fill=tk.BOTH, expand=True)
        self.portfolio_text.config(state=tk.DISABLED)
        
        # Recent transactions
        trans_frame = ttk.LabelFrame(tab, text="Recent Transactions", padding=10)
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=5, padx=5)
        
        self.transactions_text = scrolledtext.ScrolledText(trans_frame, height=10, width=80)
        self.transactions_text.pack(fill=tk.BOTH, expand=True)
        self.transactions_text.config(state=tk.DISABLED)
        
        self.update_dashboard()
    
    def create_buy_tab(self, notebook):
        """Create buy tab"""
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Buy Crypto")
        
        # Currency selection
        currency_frame = ttk.Frame(tab)
        currency_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(currency_frame, text="Currency:").pack(side=tk.LEFT, padx=5)
        self.fiat_var = tk.StringVar(value='USD')
        ttk.Combobox(currency_frame, textvariable=self.fiat_var, 
                    values=list(self.atm.fiat_currencies.keys()), 
                    state='readonly', width=10).pack(side=tk.LEFT, padx=5)
        
        # Crypto selection
        crypto_frame = ttk.LabelFrame(tab, text="Select Cryptocurrency", padding=10)
        crypto_frame.pack(fill=tk.X, pady=10, padx=5)
        
        self.crypto_var = tk.StringVar()
        for i, crypto in enumerate(self.atm.crypto_prices.keys()):
            rb = ttk.Radiobutton(crypto_frame, text=crypto, variable=self.crypto_var, value=crypto)
            rb.grid(row=i//2, column=i%2, sticky=tk.W, padx=10, pady=5)
        
        # Amount input
        amount_frame = ttk.Frame(tab)
        amount_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(amount_frame, text="Amount:").pack(side=tk.LEFT, padx=5)
        self.buy_amount = tk.StringVar()
        ttk.Entry(amount_frame, textvariable=self.buy_amount, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Label(amount_frame, textvariable=self.fiat_var).pack(side=tk.LEFT, padx=5)
        
        # Preview
        self.preview_label = ttk.Label(tab, text="", font=('Arial', 10))
        self.preview_label.pack(pady=5)
        
        # Buy button
        ttk.Button(tab, text="Buy Now", command=self.execute_buy, style='Accent.TButton').pack(pady=10)
        
        # Bind updates
        self.buy_amount.trace('w', self.update_buy_preview)
        self.crypto_var.trace('w', self.update_buy_preview)
        self.fiat_var.trace('w', self.update_buy_preview)
    
    def create_sell_tab(self, notebook):
        """Create sell tab"""
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Sell Crypto")
        
        # Balances
        balances_frame = ttk.LabelFrame(tab, text="Your Balances", padding=10)
        balances_frame.pack(fill=tk.X, pady=10, padx=5)
        
        self.balances_text = scrolledtext.ScrolledText(balances_frame, height=6, width=80)
        self.balances_text.pack(fill=tk.BOTH, expand=True)
        self.balances_text.config(state=tk.DISABLED)
        
        # Sell form
        form_frame = ttk.LabelFrame(tab, text="Sell Cryptocurrency", padding=10)
        form_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Label(form_frame, text="Cryptocurrency:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.sell_crypto_var = tk.StringVar()
        ttk.Combobox(form_frame, textvariable=self.sell_crypto_var,
                    values=list(self.atm.crypto_prices.keys()), state='readonly', width=15).grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Amount:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.sell_amount = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.sell_amount, width=15).grid(row=1, column=1, pady=5, padx=5)
        
        # Preview
        self.sell_preview_label = ttk.Label(form_frame, text="")
        self.sell_preview_label.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Sell button
        ttk.Button(form_frame, text="Sell Now", command=self.execute_sell).grid(row=3, column=0, columnspan=2, pady=10)
        
        self.sell_crypto_var.trace('w', self.update_sell_preview)
        self.sell_amount.trace('w', self.update_sell_preview)
        
        self.update_balances()
    
    def create_wallet_tab(self, notebook):
        """Create wallet tab"""
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="My Wallet")
        
        # Wallet info
        info_frame = ttk.LabelFrame(tab, text="Wallet Information", padding=10)
        info_frame.pack(fill=tk.X, pady=10, padx=5)
        
        self.wallet_text = scrolledtext.ScrolledText(info_frame, height=4, width=80)
        self.wallet_text.pack(fill=tk.BOTH, expand=True)
        self.wallet_text.config(state=tk.DISABLED)
        
        # Transaction history
        history_frame = ttk.LabelFrame(tab, text="Transaction History", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=5)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=10, width=80)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        self.history_text.config(state=tk.DISABLED)
        
        self.update_wallet_info()
    
    def create_market_tab(self, notebook):
        """Create market tab"""
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Market Data")
        
        # Prices table
        prices_frame = ttk.LabelFrame(tab, text="Current Prices", padding=10)
        prices_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=5)
        
        self.prices_text = scrolledtext.ScrolledText(prices_frame, height=15, width=80)
        self.prices_text.pack(fill=tk.BOTH, expand=True)
        self.prices_text.config(state=tk.DISABLED)
        
        self.update_market_data()
    
    def update_dashboard(self):
        """Update dashboard data"""
        if self.current_user:
            portfolio = self.atm.get_portfolio_value(self.current_user)
            
            if portfolio['success']:
                # Update portfolio summary
                self.portfolio_text.config(state=tk.NORMAL)
                self.portfolio_text.delete(1.0, tk.END)
                
                self.portfolio_text.insert(tk.END, f"Total Portfolio Value: ${portfolio['total_value']:,.2f} USD\n\n")
                self.portfolio_text.insert(tk.END, "Asset Breakdown:\n")
                
                for crypto, data in portfolio['breakdown'].items():
                    if data['balance'] > 0:
                        self.portfolio_text.insert(tk.END, 
                            f"{crypto}: {data['balance']:.6f} (${data['value_usd']:.2f})\n")
                
                self.portfolio_text.config(state=tk.DISABLED)
                
                # Update transactions
                wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
                if wallet:
                    self.transactions_text.config(state=tk.NORMAL)
                    self.transactions_text.delete(1.0, tk.END)
                    
                    recent_tx = wallet['transactions'][-10:] if wallet['transactions'] else []
                    if recent_tx:
                        for tx in reversed(recent_tx):
                            self.transactions_text.insert(tk.END, 
                                f"{tx['timestamp'][:16]} | {tx['type']} | {tx.get('crypto_amount', 0):.6f} {tx.get('crypto', '')}\n")
                    else:
                        self.transactions_text.insert(tk.END, "No transactions yet.")
                    
                    self.transactions_text.config(state=tk.DISABLED)
        
        self.root.after(5000, self.update_dashboard)
    
    def update_buy_preview(self, *args):
        """Update buy preview"""
        try:
            crypto = self.crypto_var.get()
            amount_str = self.buy_amount.get()
            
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
        except ValueError:
            self.preview_label.config(text="Invalid amount")
    
    def update_sell_preview(self, *args):
        """Update sell preview"""
        try:
            crypto = self.sell_crypto_var.get()
            amount_str = self.sell_amount.get()
            
            if crypto and amount_str:
                amount = float(amount_str)
                price = self.atm.crypto_prices[crypto]
                usd_value = amount * price
                fee = usd_value * self.atm.transaction_fee
                net_usd = usd_value - fee
                
                self.sell_preview_label.config(
                    text=f"Preview: ${net_usd:.2f} USD (Fee: ${fee:.2f})"
                )
        except ValueError:
            self.sell_preview_label.config(text="Invalid amount")
    
    def update_balances(self):
        """Update balances display"""
        wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
        if wallet:
            self.balances_text.config(state=tk.NORMAL)
            self.balances_text.delete(1.0, tk.END)
            
            for crypto, balance in wallet['balances'].items():
                if balance > 0:
                    value = balance * self.atm.crypto_prices[crypto]
                    self.balances_text.insert(tk.END, f"{crypto}: {balance:.6f} (${value:.2f})\n")
            
            if self.balances_text.get(1.0, tk.END).strip() == "":
                self.balances_text.insert(tk.END, "No balances yet.")
            
            self.balances_text.config(state=tk.DISABLED)
    
    def update_wallet_info(self):
        """Update wallet information"""
        wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
        if wallet:
            # Wallet info
            self.wallet_text.config(state=tk.NORMAL)
            self.wallet_text.delete(1.0, tk.END)
            self.wallet_text.insert(tk.END, 
                f"Wallet ID: {wallet_id}\n"
                f"Address: {wallet['address']}\n"
                f"Owner: {self.current_user}\n"
                f"Transactions: {len(wallet['transactions'])}"
            )
            self.wallet_text.config(state=tk.DISABLED)
            
            # Transaction history
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete(1.0, tk.END)
            
            if wallet['transactions']:
                for tx in reversed(wallet['transactions']):
                    self.history_text.insert(tk.END, 
                        f"{tx['timestamp'][:19]} | {tx['type']} | "
                        f"{tx.get('crypto_amount', 0):.6f} {tx.get('crypto', '')}\n")
            else:
                self.history_text.insert(tk.END, "No transaction history.")
            
            self.history_text.config(state=tk.DISABLED)
    
    def update_market_data(self):
        """Update market data"""
        self.prices_text.config(state=tk.NORMAL)
        self.prices_text.delete(1.0, tk.END)
        
        self.prices_text.insert(tk.END, "Current Cryptocurrency Prices:\n\n")
        
        for crypto, price in self.atm.crypto_prices.items():
            self.prices_text.insert(tk.END, 
                f"{crypto}: ${price:,.2f} USD\n"
                f"       €{price * self.atm.fiat_currencies['EUR']:,.2f} EUR\n"
                f"       £{price * self.atm.fiat_currencies['GBP']:,.2f} GBP\n\n"
            )
        
        self.prices_text.config(state=tk.DISABLED)
        
        self.root.after(10000, self.update_market_data)
    
    def execute_buy(self):
        """Execute buy order"""
        crypto = self.crypto_var.get()
        amount_str = self.buy_amount.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        try:
            amount = float(amount_str)
            fiat = self.fiat_var.get()
            
            result = self.atm.buy_crypto(self.current_user, crypto, amount, fiat)
            
            if result['success']:
                messagebox.showinfo("Success", 
                    f"Purchased {result['transaction']['crypto_amount']:.6f} {crypto}!")
                self.buy_amount.set("")
                self.update_dashboard()
                self.update_balances()
                self.update_wallet_info()
            else:
                messagebox.showerror("Error", result['error'])
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
    
    def execute_sell(self):
        """Execute sell order"""
        crypto = self.sell_crypto_var.get()
        amount_str = self.sell_amount.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        try:
            amount = float(amount_str)
            result = self.atm.sell_crypto(self.current_user, crypto, amount)
            
            if result['success']:
                messagebox.showinfo("Success", 
                    f"Sold {amount} {crypto} for ${result['transaction']['net_usd']:.2f}!")
                self.sell_amount.set("")
                self.update_dashboard()
                self.update_balances()
                self.update_wallet_info()
            else:
                messagebox.showerror("Error", result['error'])
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
    
    def start_price_updates(self):
        """Start background price updates"""
        def update_prices():
            while self.current_user:
                try:
                    # Simulate price changes
                    for crypto in self.atm.crypto_prices:
                        change = random.uniform(-0.02, 0.02)
                        self.atm.crypto_prices[crypto] *= (1 + change)
                    
                    time.sleep(10)
                except:
                    time.sleep(10)
        
        threading.Thread(target=update_prices, daemon=True).start()
    
    def logout(self):
        """Handle logout"""
        self.current_user = None
        self.current_session = None
        self.show_login_screen()

def main():
    root = tk.Tk()
    app = CryptoATMUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()