import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional

class ExpenseDatabase:
    def __init__(self, db_path: str = "expenses.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create expenses table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    amount REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create categories table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    color TEXT DEFAULT '#3498db'
                )
            ''')
            
            # Insert default categories
            default_categories = [
                ('Food & Dining', '#e74c3c'),
                ('Transportation', '#3498db'),
                ('Shopping', '#9b59b6'),
                ('Entertainment', '#f39c12'),
                ('Healthcare', '#1abc9c'),
                ('Utilities', '#34495e'),
                ('Travel', '#e67e22'),
                ('Education', '#2ecc71'),
                ('Other', '#95a5a6')
            ]
            
            for category, color in default_categories:
                cursor.execute('''
                    INSERT OR IGNORE INTO categories (name, color) 
                    VALUES (?, ?)
                ''', (category, color))
            
            conn.commit()
    
    def add_expense(self, date: str, category: str, description: str, amount: float) -> int:
        """Add a new expense to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO expenses (date, category, description, amount)
                VALUES (?, ?, ?, ?)
            ''', (date, category, description, amount))
            conn.commit()
            return cursor.lastrowid
    
    def get_expenses(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
        """Retrieve expenses as a DataFrame"""
        with sqlite3.connect(self.db_path) as conn:
            query = "SELECT * FROM expenses"
            params = []
            
            if start_date and end_date:
                query += " WHERE date BETWEEN ? AND ?"
                params = [start_date, end_date]
            elif start_date:
                query += " WHERE date >= ?"
                params = [start_date]
            elif end_date:
                query += " WHERE date <= ?"
                params = [end_date]
            
            query += " ORDER BY date DESC"
            
            df = pd.read_sql_query(query, conn, params=params)
            # Ensure date column is string type to avoid .str accessor issues
            if not df.empty and 'date' in df.columns:
                df['date'] = df['date'].astype(str)
            return df
    
    def get_categories(self) -> List[Dict]:
        """Get all available categories"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, color FROM categories ORDER BY name")
            return [{"name": row[0], "color": row[1]} for row in cursor.fetchall()]
    
    def get_summary_by_category(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
        """Get expense summary grouped by category"""
        df = self.get_expenses(start_date, end_date)
        if df.empty:
            return pd.DataFrame()
        
        summary = df.groupby('category')['amount'].agg(['sum', 'count']).reset_index()
        summary.columns = ['category', 'total_amount', 'transaction_count']
        summary = summary.sort_values('total_amount', ascending=False)
        return summary
    
    def get_monthly_summary(self) -> pd.DataFrame:
        """Get monthly expense summary"""
        df = self.get_expenses()
        if df.empty:
            return pd.DataFrame()
        
        df['month'] = pd.to_datetime(df['date']).dt.to_period('M')
        monthly = df.groupby('month')['amount'].sum().reset_index()
        monthly['month_str'] = monthly['month'].astype(str)
        return monthly
    
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
                conn.commit()
                return cursor.rowcount > 0
        except:
            return False
    
    def update_expense(self, expense_id: int, date: str, category: str, description: str, amount: float) -> bool:
        """Update an existing expense"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE expenses 
                    SET date = ?, category = ?, description = ?, amount = ?
                    WHERE id = ?
                ''', (date, category, description, amount, expense_id))
                conn.commit()
                return cursor.rowcount > 0
        except:
            return False
