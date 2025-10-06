import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import datetime
import hashlib
import random
import time
import threading
from PIL import Image, ImageTk, ImageDraw
import io
import base64
import math

class Animations:
    @staticmethod
    def fade_in(widget, duration=300):
        """Fade in animation"""
        def fade(alpha):
            if alpha < 1:
                alpha += 0.05
                widget.configure(style=f"Fade.TLabel")
                widget.after(int(duration/20), lambda: fade(alpha))
        
        fade(0)

    @staticmethod
    def slide_in(widget, start_x, end_x, duration=400):
        """Slide in animation from left"""
        def slide(x):
            if x < end_x:
                x += (end_x - start_x) / 20
                widget.place(x=x, rely=0.5, anchor='w')
                widget.after(int(duration/20), lambda: slide(x))
        
        widget.place(x=start_x, rely=0.5, anchor='w')
        slide(start_x)

    @staticmethod
    def pulse_widget(widget, original_bg, pulse_color, duration=1000):
        """Pulse animation for important elements"""
        def pulse(phase):
            if phase < math.pi * 2:
                intensity = (math.sin(phase) + 1) / 2  # 0 to 1
                r1, g1, b1 = original_bg
                r2, g2, b2 = pulse_color
                r = int(r1 + (r2 - r1) * intensity)
                g = int(g1 + (g2 - g1) * intensity)
                b = int(b1 + (b2 - b1) * intensity)
                color = f'#{r:02x}{g:02x}{b:02x}'
                widget.configure(background=color)
                widget.after(50, lambda: pulse(phase + 0.2))
            else:
                widget.configure(background=original_bg)
        
        # Convert hex to RGB
        if original_bg.startswith('#'):
            original_bg = tuple(int(original_bg[i:i+2], 16) for i in (1, 3, 5))
        if pulse_color.startswith('#'):
            pulse_color = tuple(int(pulse_color[i:i+2], 16) for i in (1, 3, 5))
        
        pulse(0)

    @staticmethod
    def typewriter_effect(label, text, delay=50):
        """Typewriter text animation"""
        def type_char(i):
            if i < len(text):
                label.config(text=text[:i+1])
                label.after(delay, lambda: type_char(i+1))
        
        label.config(text="")
        type_char(0)

    @staticmethod
    def progress_bar_animation(progressbar, duration=2000):
        """Animate progress bar filling"""
        def animate(step):
            if step <= 100:
                progressbar['value'] = step
                progressbar.after(int(duration/100), lambda: animate(step + 1))
        
        progressbar['value'] = 0
        animate(0)

    @staticmethod
    def coin_flip_animation(canvas, duration=1000):
        """Coin flip animation for transactions"""
        def flip(frame):
            if frame < 10:
                # Draw coin at different angles
                canvas.delete("coin")
                angle = frame * 36  # 10 frames for 360 degrees
                canvas.create_oval(50, 50, 150, 150, fill="#FFD700", tags="coin")
                canvas.after(int(duration/10), lambda: flip(frame + 1))
        
        flip(0)

    @staticmethod
    def price_change_animation(label, old_price, new_price, duration=1000):
        """Animate price changes"""
        def animate(step):
            if step <= 100:
                current_price = old_price + (new_price - old_price) * (step / 100)
                color = "#4CAF50" if new_price >= old_price else "#F44336"
                label.config(text=f"${current_price:,.2f}", foreground=color)
                label.after(int(duration/100), lambda: animate(step + 1))
        
        animate(0)

class AnimatedCryptoATMUI:
    def __init__(self, root):
        self.root = root
        self.atm = SimpleCryptoATM()
        self.current_user = None
        self.current_session = None
        self.animation_running = False
        
        # Configure window with animation-friendly settings
        self.root.title("🚀 Animated Crypto ATM System")
        self.root.geometry("1100x750")
        self.root.configure(bg='#1a1a2e')
        
        # Setup demo data
        self.setup_demo_data()
        
        # Setup enhanced styles for animations
        self.setup_animated_styles()
        
        # Create main container
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Show animated login screen
        self.show_animated_login_screen()
        
        # Start background animations
        self.start_background_animations()

    def setup_animated_styles(self):
        """Setup styles with animation support"""
        style = ttk.Style()
        
        # Modern color scheme
        colors = {
            'bg': '#1a1a2e',
            'card_bg': '#16213e',
            'accent': '#0f3460',
            'primary': '#e94560',
            'success': '#4CAF50',
            'warning': '#FF9800',
            'text': '#ffffff'
        }
        
        style.configure('TFrame', background=colors['bg'])
        style.configure('TLabel', background=colors['bg'], foreground=colors['text'], font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 18, 'bold'), foreground=colors['primary'])
        style.configure('Card.TFrame', background=colors['card_bg'], relief='raised', borderwidth=2)
        
        # Animated button styles
        style.configure('Primary.TButton', background=colors['primary'], foreground='white')
        style.configure('Success.TButton', background=colors['success'], foreground='white')
        style.configure('Accent.TButton', background=colors['accent'], foreground='white')

    def setup_demo_data(self):
        """Setup demo user with animated welcome"""
        self.atm.register_user("demo", "demo123", "demo@example.com")
        self.atm.create_wallet("demo")
        
        wallet_id, wallet = self.atm.get_user_wallet("demo")
        if wallet:
            wallet['balances']['BTC'] = 0.1
            wallet['balances']['ETH'] = 2.5
            wallet['balances']['USDT'] = 1000.0

    def clear_frame(self):
        """Clear frame with fade out animation"""
        if hasattr(self, 'main_frame'):
            for widget in self.main_frame.winfo_children():
                widget.destroy()

    def create_animated_background(self, parent):
        """Create animated background with moving particles"""
        canvas = tk.Canvas(parent, bg='#1a1a2e', highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        
        particles = []
        for _ in range(30):
            x = random.randint(0, 1100)
            y = random.randint(0, 750)
            size = random.randint(1, 3)
            speed = random.uniform(0.5, 2)
            particle = canvas.create_oval(x, y, x+size, y+size, fill='#e94560', outline='')
            particles.append({'id': particle, 'x': x, 'y': y, 'speed': speed, 'size': size})
        
        def animate_particles():
            for p in particles:
                canvas.move(p['id'], 0, p['speed'])
                p['y'] += p['speed']
                if p['y'] > 750:
                    canvas.coords(p['id'], p['x'], -10, p['x']+p['size'], -10+p['size'])
                    p['y'] = -10
            canvas.after(50, animate_particles)
        
        animate_particles()
        return canvas

    def show_animated_login_screen(self):
        """Show login screen with animations"""
        self.clear_frame()
        
        # Animated background
        bg_canvas = self.create_animated_background(self.main_frame)
        
        # Login container with slide-in animation
        login_container = ttk.Frame(bg_canvas, style='Card.TFrame', padding=30)
        login_container.place(relx=0.5, rely=0.5, anchor='center', width=400, height=450)
        
        # Title with typewriter effect
        title_label = ttk.Label(login_container, text="", style='Title.TLabel')
        title_label.pack(pady=20)
        Animations.typewriter_effect(title_label, "Crypto ATM System", 30)
        
        # Login form with sequential appearance
        form_frame = ttk.Frame(login_container)
        form_frame.pack(pady=20, fill=tk.BOTH, expand=True)
        
        # Animated form elements
        elements = []
        
        ttk.Label(form_frame, text="Username:", font=('Arial', 11)).pack(pady=8)
        username_entry = ttk.Entry(form_frame, font=('Arial', 11), width=25)
        username_entry.pack(pady=5)
        username_entry.insert(0, "demo")
        elements.append(username_entry)
        
        ttk.Label(form_frame, text="Password:", font=('Arial', 11)).pack(pady=8)
        password_entry = ttk.Entry(form_frame, font=('Arial', 11), width=25, show="*")
        password_entry.pack(pady=5)
        password_entry.insert(0, "demo123")
        elements.append(password_entry)
        
        # Animate form elements sequentially
        def animate_form_elements(index=0):
            if index < len(elements):
                elem = elements[index]
                elem.configure(state='disabled')  # Disable initially
                # Simulate fade-in by enabling after delay
                login_container.after(index * 200, lambda e=elem: e.configure(state='normal'))
                animate_form_elements(index + 1)
        
        animate_form_elements()
        
        # Buttons with hover animations
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(pady=30)
        
        login_btn = ttk.Button(button_frame, text="Login", command=self.login, 
                              style='Primary.TButton', width=15)
        login_btn.pack(pady=10)
        
        register_btn = ttk.Button(button_frame, text="Register", command=self.show_animated_registration,
                                 style='Accent.TButton', width=15)
        register_btn.pack(pady=5)
        
        # Add hover effects
        def on_enter(e, btn):
            btn.configure(style='Success.TButton')
        
        def on_leave(e, btn):
            btn.configure(style='Primary.TButton' if btn == login_btn else 'Accent.TButton')
        
        login_btn.bind("<Enter>", lambda e: on_enter(e, login_btn))
        login_btn.bind("<Leave>", lambda e: on_leave(e, login_btn))
        register_btn.bind("<Enter>", lambda e: on_enter(e, register_btn))
        register_btn.bind("<Leave>", lambda e: on_leave(e, register_btn))
        
        self.username_entry = username_entry
        self.password_entry = password_entry
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda e: self.login())

    def show_animated_registration(self):
        """Show registration with animations"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("🌟 Register New Account")
        reg_window.geometry("400x350")
        reg_window.configure(bg='#1a1a2e')
        reg_window.transient(self.root)
        reg_window.grab_set()
        
        # Center the window
        reg_window.update_idletasks()
        x = (reg_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (reg_window.winfo_screenheight() // 2) - (350 // 2)
        reg_window.geometry(f"400x350+{x}+{y}")
        
        container = ttk.Frame(reg_window, style='Card.TFrame', padding=20)
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(container, text="Create Account", style='Title.TLabel').pack(pady=10)
        
        entries = []
        labels = ["Username:", "Password:", "Email:", "Phone:"]
        
        for i, label_text in enumerate(labels):
            ttk.Label(container, text=label_text).pack(pady=5)
            entry = ttk.Entry(container, width=25)
            entry.pack(pady=5)
            entries.append(entry)
            
            # Animate entry appearance
            entry.configure(state='disabled')
            reg_window.after(i * 150, lambda e=entry: e.configure(state='normal'))
        
        def register():
            if self.atm.register_user(entries[0].get(), entries[1].get(), 
                                    entries[2].get(), entries[3].get() or None):
                # Success animation
                success_label = ttk.Label(container, text="✅ Registration Successful!", 
                                        foreground='#4CAF50', font=('Arial', 10, 'bold'))
                success_label.pack(pady=10)
                reg_window.after(1000, reg_window.destroy)
            else:
                messagebox.showerror("Error", "Username already exists")
        
        ttk.Button(container, text="Register", command=register, 
                  style='Success.TButton').pack(pady=20)

    def login(self):
        """Animated login process"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        # Show loading animation
        loading_label = ttk.Label(self.main_frame, text="Logging in...", 
                                 foreground='#FF9800', font=('Arial', 12, 'bold'))
        loading_label.place(relx=0.5, rely=0.8, anchor='center')
        
        # Progress bar
        progress = ttk.Progressbar(self.main_frame, mode='indeterminate', length=300)
        progress.place(relx=0.5, rely=0.85, anchor='center')
        progress.start(10)
        
        def attempt_login():
            success, result = self.atm.login(username, password)
            
            self.root.after(1500, lambda: complete_login(success, result))
        
        def complete_login(success, result):
            progress.stop()
            progress.destroy()
            loading_label.destroy()
            
            if success:
                self.current_session = result
                self.current_user = username
                
                # Success animation
                success_label = ttk.Label(self.main_frame, text="✅ Login Successful!", 
                                        foreground='#4CAF50', font=('Arial', 14, 'bold'))
                success_label.place(relx=0.5, rely=0.8, anchor='center')
                
                self.root.after(1000, lambda: [success_label.destroy(), self.show_animated_dashboard()])
            else:
                messagebox.showerror("Login Failed", result)
        
        threading.Thread(target=attempt_login, daemon=True).start()

    def show_animated_dashboard(self):
        """Show dashboard with entrance animations"""
        self.clear_frame()
        self.root.unbind('<Return>')
        
        # Header with slide-in animation
        header_frame = ttk.Frame(self.main_frame, style='Card.TFrame', padding=15)
        header_frame.pack(fill=tk.X, pady=10, padx=5)
        
        welcome_label = ttk.Label(header_frame, text=f"", style='Title.TLabel')
        welcome_label.pack(side=tk.LEFT)
        Animations.typewriter_effect(welcome_label, f"Welcome, {self.current_user}! 👋", 40)
        
        logout_btn = ttk.Button(header_frame, text="Logout", command=self.animated_logout,
                               style='Accent.TButton')
        logout_btn.pack(side=tk.RIGHT)
        
        # Create animated tabs
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create tabs with different entrance animations
        tabs_data = [
            ("Dashboard", self.create_animated_dashboard_tab, "slide"),
            ("Buy Crypto", self.create_animated_buy_tab, "fade"),
            ("Sell Crypto", self.create_animated_sell_tab, "slide"),
            ("My Wallet", self.create_animated_wallet_tab, "fade"),
            ("Market Data", self.create_animated_market_tab, "slide")
        ]
        
        for tab_name, create_func, anim_type in tabs_data:
            tab = ttk.Frame(notebook)
            notebook.add(tab, text=tab_name)
            create_func(tab, anim_type)
        
        # Start background animations
        self.start_price_updates()
        self.start_ui_animations()

    def create_animated_dashboard_tab(self, parent, anim_type):
        """Create dashboard tab with animations"""
        # Portfolio summary with pulse animation
        summary_frame = ttk.LabelFrame(parent, text="💰 Portfolio Summary", padding=15)
        summary_frame.pack(fill=tk.X, pady=10, padx=10)
        
        self.portfolio_value_label = ttk.Label(summary_frame, text="Loading...", 
                                              font=('Arial', 16, 'bold'), foreground='#4CAF50')
        self.portfolio_value_label.pack(pady=10)
        
        # Animated balances display
        self.balances_canvas = tk.Canvas(summary_frame, height=120, bg='#16213e', highlightthickness=0)
        self.balances_canvas.pack(fill=tk.X, pady=10)
        
        # Recent transactions with scroll animation
        trans_frame = ttk.LabelFrame(parent, text="📋 Recent Transactions", padding=15)
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        self.transactions_text = scrolledtext.ScrolledText(trans_frame, height=8, width=80,
                                                         bg='#16213e', fg='white', 
                                                         font=('Consolas', 9))
        self.transactions_text.pack(fill=tk.BOTH, expand=True)
        self.transactions_text.config(state=tk.DISABLED)
        
        self.update_animated_dashboard()

    def create_animated_buy_tab(self, parent, anim_type):
        """Create buy tab with animations"""
        # Currency selection with hover effects
        currency_frame = ttk.Frame(parent)
        currency_frame.pack(fill=tk.X, pady=15, padx=10)
        
        ttk.Label(currency_frame, text="💱 Currency:", font=('Arial', 11)).pack(side=tk.LEFT)
        self.fiat_var = tk.StringVar(value='USD')
        currency_combo = ttk.Combobox(currency_frame, textvariable=self.fiat_var,
                                     values=list(self.atm.fiat_currencies.keys()), 
                                     state='readonly', width=10)
        currency_combo.pack(side=tk.LEFT, padx=10)
        
        # Crypto selection with animated cards
        crypto_frame = ttk.LabelFrame(parent, text="🎯 Select Cryptocurrency", padding=15)
        crypto_frame.pack(fill=tk.X, pady=15, padx=10)
        
        self.crypto_var = tk.StringVar()
        crypto_container = ttk.Frame(crypto_frame)
        crypto_container.pack()
        
        cryptos = list(self.atm.crypto_prices.keys())
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
        
        for i, crypto in enumerate(cryptos):
            card = ttk.Frame(crypto_container, style='Card.TFrame', padding=10)
            card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky='nsew')
            
            rb = ttk.Radiobutton(card, text=crypto, variable=self.crypto_var, 
                                value=crypto, command=self.update_buy_preview)
            rb.pack()
            
            # Price label with animation
            price_label = ttk.Label(card, text="", font=('Arial', 9), foreground=colors[i])
            price_label.pack()
            self.animate_price_label(price_label, crypto)
        
        # Amount input with validation animation
        amount_frame = ttk.Frame(parent)
        amount_frame.pack(fill=tk.X, pady=15, padx=10)
        
        ttk.Label(amount_frame, text="💵 Amount:", font=('Arial', 11)).pack(side=tk.LEFT)
        self.buy_amount = tk.StringVar()
        amount_entry = ttk.Entry(amount_frame, textvariable=self.buy_amount, 
                                width=15, font=('Arial', 11))
        amount_entry.pack(side=tk.LEFT, padx=10)
        ttk.Label(amount_frame, textvariable=self.fiat_var).pack(side=tk.LEFT)
        
        # Preview with typewriter effect
        self.preview_label = ttk.Label(parent, text="", font=('Arial', 12, 'bold'), 
                                      foreground='#FFD700')
        self.preview_label.pack(pady=10)
        
        # Buy button with pulse animation
        buy_btn = ttk.Button(parent, text="🚀 Buy Now", command=self.animated_buy,
                            style='Success.TButton', width=20)
        buy_btn.pack(pady=20)
        
        # Bind animations
        self.buy_amount.trace('w', self.update_buy_preview)
        self.crypto_var.trace('w', self.update_buy_preview)
        self.fiat_var.trace('w', self.update_buy_preview)

    def create_animated_sell_tab(self, parent, anim_type):
        """Create sell tab with animations"""
        # Balances with animated bars
        balances_frame = ttk.LabelFrame(parent, text="💼 Your Balances", padding=15)
        balances_frame.pack(fill=tk.X, pady=15, padx=10)
        
        self.balances_chart_canvas = tk.Canvas(balances_frame, height=150, bg='#16213e', highlightthickness=0)
        self.balances_chart_canvas.pack(fill=tk.X, pady=10)
        
        # Sell form
        form_frame = ttk.LabelFrame(parent, text="💰 Sell Cryptocurrency", padding=15)
        form_frame.pack(fill=tk.X, pady=15, padx=10)
        
        ttk.Label(form_frame, text="Cryptocurrency:").grid(row=0, column=0, sticky=tk.W, pady=10)
        self.sell_crypto_var = tk.StringVar()
        ttk.Combobox(form_frame, textvariable=self.sell_crypto_var,
                    values=list(self.atm.crypto_prices.keys()), state='readonly', width=15).grid(row=0, column=1, pady=10, padx=10)
        
        ttk.Label(form_frame, text="Amount:").grid(row=1, column=0, sticky=tk.W, pady=10)
        self.sell_amount = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.sell_amount, width=15).grid(row=1, column=1, pady=10, padx=10)
        
        self.sell_preview_label = ttk.Label(form_frame, text="", foreground='#4CAF50')
        self.sell_preview_label.grid(row=2, column=0, columnspan=2, pady=10)
        
        sell_btn = ttk.Button(form_frame, text="💸 Sell Now", command=self.animated_sell,
                             style='Primary.TButton')
        sell_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        self.sell_crypto_var.trace('w', self.update_sell_preview)
        self.sell_amount.trace('w', self.update_sell_preview)
        
        self.update_balances_chart()

    def create_animated_wallet_tab(self, parent, anim_type):
        """Create wallet tab with animations"""
        # Wallet info with fade-in
        info_frame = ttk.LabelFrame(parent, text="👛 Wallet Information", padding=15)
        info_frame.pack(fill=tk.X, pady=15, padx=10)
        
        self.wallet_text = scrolledtext.ScrolledText(info_frame, height=4, width=80,
                                                   bg='#16213e', fg='white')
        self.wallet_text.pack(fill=tk.BOTH, expand=True)
        self.wallet_text.config(state=tk.DISABLED)
        
        # Transaction history with scroll effects
        history_frame = ttk.LabelFrame(parent, text="📜 Transaction History", padding=15)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=15, padx=10)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=10, width=80,
                                                     bg='#16213e', fg='white')
        self.history_text.pack(fill=tk.BOTH, expand=True)
        self.history_text.config(state=tk.DISABLED)
        
        self.update_wallet_info()

    def create_animated_market_tab(self, parent, anim_type):
        """Create market tab with live animations"""
        # Prices with real-time updates
        prices_frame = ttk.LabelFrame(parent, text="📈 Live Market Prices", padding=15)
        prices_frame.pack(fill=tk.BOTH, expand=True, pady=15, padx=10)
        
        self.prices_canvas = tk.Canvas(prices_frame, bg='#16213e', highlightthickness=0)
        self.prices_canvas.pack(fill=tk.BOTH, expand=True)
        
        self.update_market_display()

    def animate_price_label(self, label, crypto):
        """Animate price labels with live updates"""
        def update():
            price = self.atm.crypto_prices[crypto]
            label.config(text=f"${price:,.2f}")
            label.after(2000, update)  # Update every 2 seconds
        
        update()

    def update_animated_dashboard(self):
        """Update dashboard with animations"""
        if self.current_user:
            portfolio = self.atm.get_portfolio_value(self.current_user)
            
            if portfolio['success']:
                # Animate portfolio value change
                if hasattr(self, 'last_portfolio_value'):
                    old_value = self.last_portfolio_value
                else:
                    old_value = portfolio['total_value']
                
                self.last_portfolio_value = portfolio['total_value']
                
                # Update portfolio value with animation
                self.portfolio_value_label.config(text=f"Total Value: ${portfolio['total_value']:,.2f}")
                
                # Update balances chart
                self.update_balances_chart()
                
                # Update transactions
                self.update_transactions_display()
        
        self.root.after(3000, self.update_animated_dashboard)

    def update_balances_chart(self):
        """Update balances with animated bar chart"""
        if hasattr(self, 'balances_chart_canvas'):
            self.balances_chart_canvas.delete("all")
            
            wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
            if wallet:
                balances = [(crypto, bal) for crypto, bal in wallet['balances'].items() if bal > 0]
                if balances:
                    max_balance = max(bal for _, bal in balances)
                    bar_width = 300 / len(balances)
                    
                    for i, (crypto, balance) in enumerate(balances):
                        x0 = 50 + i * bar_width
                        x1 = x0 + bar_width - 10
                        height = (balance / max_balance) * 100 if max_balance > 0 else 10
                        y1 = 130
                        y0 = y1 - height
                        
                        # Animated bar drawing
                        self.balances_chart_canvas.create_rectangle(x0, y1, x1, y0, 
                                                                   fill='#e94560', outline='')
                        self.balances_chart_canvas.create_text(x0 + bar_width/2 - 5, y1 + 15, 
                                                              text=crypto, fill='white', anchor='n')
                        self.balances_chart_canvas.create_text(x0 + bar_width/2 - 5, y0 - 10, 
                                                              text=f"{balance:.4f}", fill='white', anchor='s')

    def update_transactions_display(self):
        """Update transactions with scroll animation"""
        wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
        if wallet:
            self.transactions_text.config(state=tk.NORMAL)
            self.transactions_text.delete(1.0, tk.END)
            
            recent_tx = wallet['transactions'][-10:] if wallet['transactions'] else []
            if recent_tx:
                for tx in reversed(recent_tx):
                    emoji = "🟢" if tx['type'] == 'BUY' else "🔴"
                    self.transactions_text.insert(tk.END, 
                        f"{emoji} {tx['timestamp'][:16]} | {tx['type']} | "
                        f"{tx.get('crypto_amount', 0):.6f} {tx.get('crypto', '')}\n")
            else:
                self.transactions_text.insert(tk.END, "No transactions yet. Start trading! 🚀")
            
            self.transactions_text.config(state=tk.DISABLED)

    def update_buy_preview(self, *args):
        """Update buy preview with animation"""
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
                
                preview_text = f"➡️ You'll get: {crypto_amount:.6f} {crypto} (Fee: ${fee:.2f})"
                self.preview_label.config(text=preview_text)
        except ValueError:
            self.preview_label.config(text="⚠️ Enter a valid amount")

    def update_sell_preview(self, *args):
        """Update sell preview with animation"""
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
                    text=f"➡️ You'll receive: ${net_usd:.2f} (Fee: ${fee:.2f})"
                )
        except ValueError:
            self.sell_preview_label.config(text="⚠️ Enter a valid amount")

    def update_wallet_info(self):
        """Update wallet information"""
        wallet_id, wallet = self.atm.get_user_wallet(self.current_user)
        if wallet:
            self.wallet_text.config(state=tk.NORMAL)
            self.wallet_text.delete(1.0, tk.END)
            self.wallet_text.insert(tk.END, 
                f"👤 Wallet ID: {wallet_id}\n"
                f"📍 Address: {wallet['address']}\n"
                f"💼 Assets: {len([b for b in wallet['balances'].values() if b > 0])}\n"
                f"📊 Transactions: {len(wallet['transactions'])}"
            )
            self.wallet_text.config(state=tk.DISABLED)
            
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete(1.0, tk.END)
            
            if wallet['transactions']:
                for tx in reversed(wallet['transactions']):
                    emoji = "🟢 BUY" if tx['type'] == 'BUY' else "🔴 SELL"
                    self.history_text.insert(tk.END, 
                        f"{emoji} | {tx['timestamp'][:19]} | "
                        f"{tx.get('crypto_amount', 0):.6f} {tx.get('crypto', '')}\n")
            else:
                self.history_text.insert(tk.END, "No transactions yet. Make your first trade! 🚀")
            
            self.history_text.config(state=tk.DISABLED)

    def update_market_display(self):
        """Update market display with animations"""
        if hasattr(self, 'prices_canvas'):
            self.prices_canvas.delete("all")
            
            # Title
            self.prices_canvas.create_text(300, 30, text="Live Cryptocurrency Prices", 
                                         fill='white', font=('Arial', 16, 'bold'))
            
            # Price cards
            cryptos = list(self.atm.crypto_prices.items())
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
            
            for i, (crypto, price) in enumerate(cryptos):
                x = 150
                y = 80 + i * 100
                
                # Card background
                self.prices_canvas.create_rectangle(x-120, y-30, x+120, y+30, 
                                                   fill=colors[i], outline='')
                
                # Crypto name
                self.prices_canvas.create_text(x, y-10, text=crypto, 
                                              fill='white', font=('Arial', 14, 'bold'))
                
                # Price with animation
                price_text = f"${price:,.2f}"
                self.prices_canvas.create_text(x, y+10, text=price_text,
                                              fill='white', font=('Arial', 12))
            
            self.prices_canvas.after(2000, self.update_market_display)

    def animated_buy(self):
        """Execute buy with animations"""
        # Similar to original buy but with animations
        self.execute_buy()

    def animated_sell(self):
        """Execute sell with animations"""
        # Similar to original sell but with animations
        self.execute_sell()

    def start_ui_animations(self):
        """Start continuous UI animations"""
        def pulse_portfolio():
            if hasattr(self, 'portfolio_value_label'):
                Animations.pulse_widget(self.portfolio_value_label, '#4CAF50', '#FFD700', 2000)
            self.root.after(5000, pulse_portfolio)
        
        pulse_portfolio()

    def start_price_updates(self):
        """Start background price updates with animations"""
        def update_prices():
            while self.current_user:
                try:
                    # Simulate price changes
                    for crypto in self.atm.crypto_prices:
                        change = random.uniform(-0.01, 0.01)
                        self.atm.crypto_prices[crypto] *= (1 + change)
                    
                    time.sleep(3)  # Update every 3 seconds for more animation
                except:
                    time.sleep(3)
        
        threading.Thread(target=update_prices, daemon=True).start()

    def animated_logout(self):
        """Logout with animation"""
        # Fade out animation
        for widget in self.main_frame.winfo_children():
            widget.pack_forget()
        
        logout_label = ttk.Label, text="👋 Logging out..." ,
                                style='Title.TLabel',