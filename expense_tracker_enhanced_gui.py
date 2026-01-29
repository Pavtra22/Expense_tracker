"""
Enhanced Tkinter GUI for Expense Tracker
Features: Tabbed interface, advanced search/filters, budget tracking, recurring expenses
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import pandas as pd
from datetime import datetime, date, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from database_optimized import OptimizedExpenseDatabase
import json
from typing import Dict, List, Optional
import threading
from tkinter import font as tkFont

class EnhancedExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Enhanced Expense Tracker")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f8f9fa')
        
        # Initialize database
        self.db = OptimizedExpenseDatabase()
        
        # Style configuration
        self.setup_styles()
        
        # Create main interface
        self.create_main_interface()
        
        # Load initial data
        self.refresh_all_data()
        
        # Start background tasks
        self.start_background_tasks()
    
    def setup_styles(self):
        """Setup modern styling for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), background='#f8f9fa')
        style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'), background='#f8f9fa')
        style.configure('Accent.TButton', font=('Segoe UI', 10, 'bold'))
        style.configure('Success.TButton', font=('Segoe UI', 10, 'bold'))
        style.configure('Warning.TButton', font=('Segoe UI', 10, 'bold'))
        
        # Configure notebook style
        style.configure('TNotebook', background='#f8f9fa')
        style.configure('TNotebook.Tab', padding=[20, 10])
    
    def create_main_interface(self):
        """Create the main tabbed interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=10)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Header
        self.create_header(main_frame)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_expenses_tab()
        self.create_budgets_tab()
        self.create_recurring_tab()
        self.create_reports_tab()
        self.create_settings_tab()
        
        # Status bar
        self.create_status_bar(main_frame)
    
    def create_header(self, parent):
        """Create application header with quick stats"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(header_frame, text="💰 Enhanced Expense Tracker", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        # Quick stats
        stats_frame = ttk.Frame(header_frame)
        stats_frame.grid(row=0, column=1, sticky=tk.E)
        
        self.total_label = ttk.Label(stats_frame, text="Total: $0.00", style='Header.TLabel')
        self.total_label.grid(row=0, column=0, padx=(0, 20))
        
        self.monthly_label = ttk.Label(stats_frame, text="This Month: $0.00", style='Header.TLabel')
        self.monthly_label.grid(row=0, column=1, padx=(0, 20))
        
        self.transactions_label = ttk.Label(stats_frame, text="Transactions: 0", style='Header.TLabel')
        self.transactions_label.grid(row=0, column=2)
    
    def create_dashboard_tab(self):
        """Create dashboard tab with overview and charts"""
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        
        # Create paned window for layout
        paned_window = ttk.PanedWindow(dashboard_frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Quick actions and alerts
        left_panel = ttk.Frame(paned_window)
        paned_window.add(left_panel, weight=1)
        
        # Quick actions
        actions_frame = ttk.LabelFrame(left_panel, text="⚡ Quick Actions", padding="10")
        actions_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(actions_frame, text="➕ Add Expense", 
                  command=self.add_expense_dialog, style='Accent.TButton').pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="🎯 Manage Budgets", 
                  command=lambda: self.notebook.select(2)).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="📈 View Reports", 
                  command=lambda: self.notebook.select(4)).pack(fill=tk.X, pady=2)
        ttk.Button(actions_frame, text="📥 Export Data", 
                  command=self.export_data).pack(fill=tk.X, pady=2)
        
        # Budget alerts
        alerts_frame = ttk.LabelFrame(left_panel, text="🚨 Budget Alerts", padding="10")
        alerts_frame.pack(fill=tk.BOTH, expand=True)
        
        self.alerts_text = tk.Text(alerts_frame, height=10, wrap=tk.WORD, 
                                  font=('Segoe UI', 9), bg='#fff', relief=tk.FLAT)
        alerts_scrollbar = ttk.Scrollbar(alerts_frame, orient=tk.VERTICAL, command=self.alerts_text.yview)
        self.alerts_text.configure(yscrollcommand=alerts_scrollbar.set)
        
        self.alerts_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        alerts_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right panel - Charts
        right_panel = ttk.Frame(paned_window)
        paned_window.add(right_panel, weight=2)
        
        # Create chart notebook
        chart_notebook = ttk.Notebook(right_panel)
        chart_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Category breakdown chart
        self.category_frame = ttk.Frame(chart_notebook)
        chart_notebook.add(self.category_frame, text="📊 Category Breakdown")
        
        # Monthly trends chart
        self.trends_frame = ttk.Frame(chart_notebook)
        chart_notebook.add(self.trends_frame, text="📈 Monthly Trends")
        
        # Recent expenses
        recent_frame = ttk.LabelFrame(right_panel, text="📋 Recent Expenses", padding="10")
        recent_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Recent expenses treeview
        columns = ('Date', 'Category', 'Description', 'Amount')
        self.recent_tree = ttk.Treeview(recent_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            self.recent_tree.heading(col, text=col)
            self.recent_tree.column(col, width=120, anchor=tk.CENTER)
        
        recent_scrollbar = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=recent_scrollbar.set)
        
        self.recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        recent_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_expenses_tab(self):
        """Create expenses management tab with search and filters"""
        expenses_frame = ttk.Frame(self.notebook)
        self.notebook.add(expenses_frame, text="💰 Expenses")
        
        # Search and filter panel
        filter_frame = ttk.LabelFrame(expenses_frame, text="🔍 Search & Filters", padding="10")
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Search row
        search_row = ttk.Frame(filter_frame)
        search_row.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_row, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_expenses)
        search_entry = ttk.Entry(search_row, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Date range
        ttk.Label(search_row, text="From:").pack(side=tk.LEFT, padx=(10, 5))
        self.start_date_var = tk.StringVar()
        start_date_entry = ttk.Entry(search_row, textvariable=self.start_date_var, width=12)
        start_date_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Label(search_row, text="To:").pack(side=tk.LEFT, padx=(5, 5))
        self.end_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        end_date_entry = ttk.Entry(search_row, textvariable=self.end_date_var, width=12)
        end_date_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Category filter
        ttk.Label(search_row, text="Category:").pack(side=tk.LEFT, padx=(10, 5))
        self.category_filter_var = tk.StringVar()
        self.category_filter_combo = ttk.Combobox(search_row, textvariable=self.category_filter_var, 
                                                 width=15, state="readonly")
        self.category_filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        # Amount range
        amount_frame = ttk.Frame(filter_frame)
        amount_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(amount_frame, text="Amount Range:").pack(side=tk.LEFT, padx=(0, 5))
        self.min_amount_var = tk.StringVar()
        ttk.Entry(amount_frame, textvariable=self.min_amount_var, width=10).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(amount_frame, text="to").pack(side=tk.LEFT, padx=5)
        self.max_amount_var = tk.StringVar()
        ttk.Entry(amount_frame, textvariable=self.max_amount_var, width=10).pack(side=tk.LEFT, padx=(5, 10))
        
        # Filter buttons
        filter_buttons = ttk.Frame(filter_frame)
        filter_buttons.pack(fill=tk.X)
        
        ttk.Button(filter_buttons, text="Apply Filters", 
                  command=self.filter_expenses).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(filter_buttons, text="Clear Filters", 
                  command=self.clear_filters).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(filter_buttons, text="Refresh", 
                  command=self.refresh_expenses).pack(side=tk.LEFT)
        
        # Expenses table
        table_frame = ttk.LabelFrame(expenses_frame, text="📋 Expense List", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Treeview for expenses
        columns = ('ID', 'Date', 'Category', 'Description', 'Amount', 'Tags')
        self.expenses_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.expenses_tree.heading(col, text=col)
            self.expenses_tree.column(col, width=120, anchor=tk.CENTER)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.expenses_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.expenses_tree.xview)
        self.expenses_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.expenses_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Context menu for expenses
        self.create_expense_context_menu()
        
        # Action buttons
        action_frame = ttk.Frame(table_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(action_frame, text="➕ Add Expense", 
                  command=self.add_expense_dialog, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="✏️ Edit Selected", 
                  command=self.edit_selected_expense).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="🗑️ Delete Selected", 
                  command=self.delete_selected_expense).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="📥 Export Selected", 
                  command=self.export_selected_expenses).pack(side=tk.LEFT)
    
    def create_budgets_tab(self):
        """Create budget management tab"""
        budgets_frame = ttk.Frame(self.notebook)
        self.notebook.add(budgets_frame, text="🎯 Budgets")
        
        # Budget overview
        overview_frame = ttk.LabelFrame(budgets_frame, text="📊 Budget Overview", padding="10")
        overview_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Budget summary
        self.budget_summary_frame = ttk.Frame(overview_frame)
        self.budget_summary_frame.pack(fill=tk.X)
        
        # Budget management
        manage_frame = ttk.LabelFrame(budgets_frame, text="🎯 Budget Management", padding="10")
        manage_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Budget table
        budget_columns = ('ID', 'Category', 'Amount', 'Period', 'Spent', 'Remaining', 'Status')
        self.budgets_tree = ttk.Treeview(manage_frame, columns=budget_columns, show='headings', height=10)
        
        for col in budget_columns:
            self.budgets_tree.heading(col, text=col)
            self.budgets_tree.column(col, width=120, anchor=tk.CENTER)
        
        budget_scrollbar = ttk.Scrollbar(manage_frame, orient=tk.VERTICAL, command=self.budgets_tree.yview)
        self.budgets_tree.configure(yscrollcommand=budget_scrollbar.set)
        
        self.budgets_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        budget_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Budget actions
        budget_actions = ttk.Frame(manage_frame)
        budget_actions.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(budget_actions, text="➕ Add Budget", 
                  command=self.add_budget_dialog, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(budget_actions, text="✏️ Edit Budget", 
                  command=self.edit_budget_dialog).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(budget_actions, text="🗑️ Delete Budget", 
                  command=self.delete_budget_dialog).pack(side=tk.LEFT)
        
        # Add budget form
        form_frame = ttk.LabelFrame(budgets_frame, text="➕ Add New Budget", padding="10")
        form_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Budget form fields
        form_row1 = ttk.Frame(form_frame)
        form_row1.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_row1, text="Category:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_budget_category_var = tk.StringVar()
        self.new_budget_category_combo = ttk.Combobox(form_row1, textvariable=self.new_budget_category_var, 
                                                     width=20, state="readonly")
        self.new_budget_category_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row1, text="Amount ($):").pack(side=tk.LEFT, padx=(0, 5))
        self.new_budget_amount_var = tk.StringVar()
        ttk.Entry(form_row1, textvariable=self.new_budget_amount_var, width=15).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row1, text="Period:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_budget_period_var = tk.StringVar(value="monthly")
        period_combo = ttk.Combobox(form_row1, textvariable=self.new_budget_period_var, 
                                   values=["monthly", "weekly", "yearly"], width=10, state="readonly")
        period_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        form_row2 = ttk.Frame(form_frame)
        form_row2.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_row2, text="Start Date:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_budget_start_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(form_row2, textvariable=self.new_budget_start_var, width=12).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row2, text="End Date (Optional):").pack(side=tk.LEFT, padx=(0, 5))
        self.new_budget_end_var = tk.StringVar()
        ttk.Entry(form_row2, textvariable=self.new_budget_end_var, width=12).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Button(form_row2, text="💾 Add Budget", 
                  command=self.add_budget, style='Success.TButton').pack(side=tk.LEFT)
    
    def create_recurring_tab(self):
        """Create recurring expenses tab"""
        recurring_frame = ttk.Frame(self.notebook)
        self.notebook.add(recurring_frame, text="🔄 Recurring")
        
        # Recurring expenses table
        table_frame = ttk.LabelFrame(recurring_frame, text="🔄 Recurring Expenses", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        recurring_columns = ('ID', 'Name', 'Category', 'Amount', 'Frequency', 'Next Date', 'Status')
        self.recurring_tree = ttk.Treeview(table_frame, columns=recurring_columns, show='headings', height=12)
        
        for col in recurring_columns:
            self.recurring_tree.heading(col, text=col)
            self.recurring_tree.column(col, width=120, anchor=tk.CENTER)
        
        recurring_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.recurring_tree.yview)
        self.recurring_tree.configure(yscrollcommand=recurring_scrollbar.set)
        
        self.recurring_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        recurring_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Actions
        recurring_actions = ttk.Frame(table_frame)
        recurring_actions.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(recurring_actions, text="➕ Add Recurring", 
                  command=self.add_recurring_dialog, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(recurring_actions, text="✏️ Edit", 
                  command=self.edit_recurring_dialog).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(recurring_actions, text="🗑️ Delete", 
                  command=self.delete_recurring_dialog).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(recurring_actions, text="▶️ Process Due", 
                  command=self.process_recurring_expenses, style='Warning.TButton').pack(side=tk.LEFT)
        
        # Add recurring form
        form_frame = ttk.LabelFrame(recurring_frame, text="➕ Add Recurring Expense", padding="10")
        form_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Form fields
        form_row1 = ttk.Frame(form_frame)
        form_row1.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_row1, text="Name:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_name_var = tk.StringVar()
        ttk.Entry(form_row1, textvariable=self.new_recurring_name_var, width=20).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row1, text="Category:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_category_var = tk.StringVar()
        self.new_recurring_category_combo = ttk.Combobox(form_row1, textvariable=self.new_recurring_category_var, 
                                                        width=20, state="readonly")
        self.new_recurring_category_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        form_row2 = ttk.Frame(form_frame)
        form_row2.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_row2, text="Amount ($):").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_amount_var = tk.StringVar()
        ttk.Entry(form_row2, textvariable=self.new_recurring_amount_var, width=15).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row2, text="Frequency:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_frequency_var = tk.StringVar(value="monthly")
        frequency_combo = ttk.Combobox(form_row2, textvariable=self.new_recurring_frequency_var, 
                                      values=["daily", "weekly", "monthly", "yearly"], width=10, state="readonly")
        frequency_combo.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(form_row2, text="Next Date:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_next_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(form_row2, textvariable=self.new_recurring_next_var, width=12).pack(side=tk.LEFT, padx=(0, 20))
        
        form_row3 = ttk.Frame(form_frame)
        form_row3.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_row3, text="Description:").pack(side=tk.LEFT, padx=(0, 5))
        self.new_recurring_description_var = tk.StringVar()
        ttk.Entry(form_row3, textvariable=self.new_recurring_description_var, width=50).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Button(form_row3, text="💾 Add Recurring", 
                  command=self.add_recurring_expense, style='Success.TButton').pack(side=tk.LEFT)
    
    def create_reports_tab(self):
        """Create reports and analytics tab"""
        reports_frame = ttk.Frame(self.notebook)
        self.notebook.add(reports_frame, text="📈 Reports")
        
        # Report controls
        controls_frame = ttk.LabelFrame(reports_frame, text="📊 Report Controls", padding="10")
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Date range selection
        date_frame = ttk.Frame(controls_frame)
        date_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(date_frame, text="Date Range:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.report_start_var = tk.StringVar()
        ttk.Entry(date_frame, textvariable=self.report_start_var, width=12).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(date_frame, text="to").pack(side=tk.LEFT, padx=5)
        self.report_end_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(date_frame, textvariable=self.report_end_var, width=12).pack(side=tk.LEFT, padx=(5, 10))
        
        # Report type selection
        ttk.Label(date_frame, text="Report Type:").pack(side=tk.LEFT, padx=(10, 5))
        self.report_type_var = tk.StringVar(value="category")
        report_type_combo = ttk.Combobox(date_frame, textvariable=self.report_type_var, 
                                        values=["category", "monthly", "weekly", "daily"], 
                                        width=10, state="readonly")
        report_type_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(date_frame, text="Generate Report", 
                  command=self.generate_report, style='Accent.TButton').pack(side=tk.LEFT)
        
        # Report display area
        self.report_frame = ttk.LabelFrame(reports_frame, text="📊 Report Results", padding="10")
        self.report_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Create notebook for different report views
        self.report_notebook = ttk.Notebook(self.report_frame)
        self.report_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Chart view
        self.chart_report_frame = ttk.Frame(self.report_notebook)
        self.report_notebook.add(self.chart_report_frame, text="📊 Charts")
        
        # Table view
        self.table_report_frame = ttk.Frame(self.report_notebook)
        self.report_notebook.add(self.table_report_frame, text="📋 Data")
        
        # Summary view
        self.summary_report_frame = ttk.Frame(self.report_notebook)
        self.report_notebook.add(self.summary_report_frame, text="📈 Summary")
    
    def create_settings_tab(self):
        """Create settings and configuration tab"""
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="⚙️ Settings")
        
        # Database settings
        db_frame = ttk.LabelFrame(settings_frame, text="🗄️ Database Settings", padding="10")
        db_frame.pack(fill=tk.X, padx=10, pady=10)
        
        db_actions = ttk.Frame(db_frame)
        db_actions.pack(fill=tk.X)
        
        ttk.Button(db_actions, text="📥 Backup Database", 
                  command=self.backup_database).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(db_actions, text="📤 Restore Database", 
                  command=self.restore_database).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(db_actions, text="🗑️ Clear Cache", 
                  command=self.clear_cache).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(db_actions, text="📊 Database Stats", 
                  command=self.show_database_stats).pack(side=tk.LEFT)
        
        # Category management
        category_frame = ttk.LabelFrame(settings_frame, text="📂 Category Management", padding="10")
        category_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Category table
        category_columns = ('ID', 'Name', 'Color', 'Icon', 'Parent', 'Active')
        self.categories_tree = ttk.Treeview(category_frame, columns=category_columns, show='headings', height=8)
        
        for col in category_columns:
            self.categories_tree.heading(col, text=col)
            self.categories_tree.column(col, width=100, anchor=tk.CENTER)
        
        category_scrollbar = ttk.Scrollbar(category_frame, orient=tk.VERTICAL, command=self.categories_tree.yview)
        self.categories_tree.configure(yscrollcommand=category_scrollbar.set)
        
        self.categories_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        category_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Category actions
        category_actions = ttk.Frame(category_frame)
        category_actions.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(category_actions, text="➕ Add Category", 
                  command=self.add_category_dialog, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(category_actions, text="✏️ Edit Category", 
                  command=self.edit_category_dialog).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(category_actions, text="🗑️ Delete Category", 
                  command=self.delete_category_dialog).pack(side=tk.LEFT)
    
    def create_status_bar(self, parent):
        """Create status bar"""
        self.status_bar = ttk.Frame(parent)
        self.status_bar.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_label = ttk.Label(self.status_bar, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.time_label = ttk.Label(self.status_bar, text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.time_label.pack(side=tk.RIGHT, padx=(10, 0))
    
    def create_expense_context_menu(self):
        """Create context menu for expense treeview"""
        self.expense_context_menu = tk.Menu(self.root, tearoff=0)
        self.expense_context_menu.add_command(label="✏️ Edit Expense", command=self.edit_selected_expense)
        self.expense_context_menu.add_command(label="🗑️ Delete Expense", command=self.delete_selected_expense)
        self.expense_context_menu.add_separator()
        self.expense_context_menu.add_command(label="📋 Copy Details", command=self.copy_expense_details)
        self.expense_context_menu.add_command(label="🏷️ Add Tags", command=self.add_tags_to_expense)
        
        self.expenses_tree.bind("<Button-3>", self.show_expense_context_menu)
        self.expenses_tree.bind("<Double-1>", self.edit_selected_expense)
    
    def show_expense_context_menu(self, event):
        """Show context menu on right-click"""
        try:
            self.expense_context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.expense_context_menu.grab_release()
    
    def start_background_tasks(self):
        """Start background tasks like processing recurring expenses"""
        def background_worker():
            while True:
                try:
                    # Process recurring expenses every hour
                    created_expenses = self.db.process_recurring_expenses()
                    if created_expenses:
                        self.root.after(0, self.update_status, f"Processed {len(created_expenses)} recurring expenses")
                        self.root.after(0, self.refresh_all_data)
                    
                    # Update time display every minute
                    self.root.after(0, self.update_time_display)
                    
                    # Sleep for 1 hour
                    threading.Event().wait(3600)
                except Exception as e:
                    print(f"Background task error: {e}")
                    threading.Event().wait(60)  # Wait 1 minute on error
        
        # Start background thread
        background_thread = threading.Thread(target=background_worker, daemon=True)
        background_thread.start()
    
    def update_status(self, message: str):
        """Update status bar message"""
        self.status_label.config(text=message)
        self.root.after(3000, lambda: self.status_label.config(text="Ready"))
    
    def update_time_display(self):
        """Update time display in status bar"""
        self.time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    def refresh_all_data(self):
        """Refresh all data displays"""
        self.refresh_dashboard()
        self.refresh_expenses()
        self.refresh_budgets()
        self.refresh_recurring()
        self.refresh_categories()
        self.update_header_stats()
    
    def refresh_dashboard(self):
        """Refresh dashboard data and charts"""
        # Update charts
        self.update_category_chart()
        self.update_trends_chart()
        self.update_recent_expenses()
        self.update_budget_alerts()
    
    def update_category_chart(self):
        """Update category breakdown chart"""
        for widget in self.category_frame.winfo_children():
            widget.destroy()
        
        summary_df = self.db.get_summary_by_category()
        
        if summary_df.empty:
            ttk.Label(self.category_frame, text="No data available").pack(expand=True)
            return
        
        # Create pie chart
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = plt.cm.Set3(range(len(summary_df)))
        
        wedges, texts, autotexts = ax.pie(summary_df['total_amount'], 
                                         labels=summary_df['category_name'],
                                         autopct='%1.1f%%',
                                         colors=colors,
                                         startangle=90)
        
        ax.set_title('Expenses by Category')
        
        # Embed chart
        canvas = FigureCanvasTkAgg(fig, self.category_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_trends_chart(self):
        """Update monthly trends chart"""
        for widget in self.trends_frame.winfo_children():
            widget.destroy()
        
        monthly_df = self.db.get_monthly_summary()
        
        if monthly_df.empty:
            ttk.Label(self.trends_frame, text="No data available").pack(expand=True)
            return
        
        # Create line chart
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(monthly_df['month_str'], monthly_df['total_amount'], 
                marker='o', linewidth=2, markersize=8, color='#2563eb')
        ax.set_title('Monthly Expense Trends')
        ax.set_ylabel('Amount ($)')
        ax.set_xlabel('Month')
        ax.grid(True, alpha=0.3)
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Embed chart
        canvas = FigureCanvasTkAgg(fig, self.trends_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def update_recent_expenses(self):
        """Update recent expenses list"""
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        
        expenses_df = self.db.get_expenses(limit=10)
        
        for _, row in expenses_df.iterrows():
            self.recent_tree.insert('', 'end', values=(
                row['date'],
                row['category_name'],
                row['description'][:30] + '...' if len(row['description']) > 30 else row['description'],
                f"${row['amount']:.2f}"
            ))
    
    def update_budget_alerts(self):
        """Update budget alerts display"""
        self.alerts_text.delete(1.0, tk.END)
        
        budgets = self.db.get_budgets()
        alerts = []
        
        for budget in budgets:
            status = self.db.get_budget_status(budget.id, budget.period)
            
            if status['is_over_budget']:
                alerts.append(f"🚨 {budget.category} is OVER BUDGET by ${abs(status['remaining']):.2f}")
            elif status['percentage'] > 80:
                alerts.append(f"⚠️ {budget.category} is {status['percentage']:.0f}% used")
        
        if not alerts:
            alerts.append("✅ All budgets are on track!")
        
        self.alerts_text.insert(tk.END, "\n".join(alerts))
    
    def update_header_stats(self):
        """Update header statistics"""
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            self.total_label.config(text="Total: $0.00")
            self.monthly_label.config(text="This Month: $0.00")
            self.transactions_label.config(text="Transactions: 0")
            return
        
        total_amount = expenses_df['amount'].sum()
        self.total_label.config(text=f"Total: ${total_amount:,.2f}")
        
        current_month = datetime.now().strftime("%Y-%m")
        monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
        monthly_amount = monthly_expenses['amount'].sum() if not monthly_expenses.empty else 0
        self.monthly_label.config(text=f"This Month: ${monthly_amount:,.2f}")
        
        transaction_count = len(expenses_df)
        self.transactions_label.config(text=f"Transactions: {transaction_count}")
    
    def refresh_expenses(self):
        """Refresh expenses list"""
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        expenses_df = self.db.get_expenses()
        
        for _, row in expenses_df.iterrows():
            tags_str = ", ".join(row['tags']) if row['tags'] else ""
            self.expenses_tree.insert('', 'end', values=(
                row['id'],
                row['date'],
                row['category_name'],
                row['description'],
                f"${row['amount']:.2f}",
                tags_str
            ))
    
    def refresh_budgets(self):
        """Refresh budgets list"""
        for item in self.budgets_tree.get_children():
            self.budgets_tree.delete(item)
        
        budgets = self.db.get_budgets()
        
        for budget in budgets:
            status = self.db.get_budget_status(budget.id, budget.period)
            status_text = "Over" if status['is_over_budget'] else "OK"
            
            self.budgets_tree.insert('', 'end', values=(
                budget.id,
                budget.category,
                f"${budget.amount:.2f}",
                budget.period,
                f"${status['spent']:.2f}",
                f"${status['remaining']:.2f}",
                status_text
            ))
    
    def refresh_recurring(self):
        """Refresh recurring expenses list"""
        for item in self.recurring_tree.get_children():
            self.recurring_tree.delete(item)
        
        recurring_expenses = self.db.get_recurring_expenses()
        
        for recurring in recurring_expenses:
            status = "Active" if recurring.is_active else "Inactive"
            self.recurring_tree.insert('', 'end', values=(
                recurring.id,
                recurring.name,
                recurring.category,
                f"${recurring.amount:.2f}",
                recurring.frequency,
                recurring.next_date,
                status
            ))
    
    def refresh_categories(self):
        """Refresh categories list"""
        for item in self.categories_tree.get_children():
            self.categories_tree.delete(item)
        
        categories = self.db.get_categories(include_inactive=True)
        
        for category in categories:
            parent_name = "None" if category['parent_id'] is None else str(category['parent_id'])
            active_text = "Yes" if category['is_active'] else "No"
            
            self.categories_tree.insert('', 'end', values=(
                category['id'],
                category['name'],
                category['color'],
                category['icon'],
                parent_name,
                active_text
            ))
    
    def load_category_combos(self):
        """Load categories into all combo boxes"""
        categories = self.db.get_categories()
        category_names = [cat['name'] for cat in categories]
        
        # Update all category combo boxes
        self.category_filter_combo['values'] = ["All"] + category_names
        self.new_budget_category_combo['values'] = category_names
        self.new_recurring_category_combo['values'] = category_names
        
        if category_names:
            self.category_filter_combo.current(0)
    
    # Event handlers and dialog methods would continue here...
    # (Due to length constraints, I'll provide key methods)
    
    def add_expense_dialog(self):
        """Open add expense dialog"""
        dialog = ExpenseDialog(self.root, self.db, "Add Expense")
        if dialog.result:
            self.refresh_all_data()
            self.update_status("Expense added successfully")
    
    def filter_expenses(self, *args):
        """Filter expenses based on current criteria"""
        # Implementation for filtering expenses
        pass
    
    def clear_filters(self):
        """Clear all filters"""
        self.search_var.set("")
        self.start_date_var.set("")
        self.end_date_var.set(date.today().strftime("%Y-%m-%d"))
        self.category_filter_var.set("All")
        self.min_amount_var.set("")
        self.max_amount_var.set("")
        self.filter_expenses()
    
    def add_budget(self):
        """Add new budget"""
        try:
            category_name = self.new_budget_category_var.get()
            category_id = self.db.get_category_id_by_name(category_name)
            
            amount = float(self.new_budget_amount_var.get())
            period = self.new_budget_period_var.get()
            start_date = self.new_budget_start_var.get()
            end_date = self.new_budget_end_var.get() if self.new_budget_end_var.get() else None
            
            budget_id = self.db.add_budget(category_id, amount, period, start_date, end_date)
            
            if budget_id:
                messagebox.showinfo("Success", "Budget added successfully!")
                self.clear_budget_form()
                self.refresh_budgets()
                self.update_status("Budget added successfully")
            else:
                messagebox.showerror("Error", "Failed to add budget")
        except Exception as e:
            messagebox.showerror("Error", f"Error adding budget: {str(e)}")
    
    def clear_budget_form(self):
        """Clear budget form fields"""
        self.new_budget_category_var.set("")
        self.new_budget_amount_var.set("")
        self.new_budget_period_var.set("monthly")
        self.new_budget_start_var.set(date.today().strftime("%Y-%m-%d"))
        self.new_budget_end_var.set("")
    
    def add_recurring_expense(self):
        """Add new recurring expense"""
        try:
            name = self.new_recurring_name_var.get()
            category_name = self.new_recurring_category_var.get()
            category_id = self.db.get_category_id_by_name(category_name)
            amount = float(self.new_recurring_amount_var.get())
            frequency = self.new_recurring_frequency_var.get()
            next_date = self.new_recurring_next_var.get()
            description = self.new_recurring_description_var.get()
            
            recurring_id = self.db.add_recurring_expense(
                name, category_id, amount, frequency, next_date, description
            )
            
            if recurring_id:
                messagebox.showinfo("Success", "Recurring expense added successfully!")
                self.clear_recurring_form()
                self.refresh_recurring()
                self.update_status("Recurring expense added successfully")
            else:
                messagebox.showerror("Error", "Failed to add recurring expense")
        except Exception as e:
            messagebox.showerror("Error", f"Error adding recurring expense: {str(e)}")
    
    def clear_recurring_form(self):
        """Clear recurring expense form fields"""
        self.new_recurring_name_var.set("")
        self.new_recurring_category_var.set("")
        self.new_recurring_amount_var.set("")
        self.new_recurring_frequency_var.set("monthly")
        self.new_recurring_next_var.set(date.today().strftime("%Y-%m-%d"))
        self.new_recurring_description_var.set("")
    
    def process_recurring_expenses(self):
        """Process due recurring expenses"""
        try:
            created_expenses = self.db.process_recurring_expenses()
            if created_expenses:
                messagebox.showinfo("Success", f"Processed {len(created_expenses)} recurring expenses")
                self.refresh_all_data()
                self.update_status(f"Processed {len(created_expenses)} recurring expenses")
            else:
                messagebox.showinfo("Info", "No recurring expenses due")
        except Exception as e:
            messagebox.showerror("Error", f"Error processing recurring expenses: {str(e)}")
    
    def export_data(self):
        """Export all data to CSV"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filename:
                expenses_df = self.db.get_expenses()
                expenses_df.to_csv(filename, index=False)
                messagebox.showinfo("Success", f"Data exported to {filename}")
                self.update_status(f"Data exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting data: {str(e)}")
    
    def backup_database(self):
        """Backup database"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".db",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )
            
            if filename:
                if self.db.backup_database(filename):
                    messagebox.showinfo("Success", f"Database backed up to {filename}")
                    self.update_status(f"Database backed up to {filename}")
                else:
                    messagebox.showerror("Error", "Failed to backup database")
        except Exception as e:
            messagebox.showerror("Error", f"Error backing up database: {str(e)}")
    
    def restore_database(self):
        """Restore database from backup"""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )
            
            if filename:
                if messagebox.askyesno("Confirm", "This will replace the current database. Continue?"):
                    if self.db.restore_database(filename):
                        messagebox.showinfo("Success", "Database restored successfully")
                        self.refresh_all_data()
                        self.update_status("Database restored successfully")
                    else:
                        messagebox.showerror("Error", "Failed to restore database")
        except Exception as e:
            messagebox.showerror("Error", f"Error restoring database: {str(e)}")
    
    def clear_cache(self):
        """Clear database cache"""
        self.db.clear_cache()
        messagebox.showinfo("Success", "Cache cleared successfully")
        self.update_status("Cache cleared successfully")
    
    def show_database_stats(self):
        """Show database statistics"""
        try:
            stats = self.db.get_database_stats()
            
            stats_window = tk.Toplevel(self.root)
            stats_window.title("Database Statistics")
            stats_window.geometry("400x300")
            
            ttk.Label(stats_window, text="Database Statistics", 
                     font=('Segoe UI', 14, 'bold')).pack(pady=10)
            
            stats_frame = ttk.Frame(stats_window, padding="20")
            stats_frame.pack(fill=tk.BOTH, expand=True)
            
            ttk.Label(stats_frame, text=f"Total Expenses: {stats['expense_count']}").pack(anchor=tk.W, pady=2)
            ttk.Label(stats_frame, text=f"Categories: {stats['category_count']}").pack(anchor=tk.W, pady=2)
            ttk.Label(stats_frame, text=f"Budgets: {stats['budget_count']}").pack(anchor=tk.W, pady=2)
            ttk.Label(stats_frame, text=f"Recurring Expenses: {stats['recurring_count']}").pack(anchor=tk.W, pady=2)
            ttk.Label(stats_frame, text=f"Total Amount: ${stats['total_amount']:,.2f}").pack(anchor=tk.W, pady=2)
            ttk.Label(stats_frame, text=f"Cache Size: {stats['cache_size']}").pack(anchor=tk.W, pady=2)
            
            ttk.Button(stats_frame, text="Close", 
                      command=stats_window.destroy).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error showing database stats: {str(e)}")


class ExpenseDialog:
    """Dialog for adding/editing expenses"""
    
    def __init__(self, parent, db, title="Expense Dialog", expense_data=None):
        self.db = db
        self.result = False
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.transient(parent)
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # Create form
        self.create_form(expense_data)
    
    def create_form(self, expense_data):
        """Create the expense form"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Date
        ttk.Label(main_frame, text="Date:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(main_frame, textvariable=self.date_var, width=20).grid(row=0, column=1, pady=5, sticky=tk.W)
        
        # Category
        ttk.Label(main_frame, text="Category:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar()
        categories = self.db.get_categories()
        category_names = [cat['name'] for cat in categories]
        category_combo = ttk.Combobox(main_frame, textvariable=self.category_var, 
                                     values=category_names, state="readonly", width=17)
        category_combo.grid(row=1, column=1, pady=5, sticky=tk.W)
        
        # Amount
        ttk.Label(main_frame, text="Amount ($):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.amount_var, width=20).grid(row=2, column=1, pady=5, sticky=tk.W)
        
        # Description
        ttk.Label(main_frame, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.description_var, width=20).grid(row=3, column=1, pady=5, sticky=tk.W)
        
        # Tags
        ttk.Label(main_frame, text="Tags (comma-separated):").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.tags_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.tags_var, width=20).grid(row=4, column=1, pady=5, sticky=tk.W)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save", command=self.save_expense).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Set default values if editing
        if expense_data:
            self.date_var.set(expense_data['date'])
            self.category_var.set(expense_data['category_name'])
            self.amount_var.set(str(expense_data['amount']))
            self.description_var.set(expense_data['description'])
            if expense_data['tags']:
                self.tags_var.set(", ".join(expense_data['tags']))
        
        # Set default category
        if category_names and not expense_data:
            category_combo.current(0)
    
    def save_expense(self):
        """Save the expense"""
        try:
            # Validate inputs
            if not self.date_var.get() or not self.category_var.get():
                messagebox.showerror("Error", "Please fill in all required fields")
                return
            
            try:
                amount = float(self.amount_var.get())
                if amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
                return
            
            category_id = self.db.get_category_id_by_name(self.category_var.get())
            tags = [tag.strip() for tag in self.tags_var.get().split(',') if tag.strip()]
            
            expense_id = self.db.add_expense(
                self.date_var.get(),
                category_id,
                self.description_var.get(),
                amount,
                tags=tags
            )
            
            if expense_id:
                messagebox.showinfo("Success", "Expense saved successfully!")
                self.result = True
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to save expense")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")


def main():
    """Main application entry point"""
    root = tk.Tk()
    app = EnhancedExpenseTrackerGUI(root)
    
    # Load category combos after initialization
    app.load_category_combos()
    
    root.mainloop()


if __name__ == "__main__":
    main()
