"""
Optimized Database Management for Expense Tracker
Features: Improved schema, indexing, caching, and performance optimizations
"""

import sqlite3
import pandas as pd
from datetime import datetime, date
from typing import List, Dict, Optional, Tuple
import json
import hashlib
from dataclasses import dataclass
from contextlib import contextmanager
import threading
from functools import lru_cache

@dataclass
class Budget:
    id: int
    category: str
    amount: float
    period: str  # 'monthly', 'weekly', 'yearly'
    start_date: str
    end_date: Optional[str]
    is_active: bool

@dataclass
class RecurringExpense:
    id: int
    name: str
    category: str
    amount: float
    frequency: str  # 'daily', 'weekly', 'monthly', 'yearly'
    next_date: str
    is_active: bool
    description: str

class OptimizedExpenseDatabase:
    def __init__(self, db_path: str = "expenses_optimized.db", enable_cache: bool = True):
        self.db_path = db_path
        self.enable_cache = enable_cache
        self.cache = {} if enable_cache else None
        self.lock = threading.Lock()
        self.init_database()
    
    def init_database(self):
        """Initialize optimized database with improved schema and indexes"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Enable WAL mode for better concurrency
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA cache_size=10000")
            cursor.execute("PRAGMA temp_store=memory")
            
            # Create optimized expenses table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    category_id INTEGER NOT NULL,
                    description TEXT,
                    amount REAL NOT NULL,
                    currency_code TEXT DEFAULT 'USD',
                    receipt_path TEXT,
                    tags TEXT,  -- JSON array of tags
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')
            
            # Create categories table with improved structure
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    color TEXT DEFAULT '#3498db',
                    icon TEXT DEFAULT '📦',
                    parent_id INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    sort_order INTEGER DEFAULT 0,
                    FOREIGN KEY (parent_id) REFERENCES categories (id)
                )
            ''')
            
            # Create budgets table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS budgets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_id INTEGER,
                    amount REAL NOT NULL,
                    period TEXT NOT NULL,  -- 'monthly', 'weekly', 'yearly'
                    start_date DATE NOT NULL,
                    end_date DATE,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')
            
            # Create recurring expenses table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recurring_expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    frequency TEXT NOT NULL,  -- 'daily', 'weekly', 'monthly', 'yearly'
                    next_date DATE NOT NULL,
                    last_executed DATE,
                    is_active BOOLEAN DEFAULT 1,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')
            
            # Create currencies table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS currencies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    exchange_rate REAL DEFAULT 1.0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            self.create_indexes(cursor)
            
            # Insert default data
            self.insert_default_data(cursor)
            
            conn.commit()
    
    def create_indexes(self, cursor):
        """Create optimized indexes for better query performance"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses (date)",
            "CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses (category_id)",
            "CREATE INDEX IF NOT EXISTS idx_expenses_amount ON expenses (amount)",
            "CREATE INDEX IF NOT EXISTS idx_expenses_date_category ON expenses (date, category_id)",
            "CREATE INDEX IF NOT EXISTS idx_budgets_category_period ON budgets (category_id, period)",
            "CREATE INDEX IF NOT EXISTS idx_recurring_next_date ON recurring_expenses (next_date)",
            "CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories (parent_id)",
            "CREATE INDEX IF NOT EXISTS idx_categories_active ON categories (is_active)",
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
    
    def insert_default_data(self, cursor):
        """Insert default categories and currencies"""
        # Default categories
        default_categories = [
            ('Food & Dining', '#e74c3c', '🍕', None, 1),
            ('Transportation', '#3498db', '🚗', None, 2),
            ('Shopping', '#9b59b6', '🛍️', None, 3),
            ('Entertainment', '#f39c12', '🎬', None, 4),
            ('Healthcare', '#1abc9c', '🏥', None, 5),
            ('Utilities', '#34495e', '⚡', None, 6),
            ('Travel', '#e67e22', '✈️', None, 7),
            ('Education', '#2ecc71', '📚', None, 8),
            ('Groceries', '#e74c3c', '🛒', 1, 9),  # Child of Food & Dining
            ('Restaurants', '#e74c3c', '🍽️', 1, 10),  # Child of Food & Dining
            ('Other', '#95a5a6', '📦', None, 99)
        ]
        
        for name, color, icon, parent_id, sort_order in default_categories:
            cursor.execute('''
                INSERT OR IGNORE INTO categories (name, color, icon, parent_id, sort_order)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, color, icon, parent_id, sort_order))
        
        # Default currencies
        default_currencies = [
            ('USD', 'US Dollar', '$', 1.0),
            ('EUR', 'Euro', '€', 0.85),
            ('GBP', 'British Pound', '£', 0.73),
            ('JPY', 'Japanese Yen', '¥', 110.0),
            ('INR', 'Indian Rupee', '₹', 74.0),
            ('CAD', 'Canadian Dollar', 'C$', 1.25),
            ('AUD', 'Australian Dollar', 'A$', 1.35),
        ]
        
        for code, name, symbol, rate in default_currencies:
            cursor.execute('''
                INSERT OR IGNORE INTO currencies (code, name, symbol, exchange_rate)
                VALUES (?, ?, ?, ?)
            ''', (code, name, symbol, rate))
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections with connection pooling"""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        try:
            yield conn
        finally:
            conn.close()
    
    def _get_cache_key(self, method_name: str, *args) -> str:
        """Generate cache key for method calls"""
        key_data = f"{method_name}:{':'.join(map(str, args))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _cache_result(self, key: str, result):
        """Cache method result"""
        if self.enable_cache and self.cache is not None:
            self.cache[key] = {
                'result': result,
                'timestamp': datetime.now().timestamp()
            }
    
    def _get_cached_result(self, key: str, max_age: int = 300) -> Optional[any]:
        """Get cached result if not expired"""
        if not self.enable_cache or self.cache is None:
            return None
        
        if key in self.cache:
            cached_data = self.cache[key]
            age = datetime.now().timestamp() - cached_data['timestamp']
            if age < max_age:
                return cached_data['result']
            else:
                del self.cache[key]
        
        return None
    
    def clear_cache(self):
        """Clear all cached data"""
        if self.cache:
            self.cache.clear()
    
    # Expense Management Methods
    def add_expense(self, date: str, category_id: int, description: str, 
                   amount: float, currency_code: str = 'USD', 
                   receipt_path: str = None, tags: List[str] = None) -> int:
        """Add a new expense with optimized performance"""
        tags_json = json.dumps(tags or [])
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO expenses (date, category_id, description, amount, 
                                   currency_code, receipt_path, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (date, category_id, description, amount, currency_code, receipt_path, tags_json))
            conn.commit()
            
            expense_id = cursor.lastrowid
            
            # Clear relevant cache entries
            self.clear_cache()
            
            return expense_id
    
    @lru_cache(maxsize=128)
    def get_expenses(self, start_date: Optional[str] = None, 
                    end_date: Optional[str] = None,
                    category_id: Optional[int] = None,
                    limit: Optional[int] = None,
                    offset: int = 0) -> pd.DataFrame:
        """Get expenses with optimized query and caching"""
        cache_key = self._get_cache_key('get_expenses', start_date, end_date, category_id, limit, offset)
        cached_result = self._get_cached_result(cache_key)
        
        if cached_result is not None:
            return cached_result
        
        with self.get_connection() as conn:
            query = '''
                SELECT e.*, c.name as category_name, c.color as category_color, 
                       c.icon as category_icon, curr.symbol as currency_symbol
                FROM expenses e
                JOIN categories c ON e.category_id = c.id
                JOIN currencies curr ON e.currency_code = curr.code
                WHERE 1=1
            '''
            params = []
            
            if start_date:
                query += " AND e.date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND e.date <= ?"
                params.append(end_date)
            
            if category_id:
                query += " AND e.category_id = ?"
                params.append(category_id)
            
            query += " ORDER BY e.date DESC, e.created_at DESC"
            
            if limit:
                query += " LIMIT ? OFFSET ?"
                params.extend([limit, offset])
            
            df = pd.read_sql_query(query, conn, params=params)
            
            # Ensure date column is string type to avoid .str accessor issues
            if not df.empty and 'date' in df.columns:
                df['date'] = df['date'].astype(str)
            
            # Parse tags JSON
            if not df.empty and 'tags' in df.columns:
                df['tags'] = df['tags'].apply(lambda x: json.loads(x) if x else [])
            
            self._cache_result(cache_key, df)
            return df
    
    def get_expenses_search(self, search_term: str, limit: int = 50) -> pd.DataFrame:
        """Search expenses by description or category with full-text search"""
        with self.get_connection() as conn:
            query = '''
                SELECT e.*, c.name as category_name, c.color as category_color,
                       c.icon as category_icon, curr.symbol as currency_symbol
                FROM expenses e
                JOIN categories c ON e.category_id = c.id
                JOIN currencies curr ON e.currency_code = curr.code
                WHERE e.description LIKE ? OR c.name LIKE ?
                ORDER BY e.date DESC
                LIMIT ?
            '''
            search_pattern = f"%{search_term}%"
            params = [search_pattern, search_pattern, limit]
            
            df = pd.read_sql_query(query, conn, params=params)
            
            # Ensure date column is string type to avoid .str accessor issues
            if not df.empty and 'date' in df.columns:
                df['date'] = df['date'].astype(str)
            
            if not df.empty and 'tags' in df.columns:
                df['tags'] = df['tags'].apply(lambda x: json.loads(x) if x else [])
            
            return df
    
    # Category Management
    def get_categories(self, include_inactive: bool = False) -> List[Dict]:
        """Get categories with hierarchical structure"""
        cache_key = self._get_cache_key('get_categories', include_inactive)
        cached_result = self._get_cached_result(cache_key, max_age=600)  # Cache for 10 minutes
        
        if cached_result is not None:
            return cached_result
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            where_clause = "" if include_inactive else "WHERE is_active = 1"
            
            cursor.execute(f'''
                SELECT * FROM categories {where_clause}
                ORDER BY sort_order, name
            ''')
            
            categories = []
            for row in cursor.fetchall():
                categories.append({
                    'id': row['id'],
                    'name': row['name'],
                    'color': row['color'],
                    'icon': row['icon'],
                    'parent_id': row['parent_id'],
                    'is_active': bool(row['is_active']),
                    'sort_order': row['sort_order']
                })
            
            self._cache_result(cache_key, categories)
            return categories
    
    def get_category_hierarchy(self) -> Dict:
        """Get categories organized in hierarchical structure"""
        categories = self.get_categories()
        hierarchy = {}
        
        for category in categories:
            if category['parent_id'] is None:
                category['children'] = []
                hierarchy[category['id']] = category
            else:
                parent_id = category['parent_id']
                if parent_id in hierarchy:
                    hierarchy[parent_id]['children'].append(category)
        
        return hierarchy
    
    # Budget Management
    def add_budget(self, category_id: int, amount: float, period: str, 
                  start_date: str, end_date: Optional[str] = None) -> int:
        """Add a new budget"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO budgets (category_id, amount, period, start_date, end_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (category_id, amount, period, start_date, end_date))
            conn.commit()
            
            self.clear_cache()
            return cursor.lastrowid
    
    def get_budgets(self, category_id: Optional[int] = None) -> List[Budget]:
        """Get budgets with optional category filter"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT b.*, c.name as category_name
                FROM budgets b
                JOIN categories c ON b.category_id = c.id
                WHERE b.is_active = 1
            '''
            params = []
            
            if category_id:
                query += " AND b.category_id = ?"
                params.append(category_id)
            
            query += " ORDER BY b.start_date DESC"
            
            cursor.execute(query, params)
            
            budgets = []
            for row in cursor.fetchall():
                budgets.append(Budget(
                    id=row['id'],
                    category=row['category_name'],
                    amount=row['amount'],
                    period=row['period'],
                    start_date=row['start_date'],
                    end_date=row['end_date'],
                    is_active=bool(row['is_active'])
                ))
            
            return budgets
    
    def get_budget_status(self, category_id: int, period: str) -> Dict:
        """Get budget status for a category and period"""
        budgets = self.get_budgets(category_id)
        if not budgets:
            return {'budget': 0, 'spent': 0, 'remaining': 0, 'percentage': 0}
        
        budget = next((b for b in budgets if b.period == period), None)
        if not budget:
            return {'budget': 0, 'spent': 0, 'remaining': 0, 'percentage': 0}
        
        # Calculate spent amount for the period
        start_date = budget.start_date
        end_date = budget.end_date or date.today().strftime('%Y-%m-%d')
        
        expenses_df = self.get_expenses(start_date, end_date, category_id)
        spent = expenses_df['amount'].sum() if not expenses_df.empty else 0
        
        remaining = budget.amount - spent
        percentage = (spent / budget.amount * 100) if budget.amount > 0 else 0
        
        return {
            'budget': budget.amount,
            'spent': spent,
            'remaining': remaining,
            'percentage': percentage,
            'is_over_budget': spent > budget.amount
        }
    
    # Recurring Expenses
    def add_recurring_expense(self, name: str, category_id: int, amount: float,
                            frequency: str, next_date: str, description: str = "") -> int:
        """Add a new recurring expense"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO recurring_expenses (name, category_id, amount, frequency, 
                                              next_date, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, category_id, amount, frequency, next_date, description))
            conn.commit()
            
            self.clear_cache()
            return cursor.lastrowid
    
    def get_recurring_expenses(self, active_only: bool = True) -> List[RecurringExpense]:
        """Get recurring expenses"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            where_clause = "WHERE is_active = 1" if active_only else ""
            
            cursor.execute(f'''
                SELECT r.*, c.name as category_name
                FROM recurring_expenses r
                JOIN categories c ON r.category_id = c.id
                {where_clause}
                ORDER BY r.next_date
            ''')
            
            recurring_expenses = []
            for row in cursor.fetchall():
                recurring_expenses.append(RecurringExpense(
                    id=row['id'],
                    name=row['name'],
                    category=row['category_name'],
                    amount=row['amount'],
                    frequency=row['frequency'],
                    next_date=row['next_date'],
                    is_active=bool(row['is_active']),
                    description=row['description']
                ))
            
            return recurring_expenses
    
    def process_recurring_expenses(self) -> List[int]:
        """Process recurring expenses that are due and create expense records"""
        today = date.today().strftime('%Y-%m-%d')
        recurring_expenses = self.get_recurring_expenses()
        created_expenses = []
        
        for recurring in recurring_expenses:
            if recurring.next_date <= today:
                # Create expense record
                expense_id = self.add_expense(
                    date=recurring.next_date,
                    category_id=self.get_category_id_by_name(recurring.category),
                    description=recurring.description,
                    amount=recurring.amount
                )
                created_expenses.append(expense_id)
                
                # Update next execution date
                self.update_recurring_next_date(recurring.id, recurring.frequency)
        
        return created_expenses
    
    def update_recurring_next_date(self, recurring_id: int, frequency: str):
        """Update the next execution date for a recurring expense"""
        from dateutil.relativedelta import relativedelta
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT next_date FROM recurring_expenses WHERE id = ?", (recurring_id,))
            current_date = datetime.strptime(cursor.fetchone()['next_date'], '%Y-%m-%d').date()
            
            # Calculate next date based on frequency
            if frequency == 'daily':
                next_date = current_date + timedelta(days=1)
            elif frequency == 'weekly':
                next_date = current_date + timedelta(weeks=1)
            elif frequency == 'monthly':
                next_date = current_date + relativedelta(months=1)
            elif frequency == 'yearly':
                next_date = current_date + relativedelta(years=1)
            else:
                return
            
            cursor.execute('''
                UPDATE recurring_expenses 
                SET next_date = ?, last_executed = ?
                WHERE id = ?
            ''', (next_date.strftime('%Y-%m-%d'), date.today().strftime('%Y-%m-%d'), recurring_id))
            conn.commit()
    
    # Analytics and Reporting
    def get_summary_by_category(self, start_date: Optional[str] = None, 
                              end_date: Optional[str] = None) -> pd.DataFrame:
        """Get expense summary grouped by category with optimized query"""
        cache_key = self._get_cache_key('get_summary_by_category', start_date, end_date)
        cached_result = self._get_cached_result(cache_key)
        
        if cached_result is not None:
            return cached_result
        
        expenses_df = self.get_expenses(start_date, end_date)
        if expenses_df.empty:
            return pd.DataFrame()
        
        summary = expenses_df.groupby(['category_id', 'category_name']).agg({
            'amount': ['sum', 'count', 'mean'],
            'category_color': 'first',
            'category_icon': 'first'
        }).round(2)
        
        summary.columns = ['total_amount', 'transaction_count', 'average_amount', 'color', 'icon']
        summary = summary.reset_index().sort_values('total_amount', ascending=False)
        
        self._cache_result(cache_key, summary)
        return summary
    
    def get_monthly_summary(self, year: Optional[int] = None) -> pd.DataFrame:
        """Get monthly expense summary with optimized performance"""
        cache_key = self._get_cache_key('get_monthly_summary', year)
        cached_result = self._get_cached_result(cache_key, max_age=600)
        
        if cached_result is not None:
            return cached_result
        
        expenses_df = self.get_expenses()
        if expenses_df.empty:
            return pd.DataFrame()
        
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        
        if year:
            expenses_df = expenses_df[expenses_df['date'].dt.year == year]
        
        expenses_df['month'] = expenses_df['date'].dt.to_period('M')
        monthly = expenses_df.groupby('month')['amount'].agg(['sum', 'count', 'mean']).reset_index()
        monthly['month_str'] = monthly['month'].astype(str)
        monthly.columns = ['month', 'total_amount', 'transaction_count', 'average_amount', 'month_str']
        
        self._cache_result(cache_key, monthly)
        return monthly
    
    def get_spending_trends(self, days: int = 30) -> pd.DataFrame:
        """Get spending trends for the last N days"""
        end_date = date.today().strftime('%Y-%m-%d')
        start_date = (date.today() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        expenses_df = self.get_expenses(start_date, end_date)
        if expenses_df.empty:
            return pd.DataFrame()
        
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        daily_spending = expenses_df.groupby('date')['amount'].sum().reset_index()
        daily_spending['date'] = daily_spending['date'].dt.strftime('%Y-%m-%d')
        
        return daily_spending
    
    # Utility Methods
    def get_category_id_by_name(self, name: str) -> Optional[int]:
        """Get category ID by name"""
        categories = self.get_categories()
        for category in categories:
            if category['name'] == name:
                return category['id']
        return None
    
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
                conn.commit()
                
                self.clear_cache()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting expense: {e}")
            return False
    
    def update_expense(self, expense_id: int, date: str, category_id: int, 
                      description: str, amount: float, currency_code: str = 'USD',
                      tags: List[str] = None) -> bool:
        """Update an existing expense"""
        try:
            tags_json = json.dumps(tags or [])
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE expenses 
                    SET date = ?, category_id = ?, description = ?, amount = ?, 
                        currency_code = ?, tags = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (date, category_id, description, amount, currency_code, tags_json, expense_id))
                conn.commit()
                
                self.clear_cache()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating expense: {e}")
            return False
    
    def get_database_stats(self) -> Dict:
        """Get database statistics for monitoring"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get table sizes
            cursor.execute("SELECT COUNT(*) FROM expenses")
            expense_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM categories")
            category_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM budgets")
            budget_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM recurring_expenses")
            recurring_count = cursor.fetchone()[0]
            
            # Get total amount
            cursor.execute("SELECT SUM(amount) FROM expenses")
            total_amount = cursor.fetchone()[0] or 0
            
            return {
                'expense_count': expense_count,
                'category_count': category_count,
                'budget_count': budget_count,
                'recurring_count': recurring_count,
                'total_amount': total_amount,
                'cache_size': len(self.cache) if self.cache else 0
            }
    
    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception as e:
            print(f"Error creating backup: {e}")
            return False
    
    def restore_database(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            import shutil
            shutil.copy2(backup_path, self.db_path)
            self.clear_cache()
            return True
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return False
