    def animated_logout(self):
        """Logout with animation"""
        # Create logout message
        logout_label = ttk.Label(self.main_frame, text="👋 Logging out...", 
                                style='Title.TLabel')
        logout_label.place(relx=0.5, rely=0.5, anchor='center')
        
        # Fade out effect
        def fade_out():
            self.current_user = None
            self.current_session = None
            logout_label.destroy()
            self.show_animated_login_screen()
        
        self.root.after(1500, fade_out)

    def execute_buy(self):
        """Execute buy order with animations"""
        crypto = self.crypto_var.get()
        amount_str = self.buy_amount.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        try:
            amount = float(amount_str)
            fiat = self.fiat_var.get()
            
            # Show processing animation
            processing_label = ttk.Label(self.main_frame, text="⏳ Processing transaction...", 
                                       foreground='#FF9800', font=('Arial', 12, 'bold'))
            processing_label.place(relx=0.5, rely=0.6, anchor='center')
            
            def complete_buy():
                result = self.atm.buy_crypto(self.current_user, crypto, amount, fiat)
                processing_label.destroy()
                
                if result['success']:
                    # Success animation
                    success_label = ttk.Label(self.main_frame, 
                                            text=f"✅ Purchased {result['transaction']['crypto_amount']:.6f} {crypto}!",
                                            foreground='#4CAF50', font=('Arial', 12, 'bold'))
                    success_label.place(relx=0.5, rely=0.6, anchor='center')
                    
                    self.buy_amount.set("")
                    self.update_animated_dashboard()
                    self.update_balances_chart()
                    self.update_wallet_info()
                    
                    # Remove success message after delay
                    self.root.after(2000, success_label.destroy)
                else:
                    messagebox.showerror("Error", result['error'])
            
            self.root.after(1000, complete_buy)
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")

    def execute_sell(self):
        """Execute sell order with animations"""
        crypto = self.sell_crypto_var.get()
        amount_str = self.sell_amount.get()
        
        if not crypto:
            messagebox.showerror("Error", "Please select a cryptocurrency")
            return
        
        try:
            amount = float(amount_str)
            
            # Show processing animation
            processing_label = ttk.Label(self.main_frame, text="⏳ Processing transaction...", 
                                       foreground='#FF9800', font=('Arial', 12, 'bold'))
            processing_label.place(relx=0.5, rely=0.6, anchor='center')
            
            def complete_sell():
                result = self.atm.sell_crypto(self.current_user, crypto, amount)
                processing_label.destroy()
                
                if result['success']:
                    # Success animation
                    success_label = ttk.Label(self.main_frame,
                                            text=f"✅ Sold {amount} {crypto} for ${result['transaction']['net_usd']:.2f}!",
                                            foreground='#4CAF50', font=('Arial', 12, 'bold'))
                    success_label.place(relx=0.5, rely=0.6, anchor='center')
                    
                    self.sell_amount.set("")
                    self.update_animated_dashboard()
                    self.update_balances_chart()
                    self.update_wallet_info()
                    
                    # Remove success message after delay
                    self.root.after(2000, success_label.destroy)
                else:
                    messagebox.showerror("Error", result['error'])
            
            self.root.after(1000, complete_sell)
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")

# Missing SimpleCryptoATM class definition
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
            'password': password,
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

def main():
    root = tk.Tk()
    app = AnimatedCryptoATMUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()