import json
import datetime
import hashlib
import random
from typing import Dict, List, Optional

class CryptoWallet:
    def __init__(self, wallet_id: str):
        self.wallet_id = wallet_id
        self.balances = {
            'BTC': 0.0,
            'ETH': 0.0,
            'LTC': 0.0,
            'USDT': 0.0
        }
        self.transaction_history = []
    
    def deposit(self, crypto: str, amount: float):
        if crypto in self.balances:
            self.balances[crypto] += amount
            self._add_transaction('DEPOSIT', crypto, amount)
            return True
        return False
    
    def withdraw(self, crypto: str, amount: float):
        if crypto in self.balances and self.balances[crypto] >= amount:
            self.balances[crypto] -= amount
            self._add_transaction('WITHDRAW', crypto, -amount)
            return True
        return False
    
    def get_balance(self, crypto: str) -> float:
        return self.balances.get(crypto, 0.0)
    
    def _add_transaction(self, tx_type: str, crypto: str, amount: float):
        transaction = {
            'timestamp': datetime.datetime.now().isoformat(),
            'type': tx_type,
            'crypto': crypto,
            'amount': amount,
            'balance_after': self.balances[crypto]
        }
        self.transaction_history.append(transaction)

class CryptoATM:
    def __init__(self):
        self.crypto_prices = {
            'BTC': 45000.0,  # USD
            'ETH': 3000.0,
            'LTC': 150.0,
            'USDT': 1.0
        }
        self.transaction_fee = 0.02  # 2% fee
        self.wallets = {}  # wallet_id -> CryptoWallet
        self.session_transactions = []
        
    def create_wallet(self) -> str:
        """Create a new wallet with random ID"""
        wallet_id = hashlib.sha256(str(random.random()).encode()).hexdigest()[:16]
        self.wallets[wallet_id] = CryptoWallet(wallet_id)
        return wallet_id
    
    def get_wallet(self, wallet_id: str) -> Optional[CryptoWallet]:
        return self.wallets.get(wallet_id)
    
    def buy_crypto(self, wallet_id: str, crypto: str, usd_amount: float) -> Dict:
        """Buy cryptocurrency with USD"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return {'success': False, 'error': 'Wallet not found'}
        
        if crypto not in self.crypto_prices:
            return {'success': False, 'error': 'Invalid cryptocurrency'}
        
        if usd_amount <= 0:
            return {'success': False, 'error': 'Invalid amount'}
        
        # Calculate crypto amount after fees
        fee = usd_amount * self.transaction_fee
        net_amount = usd_amount - fee
        crypto_amount = net_amount / self.crypto_prices[crypto]
        
        # Add to wallet
        wallet.deposit(crypto, crypto_amount)
        
        transaction = {
            'type': 'BUY',
            'wallet_id': wallet_id,
            'crypto': crypto,
            'usd_amount': usd_amount,
            'crypto_amount': crypto_amount,
            'fee': fee,
            'price_per_coin': self.crypto_prices[crypto],
            'timestamp': datetime.datetime.now().isoformat()
        }
        
        self.session_transactions.append(transaction)
        return {'success': True, 'transaction': transaction}
    
    def sell_crypto(self, wallet_id: str, crypto: str, crypto_amount: float) -> Dict:
        """Sell cryptocurrency for USD"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return {'success': False, 'error': 'Wallet not found'}
        
        if crypto not in self.crypto_prices:
            return {'success': False, 'error': 'Invalid cryptocurrency'}
        
        if crypto_amount <= 0 or wallet.get_balance(crypto) < crypto_amount:
            return {'success': False, 'error': 'Insufficient balance'}
        
        # Calculate USD amount before fees
        usd_value = crypto_amount * self.crypto_prices[crypto]
        fee = usd_value * self.transaction_fee
        net_usd = usd_value - fee
        
        # Update wallet
        wallet.withdraw(crypto, crypto_amount)
        wallet.deposit('USDT', net_usd)  # Assuming USDT as fiat equivalent
        
        transaction = {
            'type': 'SELL',
            'wallet_id': wallet_id,
            'crypto': crypto,
            'crypto_amount': crypto_amount,
            'usd_value': usd_value,
            'net_usd': net_usd,
            'fee': fee,
            'price_per_coin': self.crypto_prices[crypto],
            'timestamp': datetime.datetime.now().isoformat()
        }
        
        self.session_transactions.append(transaction)
        return {'success': True, 'transaction': transaction}
    
    def get_portfolio_value(self, wallet_id: str) -> Dict:
        """Get total portfolio value in USD"""
        wallet = self.get_wallet(wallet_id)
        if not wallet:
            return {'success': False, 'error': 'Wallet not found'}
        
        total_value = 0.0
        breakdown = {}
        
        for crypto, balance in wallet.balances.items():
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
    
    def update_prices(self, new_prices: Dict):
        """Update cryptocurrency prices"""
        for crypto, price in new_prices.items():
            if crypto in self.crypto_prices:
                self.crypto_prices[crypto] = price
    
    def display_menu(self):
        """Display ATM menu"""
        print("\n" + "="*50)
        print("          CRYPTO ATM SYSTEM")
        print("="*50)
        print("1. Create New Wallet")
        print("2. Buy Cryptocurrency")
        print("3. Sell Cryptocurrency")
        print("4. Check Portfolio")
        print("5. View Wallet Balance")
        print("6. View Current Prices")
        print("7. Exit")
        print("="*50)
    
    def run(self):
        """Main ATM interface"""
        current_wallet = None
        
        while True:
            self.display_menu()
            choice = input("Enter your choice (1-7): ").strip()
            
            if choice == '1':
                wallet_id = self.create_wallet()
                current_wallet = wallet_id
                print(f"\n✅ Wallet created successfully!")
                print(f"Wallet ID: {wallet_id}")
                print("Please save this ID for future transactions!")
            
            elif choice == '2':
                if not current_wallet:
                    print("\n❌ Please create a wallet first!")
                    continue
                
                print("\nAvailable cryptocurrencies:")
                for i, crypto in enumerate(self.crypto_prices.keys(), 1):
                    print(f"{i}. {crypto} - ${self.crypto_prices[crypto]:.2f}")
                
                try:
                    crypto_choice = int(input("Select cryptocurrency (1-4): ")) - 1
                    crypto = list(self.crypto_prices.keys())[crypto_choice]
                    amount = float(input("Enter USD amount to spend: $"))
                    
                    result = self.buy_crypto(current_wallet, crypto, amount)
                    if result['success']:
                        tx = result['transaction']
                        print(f"\n✅ Purchase successful!")
                        print(f"Received: {tx['crypto_amount']:.6f} {crypto}")
                        print(f"Fee: ${tx['fee']:.2f}")
                        print(f"Price: ${tx['price_per_coin']:.2f} per {crypto}")
                    else:
                        print(f"\n❌ Error: {result['error']}")
                
                except (ValueError, IndexError):
                    print("\n❌ Invalid input!")
            
            elif choice == '3':
                if not current_wallet:
                    print("\n❌ Please create a wallet first!")
                    continue
                
                wallet = self.get_wallet(current_wallet)
                print("\nYour balances:")
                for crypto, balance in wallet.balances.items():
                    if balance > 0:
                        value = balance * self.crypto_prices[crypto]
                        print(f"{crypto}: {balance:.6f} (${value:.2f})")
                
                try:
                    crypto = input("Enter cryptocurrency to sell: ").upper()
                    amount = float(input(f"Enter amount of {crypto} to sell: "))
                    
                    result = self.sell_crypto(current_wallet, crypto, amount)
                    if result['success']:
                        tx = result['transaction']
                        print(f"\n✅ Sale successful!")
                        print(f"Received: ${tx['net_usd']:.2f} USDT")
                        print(f"Fee: ${tx['fee']:.2f}")
                    else:
                        print(f"\n❌ Error: {result['error']}")
                
                except ValueError:
                    print("\n❌ Invalid input!")
            
            elif choice == '4':
                if not current_wallet:
                    print("\n❌ Please create a wallet first!")
                    continue
                
                result = self.get_portfolio_value(current_wallet)
                if result['success']:
                    print(f"\n📊 Portfolio Summary:")
                    print(f"Total Value: ${result['total_value']:.2f}")
                    print("\nBreakdown:")
                    for crypto, data in result['breakdown'].items():
                        if data['balance'] > 0:
                            print(f"  {crypto}: {data['balance']:.6f} (${data['value_usd']:.2f})")
            
            elif choice == '5':
                if not current_wallet:
                    print("\n❌ Please create a wallet first!")
                    continue
                
                wallet = self.get_wallet(current_wallet)
                print(f"\n💰 Wallet Balances:")
                for crypto, balance in wallet.balances.items():
                    print(f"{crypto}: {balance:.6f}")
            
            elif choice == '6':
                print("\n📈 Current Prices:")
                for crypto, price in self.crypto_prices.items():
                    print(f"{crypto}: ${price:.2f}")
            
            elif choice == '7':
                print("\nThank you for using Crypto ATM! Goodbye!")
                break
            
            else:
                print("\n❌ Invalid choice! Please try again.")

# Example usage and testing
def demo():
    """Demo function to test the Crypto ATM system"""
    atm = CryptoATM()
    
    # Simulate price updates
    new_prices = {
        'BTC': 45500.0,
        'ETH': 3050.0,
        'LTC': 152.0
    }
    atm.update_prices(new_prices)
    
    print("🚀 Starting Crypto ATM Demo...")
    
    # Test wallet creation
    wallet_id = atm.create_wallet()
    print(f"Demo Wallet ID: {wallet_id}")
    
    # Test buying crypto
    result = atm.buy_crypto(wallet_id, 'BTC', 1000.0)
    if result['success']:
        print("Demo purchase successful!")
    
    # Test portfolio check
    portfolio = atm.get_portfolio_value(wallet_id)
    print(f"Demo portfolio value: ${portfolio['total_value']:.2f}")
    
    print("\nDemo completed! Starting interactive mode...")
    return atm

if __name__ == "__main__":
    # Run demo first, then interactive mode
    atm_system = demo()
    atm_system.run()