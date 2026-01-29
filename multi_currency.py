"""
Multi-Currency Support for Expense Tracker
Features: Currency conversion, exchange rate updates, multi-currency reports
"""

import requests
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
from dataclasses import dataclass
import threading
import time

@dataclass
class Currency:
    code: str
    name: str
    symbol: str
    rate: float
    last_updated: datetime

class CurrencyManager:
    def __init__(self, db_path: str = "currencies.db"):
        self.db_path = db_path
        self.base_currency = "USD"
        self.supported_currencies = {
            'USD': {'name': 'US Dollar', 'symbol': '$'},
            'EUR': {'name': 'Euro', 'symbol': '€'},
            'GBP': {'name': 'British Pound', 'symbol': '£'},
            'JPY': {'name': 'Japanese Yen', 'symbol': '¥'},
            'INR': {'name': 'Indian Rupee', 'symbol': '₹'},
            'CAD': {'name': 'Canadian Dollar', 'symbol': 'C$'},
            'AUD': {'name': 'Australian Dollar', 'symbol': 'A$'},
            'CHF': {'name': 'Swiss Franc', 'symbol': 'CHF'},
            'CNY': {'name': 'Chinese Yuan', 'symbol': '¥'},
            'BRL': {'name': 'Brazilian Real', 'symbol': 'R$'},
            'MXN': {'name': 'Mexican Peso', 'symbol': '$'},
            'KRW': {'name': 'South Korean Won', 'symbol': '₩'},
            'SGD': {'name': 'Singapore Dollar', 'symbol': 'S$'},
            'HKD': {'name': 'Hong Kong Dollar', 'symbol': 'HK$'},
            'NZD': {'name': 'New Zealand Dollar', 'symbol': 'NZ$'},
            'RUB': {'name': 'Russian Ruble', 'symbol': '₽'},
            'ZAR': {'name': 'South African Rand', 'symbol': 'R'},
            'SEK': {'name': 'Swedish Krona', 'symbol': 'kr'},
            'NOK': {'name': 'Norwegian Krone', 'symbol': 'kr'},
            'DKK': {'name': 'Danish Krone', 'symbol': 'kr'}
        }
        
        self.init_database()
        self.start_rate_updater()
    
    def init_database(self):
        """Initialize currency database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS currencies (
                    code TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    rate REAL NOT NULL,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Insert default currencies
            for code, info in self.supported_currencies.items():
                rate = 1.0 if code == self.base_currency else 0.0
                cursor.execute('''
                    INSERT OR REPLACE INTO currencies (code, name, symbol, rate)
                    VALUES (?, ?, ?, ?)
                ''', (code, info['name'], info['symbol'], rate))
            
            conn.commit()
    
    def update_exchange_rates(self, api_key: Optional[str] = None) -> bool:
        """Update exchange rates from external API"""
        try:
            if api_key:
                # Use paid API for more reliable rates
                rates = self._fetch_rates_from_paid_api(api_key)
            else:
                # Use free API (limited requests)
                rates = self._fetch_rates_from_free_api()
            
            if rates:
                self._save_rates_to_database(rates)
                return True
            
        except Exception as e:
            print(f"Error updating exchange rates: {e}")
        
        return False
    
    def _fetch_rates_from_free_api(self) -> Dict[str, float]:
        """Fetch rates from free API (exchangerate-api.com)"""
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{self.base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            rates = data.get('rates', {})
            
            # Filter to supported currencies
            filtered_rates = {code: rate for code, rate in rates.items() 
                            if code in self.supported_currencies}
            
            return filtered_rates
            
        except Exception as e:
            print(f"Error fetching rates from free API: {e}")
            return {}
    
    def _fetch_rates_from_paid_api(self, api_key: str) -> Dict[str, float]:
        """Fetch rates from paid API (fixer.io or similar)"""
        try:
            url = f"http://data.fixer.io/api/latest?access_key={api_key}&base={self.base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get('success'):
                rates = data.get('rates', {})
                
                # Filter to supported currencies
                filtered_rates = {code: rate for code, rate in rates.items() 
                                if code in self.supported_currencies}
                
                return filtered_rates
            
        except Exception as e:
            print(f"Error fetching rates from paid API: {e}")
        
        return {}
    
    def _save_rates_to_database(self, rates: Dict[str, float]):
        """Save exchange rates to database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            for code, rate in rates.items():
                cursor.execute('''
                    UPDATE currencies 
                    SET rate = ?, last_updated = CURRENT_TIMESTAMP
                    WHERE code = ?
                ''', (rate, code))
            
            conn.commit()
    
    def start_rate_updater(self):
        """Start background thread to update rates periodically"""
        def update_rates_worker():
            while True:
                try:
                    # Update rates every 6 hours
                    self.update_exchange_rates()
                    time.sleep(6 * 3600)  # 6 hours
                except Exception as e:
                    print(f"Rate updater error: {e}")
                    time.sleep(3600)  # Wait 1 hour on error
        
        # Start background thread
        rate_thread = threading.Thread(target=update_rates_worker, daemon=True)
        rate_thread.start()
    
    def convert_amount(self, amount: float, from_currency: str, to_currency: str) -> float:
        """Convert amount from one currency to another"""
        if from_currency == to_currency:
            return amount
        
        from_rate = self.get_exchange_rate(from_currency)
        to_rate = self.get_exchange_rate(to_currency)
        
        if from_rate == 0 or to_rate == 0:
            return amount
        
        # Convert to base currency first, then to target currency
        base_amount = amount / from_rate
        converted_amount = base_amount * to_rate
        
        return round(converted_amount, 2)
    
    def get_exchange_rate(self, currency_code: str) -> float:
        """Get exchange rate for a currency"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT rate FROM currencies WHERE code = ?", (currency_code,))
            result = cursor.fetchone()
            
            return result[0] if result else 0.0
    
    def get_currency_info(self, currency_code: str) -> Optional[Currency]:
        """Get currency information"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT code, name, symbol, rate, last_updated 
                FROM currencies WHERE code = ?
            ''', (currency_code,))
            result = cursor.fetchone()
            
            if result:
                return Currency(
                    code=result[0],
                    name=result[1],
                    symbol=result[2],
                    rate=result[3],
                    last_updated=datetime.fromisoformat(result[4])
                )
            
            return None
    
    def get_all_currencies(self) -> List[Currency]:
        """Get all supported currencies"""
        currencies = []
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT code, name, symbol, rate, last_updated 
                FROM currencies ORDER BY code
            ''')
            
            for row in cursor.fetchall():
                currencies.append(Currency(
                    code=row[0],
                    name=row[1],
                    symbol=row[2],
                    rate=row[3],
                    last_updated=datetime.fromisoformat(row[4])
                ))
        
        return currencies
    
    def format_amount(self, amount: float, currency_code: str, show_symbol: bool = True) -> str:
        """Format amount with currency symbol and proper formatting"""
        currency_info = self.get_currency_info(currency_code)
        
        if not currency_info:
            return f"${amount:.2f}"
        
        symbol = currency_info.symbol if show_symbol else currency_code
        
        # Handle different currency formatting
        if currency_code in ['JPY', 'KRW']:  # No decimal places
            return f"{symbol}{amount:,.0f}"
        else:
            return f"{symbol}{amount:,.2f}"
    
    def get_currency_symbol(self, currency_code: str) -> str:
        """Get currency symbol"""
        currency_info = self.get_currency_info(currency_code)
        return currency_info.symbol if currency_info else currency_code


class MultiCurrencyExpenseManager:
    """Enhanced expense manager with multi-currency support"""
    
    def __init__(self, db, currency_manager: CurrencyManager):
        self.db = db
        self.currency_manager = currency_manager
    
    def add_expense_multi_currency(self, date: str, category_id: int, description: str,
                                 amount: float, currency_code: str, 
                                 receipt_path: str = None, tags: List[str] = None) -> int:
        """Add expense with multi-currency support"""
        # Validate currency
        if currency_code not in self.currency_manager.supported_currencies:
            raise ValueError(f"Unsupported currency: {currency_code}")
        
        # Add expense to database
        return self.db.add_expense(
            date=date,
            category_id=category_id,
            description=description,
            amount=amount,
            currency_code=currency_code,
            receipt_path=receipt_path,
            tags=tags
        )
    
    def get_expenses_in_currency(self, target_currency: str = "USD",
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None) -> pd.DataFrame:
        """Get expenses converted to target currency"""
        expenses_df = self.db.get_expenses(start_date, end_date)
        
        if expenses_df.empty:
            return expenses_df
        
        # Ensure date column is string type to avoid .str accessor issues
        if not expenses_df.empty and 'date' in expenses_df.columns:
            expenses_df['date'] = expenses_df['date'].astype(str)
        
        # Convert amounts to target currency
        converted_amounts = []
        for _, row in expenses_df.iterrows():
            if row['currency_code'] == target_currency:
                converted_amount = row['amount']
            else:
                converted_amount = self.currency_manager.convert_amount(
                    row['amount'], row['currency_code'], target_currency
                )
            converted_amounts.append(converted_amount)
        
        # Add converted amounts
        expenses_df['converted_amount'] = converted_amounts
        expenses_df['target_currency'] = target_currency
        
        return expenses_df
    
    def get_category_summary_multi_currency(self, target_currency: str = "USD",
                                          start_date: Optional[str] = None,
                                          end_date: Optional[str] = None) -> pd.DataFrame:
        """Get category summary in target currency"""
        expenses_df = self.get_expenses_in_currency(target_currency, start_date, end_date)
        
        if expenses_df.empty:
            return pd.DataFrame()
        
        summary = expenses_df.groupby(['category_name', 'currency_code']).agg({
            'amount': ['sum', 'count'],
            'converted_amount': 'sum'
        }).round(2)
        
        summary.columns = ['original_amount', 'transaction_count', 'converted_amount']
        summary = summary.reset_index()
        
        return summary
    
    def get_monthly_summary_multi_currency(self, target_currency: str = "USD",
                                         year: Optional[int] = None) -> pd.DataFrame:
        """Get monthly summary in target currency"""
        expenses_df = self.get_expenses_in_currency(target_currency)
        
        if expenses_df.empty:
            return pd.DataFrame()
        
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        
        if year:
            expenses_df = expenses_df[expenses_df['date'].dt.year == year]
        
        expenses_df['month'] = expenses_df['date'].dt.to_period('M')
        
        monthly = expenses_df.groupby('month')['converted_amount'].agg(['sum', 'count', 'mean']).reset_index()
        monthly['month_str'] = monthly['month'].astype(str)
        monthly.columns = ['month', 'total_amount', 'transaction_count', 'average_amount', 'month_str']
        
        return monthly
    
    def get_currency_breakdown(self) -> pd.DataFrame:
        """Get spending breakdown by currency"""
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            return pd.DataFrame()
        
        currency_breakdown = expenses_df.groupby('currency_code').agg({
            'amount': ['sum', 'count', 'mean']
        }).round(2)
        
        currency_breakdown.columns = ['total_amount', 'transaction_count', 'average_amount']
        currency_breakdown = currency_breakdown.reset_index()
        
        # Add currency info
        currency_info = []
        for _, row in currency_breakdown.iterrows():
            info = self.currency_manager.get_currency_info(row['currency_code'])
            currency_info.append({
                'currency_code': row['currency_code'],
                'currency_name': info.name if info else row['currency_code'],
                'currency_symbol': info.symbol if info else row['currency_code'],
                'total_amount': row['total_amount'],
                'transaction_count': row['transaction_count'],
                'average_amount': row['average_amount']
            })
        
        return pd.DataFrame(currency_info)
    
    def get_conversion_rates_summary(self) -> Dict[str, Dict]:
        """Get summary of current conversion rates"""
        currencies = self.currency_manager.get_all_currencies()
        base_currency = self.currency_manager.base_currency
        
        summary = {}
        for currency in currencies:
            if currency.code != base_currency:
                summary[currency.code] = {
                    'name': currency.name,
                    'symbol': currency.symbol,
                    'rate': currency.rate,
                    'last_updated': currency.last_updated,
                    'formatted_rate': self.currency_manager.format_amount(1.0, currency.code)
                }
        
        return summary


def create_currency_converter_widget():
    """Create a currency converter widget for GUI applications"""
    import tkinter as tk
    from tkinter import ttk
    
    class CurrencyConverterWidget:
        def __init__(self, parent, currency_manager: CurrencyManager):
            self.currency_manager = currency_manager
            self.parent = parent
            
            self.create_widgets()
            self.load_currencies()
        
        def create_widgets(self):
            """Create converter widgets"""
            # Main frame
            self.frame = ttk.LabelFrame(self.parent, text="💱 Currency Converter", padding="10")
            self.frame.pack(fill=tk.X, pady=5)
            
            # Amount input
            ttk.Label(self.frame, text="Amount:").grid(row=0, column=0, sticky=tk.W, pady=2)
            self.amount_var = tk.StringVar()
            self.amount_var.trace('w', self.convert_currency)
            ttk.Entry(self.frame, textvariable=self.amount_var, width=15).grid(row=0, column=1, pady=2, padx=(5, 10))
            
            # From currency
            ttk.Label(self.frame, text="From:").grid(row=0, column=2, sticky=tk.W, pady=2)
            self.from_currency_var = tk.StringVar()
            self.from_currency_combo = ttk.Combobox(self.frame, textvariable=self.from_currency_var, 
                                                   width=8, state="readonly")
            self.from_currency_combo.grid(row=0, column=3, pady=2, padx=(5, 10))
            
            # To currency
            ttk.Label(self.frame, text="To:").grid(row=0, column=4, sticky=tk.W, pady=2)
            self.to_currency_var = tk.StringVar()
            self.to_currency_combo = ttk.Combobox(self.frame, textvariable=self.to_currency_var, 
                                                 width=8, state="readonly")
            self.to_currency_combo.grid(row=0, column=5, pady=2, padx=(5, 10))
            
            # Result
            ttk.Label(self.frame, text="Result:").grid(row=1, column=0, sticky=tk.W, pady=2)
            self.result_var = tk.StringVar()
            self.result_label = ttk.Label(self.frame, textvariable=self.result_var, 
                                         font=('Segoe UI', 10, 'bold'))
            self.result_label.grid(row=1, column=1, columnspan=5, sticky=tk.W, pady=2, padx=(5, 0))
            
            # Rate info
            self.rate_info_var = tk.StringVar()
            self.rate_info_label = ttk.Label(self.frame, textvariable=self.rate_info_var, 
                                            font=('Segoe UI', 8), foreground='gray')
            self.rate_info_label.grid(row=2, column=0, columnspan=6, sticky=tk.W, pady=2)
            
            # Bind events
            self.from_currency_combo.bind('<<ComboboxSelected>>', self.convert_currency)
            self.to_currency_combo.bind('<<ComboboxSelected>>', self.convert_currency)
        
        def load_currencies(self):
            """Load available currencies"""
            currencies = self.currency_manager.get_all_currencies()
            currency_codes = [currency.code for currency in currencies]
            
            self.from_currency_combo['values'] = currency_codes
            self.to_currency_combo['values'] = currency_codes
            
            # Set defaults
            if currency_codes:
                self.from_currency_combo.current(0)
                if len(currency_codes) > 1:
                    self.to_currency_combo.current(1)
        
        def convert_currency(self, *args):
            """Convert currency and update display"""
            try:
                amount_str = self.amount_var.get()
                if not amount_str:
                    self.result_var.set("")
                    self.rate_info_var.set("")
                    return
                
                amount = float(amount_str)
                from_currency = self.from_currency_var.get()
                to_currency = self.to_currency_var.get()
                
                if from_currency and to_currency:
                    converted_amount = self.currency_manager.convert_amount(
                        amount, from_currency, to_currency
                    )
                    
                    result_text = self.currency_manager.format_amount(
                        converted_amount, to_currency
                    )
                    self.result_var.set(result_text)
                    
                    # Show exchange rate info
                    if from_currency != to_currency:
                        rate = self.currency_manager.get_exchange_rate(to_currency) / \
                               self.currency_manager.get_exchange_rate(from_currency)
                        self.rate_info_var.set(f"Exchange rate: 1 {from_currency} = {rate:.4f} {to_currency}")
                    else:
                        self.rate_info_var.set("")
                        
            except (ValueError, ZeroDivisionError):
                self.result_var.set("Invalid input")
                self.rate_info_var.set("")


def create_streamlit_currency_dashboard():
    """Create Streamlit currency dashboard"""
    import streamlit as st
    
    @st.cache_resource
    def get_currency_manager():
        return CurrencyManager()
    
    currency_manager = get_currency_manager()
    
    st.header("💱 Multi-Currency Support")
    
    # Currency converter
    st.subheader("🔄 Currency Converter")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    
    with col2:
        currencies = currency_manager.get_all_currencies()
        currency_codes = [currency.code for currency in currencies]
        from_currency = st.selectbox("From", currency_codes)
    
    with col3:
        to_currency = st.selectbox("To", currency_codes, index=1 if len(currency_codes) > 1 else 0)
    
    with col4:
        if st.button("Convert", type="primary"):
            if amount > 0:
                converted_amount = currency_manager.convert_amount(
                    amount, from_currency, to_currency
                )
                result_text = currency_manager.format_amount(converted_amount, to_currency)
                st.success(f"Result: {result_text}")
    
    # Exchange rates table
    st.subheader("📊 Current Exchange Rates")
    
    rates_summary = {}
    for currency in currencies:
        if currency.code != currency_manager.base_currency:
            rates_summary[currency.code] = {
                'name': currency.name,
                'symbol': currency.symbol,
                'rate': currency.rate,
                'last_updated': currency.last_updated.strftime('%Y-%m-%d %H:%M')
            }
    
    if rates_summary:
        rates_df = pd.DataFrame.from_dict(rates_summary, orient='index')
        st.dataframe(rates_df, use_container_width=True)
    else:
        st.info("No exchange rate data available")
    
    # Currency breakdown
    st.subheader("💰 Spending by Currency")
    
    # This would need to be integrated with the expense database
    # For demo purposes, showing the structure
    currency_breakdown_data = {
        'USD': {'amount': 1500.00, 'transactions': 25},
        'EUR': {'amount': 450.00, 'transactions': 8},
        'GBP': {'amount': 200.00, 'transactions': 3}
    }
    
    if currency_breakdown_data:
        breakdown_df = pd.DataFrame.from_dict(currency_breakdown_data, orient='index')
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(breakdown_df, use_container_width=True)
        
        with col2:
            # Pie chart of currency breakdown
            fig = px.pie(
                values=breakdown_df['amount'], 
                names=breakdown_df.index,
                title="Spending Distribution by Currency"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Update rates button
    st.subheader("🔄 Exchange Rate Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Update Exchange Rates", type="primary"):
            with st.spinner("Updating exchange rates..."):
                success = currency_manager.update_exchange_rates()
                if success:
                    st.success("Exchange rates updated successfully!")
                    st.rerun()
                else:
                    st.error("Failed to update exchange rates")
    
    with col2:
        api_key = st.text_input("API Key (Optional)", type="password", 
                               help="Enter API key for more reliable rate updates")
        
        if st.button("Update with API Key"):
            if api_key:
                with st.spinner("Updating exchange rates with API..."):
                    success = currency_manager.update_exchange_rates(api_key)
                    if success:
                        st.success("Exchange rates updated successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to update exchange rates")


# Example usage and integration
def integrate_multi_currency_with_expense_tracker():
    """Example of how to integrate multi-currency support with the main expense tracker"""
    
    # Initialize components
    from database_optimized import OptimizedExpenseDatabase
    
    db = OptimizedExpenseDatabase()
    currency_manager = CurrencyManager()
    multi_currency_manager = MultiCurrencyExpenseManager(db, currency_manager)
    
    # Example: Add expense in different currency
    try:
        expense_id = multi_currency_manager.add_expense_multi_currency(
            date="2024-01-15",
            category_id=1,  # Food category
            description="Lunch at restaurant",
            amount=25.50,
            currency_code="EUR",
            tags=["food", "restaurant"]
        )
        print(f"Added expense with ID: {expense_id}")
        
    except ValueError as e:
        print(f"Error adding expense: {e}")
    
    # Example: Get expenses converted to USD
    expenses_usd = multi_currency_manager.get_expenses_in_currency("USD")
    print(f"Expenses in USD:\n{expenses_usd.head()}")
    
    # Example: Get currency breakdown
    currency_breakdown = multi_currency_manager.get_currency_breakdown()
    print(f"Currency breakdown:\n{currency_breakdown}")
    
    # Example: Get conversion rates summary
    rates_summary = multi_currency_manager.get_conversion_rates_summary()
    print(f"Conversion rates:\n{rates_summary}")


if __name__ == "__main__":
    # Test the multi-currency functionality
    integrate_multi_currency_with_expense_tracker()
