import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pandas as pd
from datetime import datetime, date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from database import ExpenseDatabase

class ExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize database
        self.db = ExpenseDatabase()
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        
        # Create main frame
        self.create_widgets()
        self.refresh_data()
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Personal Expense Tracker", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Left panel - Add Expense
        left_frame = ttk.LabelFrame(main_frame, text="Add New Expense", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), padx=(0, 10))
        
        # Date entry
        ttk.Label(left_frame, text="Date:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(left_frame, textvariable=self.date_var, width=15)
        date_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Category selection
        ttk.Label(left_frame, text="Category:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(left_frame, textvariable=self.category_var, 
                                          width=15, state="readonly")
        self.category_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Amount entry
        ttk.Label(left_frame, text="Amount ($):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.amount_var = tk.StringVar()
        amount_entry = ttk.Entry(left_frame, textvariable=self.amount_var, width=15)
        amount_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Description entry
        ttk.Label(left_frame, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        desc_entry = ttk.Entry(left_frame, textvariable=self.description_var, width=15)
        desc_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Add button
        add_button = ttk.Button(left_frame, text="Add Expense", 
                               command=self.add_expense, style='Accent.TButton')
        add_button.grid(row=4, column=0, columnspan=2, pady=15)
        
        # Right panel - Summary
        right_frame = ttk.LabelFrame(main_frame, text="Quick Summary", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N))
        
        # Summary labels
        self.total_label = ttk.Label(right_frame, text="Total Expenses: $0.00", 
                                    font=('Arial', 12, 'bold'))
        self.total_label.grid(row=0, column=0, pady=5)
        
        self.monthly_label = ttk.Label(right_frame, text="This Month: $0.00", 
                                      font=('Arial', 10))
        self.monthly_label.grid(row=1, column=0, pady=5)
        
        self.transactions_label = ttk.Label(right_frame, text="Total Transactions: 0", 
                                           font=('Arial', 10))
        self.transactions_label.grid(row=2, column=0, pady=5)
        
        # Buttons frame
        buttons_frame = ttk.Frame(right_frame)
        buttons_frame.grid(row=3, column=0, pady=15)
        
        ttk.Button(buttons_frame, text="View Reports", 
                  command=self.show_reports).grid(row=0, column=0, padx=5)
        ttk.Button(buttons_frame, text="Export CSV", 
                  command=self.export_csv).grid(row=0, column=1, padx=5)
        
        # Bottom panel - Expense List
        bottom_frame = ttk.LabelFrame(main_frame, text="Recent Expenses", padding="10")
        bottom_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.rowconfigure(0, weight=1)
        
        # Treeview for expenses
        columns = ('ID', 'Date', 'Category', 'Description', 'Amount')
        self.tree = ttk.Treeview(bottom_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor=tk.CENTER)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Context menu for tree
        self.create_context_menu()
        
        # Load categories
        self.load_categories()
    
    def create_context_menu(self):
        """Create context menu for expense list"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Edit Expense", command=self.edit_expense)
        self.context_menu.add_command(label="Delete Expense", command=self.delete_expense)
        
        self.tree.bind("<Button-3>", self.show_context_menu)  # Right-click
        self.tree.bind("<Double-1>", self.edit_expense)  # Double-click
    
    def show_context_menu(self, event):
        """Show context menu on right-click"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def load_categories(self):
        """Load categories into combobox"""
        categories = self.db.get_categories()
        category_names = [cat['name'] for cat in categories]
        self.category_combo['values'] = category_names
        if category_names:
            self.category_combo.current(0)
    
    def add_expense(self):
        """Add a new expense"""
        try:
            # Validate inputs
            if not self.date_var.get():
                messagebox.showerror("Error", "Please enter a date")
                return
            
            if not self.category_var.get():
                messagebox.showerror("Error", "Please select a category")
                return
            
            try:
                amount = float(self.amount_var.get())
                if amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
                return
            
            # Add to database
            expense_id = self.db.add_expense(
                self.date_var.get(),
                self.category_var.get(),
                self.description_var.get(),
                amount
            )
            
            if expense_id:
                messagebox.showinfo("Success", "Expense added successfully!")
                self.clear_form()
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to add expense")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def clear_form(self):
        """Clear the form fields"""
        self.date_var.set(date.today().strftime("%Y-%m-%d"))
        self.category_var.set("")
        self.amount_var.set("")
        self.description_var.set("")
    
    def refresh_data(self):
        """Refresh all data displays"""
        self.refresh_expense_list()
        self.refresh_summary()
    
    def refresh_expense_list(self):
        """Refresh the expense list treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get expenses
        expenses_df = self.db.get_expenses()
        
        # Add to treeview
        for _, row in expenses_df.iterrows():
            self.tree.insert('', 'end', values=(
                row['id'],
                row['date'],
                row['category'],
                row['description'],
                f"${row['amount']:.2f}"
            ))
    
    def refresh_summary(self):
        """Refresh summary information"""
        try:
            expenses_df = self.db.get_expenses()
            
            if expenses_df.empty:
                self.total_label.config(text="Total Expenses: $0.00")
                self.monthly_label.config(text="This Month: $0.00")
                self.transactions_label.config(text="Total Transactions: 0")
                return
            
            # Total expenses
            total_amount = expenses_df['amount'].sum()
            self.total_label.config(text=f"Total Expenses: ${total_amount:.2f}")
            
            # This month's expenses
            current_month = datetime.now().strftime("%Y-%m")
            monthly_df = expenses_df[expenses_df['date'].str.startswith(current_month)]
            monthly_amount = monthly_df['amount'].sum() if not monthly_df.empty else 0
            self.monthly_label.config(text=f"This Month: ${monthly_amount:.2f}")
            
            # Total transactions
            transaction_count = len(expenses_df)
            self.transactions_label.config(text=f"Total Transactions: {transaction_count}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error refreshing summary: {str(e)}")
    
    def edit_expense(self, event=None):
        """Edit selected expense"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an expense to edit")
            return
        
        # Get expense data
        item = self.tree.item(selected_item[0])
        expense_id = item['values'][0]
        
        # Get current expense data from database
        expenses_df = self.db.get_expenses()
        expense_row = expenses_df[expenses_df['id'] == expense_id].iloc[0]
        
        # Create edit dialog
        edit_dialog = ExpenseEditDialog(self.root, expense_row, self.db.get_categories())
        
        # Refresh if edited
        if edit_dialog.result:
            self.refresh_data()
    
    def delete_expense(self):
        """Delete selected expense"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an expense to delete")
            return
        
        # Confirm deletion
        item = self.tree.item(selected_item[0])
        expense_id = item['values'][0]
        
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete this expense?\n\n"
                              f"Date: {item['values'][1]}\n"
                              f"Category: {item['values'][2]}\n"
                              f"Amount: {item['values'][4]}"):
            if self.db.delete_expense(expense_id):
                messagebox.showinfo("Success", "Expense deleted successfully!")
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to delete expense")
    
    def show_reports(self):
        """Show detailed reports window"""
        ReportsWindow(self.root, self.db)
    
    def export_csv(self):
        """Export expenses to CSV"""
        try:
            expenses_df = self.db.get_expenses()
            if expenses_df.empty:
                messagebox.showwarning("Warning", "No expenses to export")
                return
            
            filename = f"expenses_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            expenses_df.to_csv(filename, index=False)
            messagebox.showinfo("Success", f"Expenses exported to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")


class ExpenseEditDialog:
    def __init__(self, parent, expense_data, categories):
        self.result = False
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Edit Expense")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.transient(parent)
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # Create form
        self.create_form(expense_data, categories)
    
    def create_form(self, expense_data, categories):
        """Create edit form"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Date
        ttk.Label(main_frame, text="Date:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=expense_data['date'])
        ttk.Entry(main_frame, textvariable=self.date_var, width=20).grid(row=0, column=1, pady=5)
        
        # Category
        ttk.Label(main_frame, text="Category:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar(value=expense_data['category'])
        category_combo = ttk.Combobox(main_frame, textvariable=self.category_var, 
                                     values=[cat['name'] for cat in categories], 
                                     state="readonly", width=17)
        category_combo.grid(row=1, column=1, pady=5)
        
        # Amount
        ttk.Label(main_frame, text="Amount ($):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.amount_var = tk.StringVar(value=str(expense_data['amount']))
        ttk.Entry(main_frame, textvariable=self.amount_var, width=20).grid(row=2, column=1, pady=5)
        
        # Description
        ttk.Label(main_frame, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar(value=expense_data['description'])
        ttk.Entry(main_frame, textvariable=self.description_var, width=20).grid(row=3, column=1, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save", command=self.save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        self.expense_id = expense_data['id']
        self.db = ExpenseDatabase()
    
    def save_changes(self):
        """Save the edited expense"""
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
            
            # Update expense
            if self.db.update_expense(
                self.expense_id,
                self.date_var.get(),
                self.category_var.get(),
                self.description_var.get(),
                amount
            ):
                messagebox.showinfo("Success", "Expense updated successfully!")
                self.result = True
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to update expense")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")


class ReportsWindow:
    def __init__(self, parent, db):
        self.db = db
        
        # Create reports window
        self.reports_window = tk.Toplevel(parent)
        self.reports_window.title("Expense Reports")
        self.reports_window.geometry("1000x700")
        self.reports_window.configure(bg='#f0f0f0')
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.reports_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Category summary tab
        category_frame = ttk.Frame(notebook)
        notebook.add(category_frame, text="Category Summary")
        self.create_category_summary(category_frame)
        
        # Monthly trends tab
        monthly_frame = ttk.Frame(notebook)
        notebook.add(monthly_frame, text="Monthly Trends")
        self.create_monthly_trends(monthly_frame)
        
        # Detailed view tab
        detailed_frame = ttk.Frame(notebook)
        notebook.add(detailed_frame, text="Detailed View")
        self.create_detailed_view(detailed_frame)
    
    def create_category_summary(self, parent):
        """Create category summary with chart"""
        # Get data
        summary_df = self.db.get_summary_by_category()
        
        if summary_df.empty:
            ttk.Label(parent, text="No expense data available", 
                     font=('Arial', 12)).pack(pady=50)
            return
        
        # Create matplotlib figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        
        # Pie chart
        colors = plt.cm.Set3(range(len(summary_df)))
        ax1.pie(summary_df['total_amount'], labels=summary_df['category'], 
                autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('Expenses by Category')
        
        # Bar chart
        bars = ax2.bar(summary_df['category'], summary_df['total_amount'], color=colors)
        ax2.set_title('Total Amount by Category')
        ax2.set_ylabel('Amount ($)')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'${height:.2f}', ha='center', va='bottom')
        
        plt.tight_layout()
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_monthly_trends(self, parent):
        """Create monthly trends chart"""
        # Get data
        monthly_df = self.db.get_monthly_summary()
        
        if monthly_df.empty:
            ttk.Label(parent, text="No expense data available", 
                     font=('Arial', 12)).pack(pady=50)
            return
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(monthly_df['month_str'], monthly_df['amount'], marker='o', linewidth=2, markersize=8)
        ax.set_title('Monthly Expense Trends')
        ax.set_ylabel('Amount ($)')
        ax.set_xlabel('Month')
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
        
        # Add value labels on points
        for i, (month, amount) in enumerate(zip(monthly_df['month_str'], monthly_df['amount'])):
            ax.annotate(f'${amount:.2f}', (month, amount), 
                       textcoords="offset points", xytext=(0,10), ha='center')
        
        plt.tight_layout()
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def create_detailed_view(self, parent):
        """Create detailed expense view"""
        # Filter frame
        filter_frame = ttk.Frame(parent)
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(filter_frame, text="Date Range:").pack(side=tk.LEFT, padx=5)
        
        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        
        ttk.Entry(filter_frame, textvariable=self.start_date_var, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Label(filter_frame, text="to").pack(side=tk.LEFT, padx=5)
        ttk.Entry(filter_frame, textvariable=self.end_date_var, width=12).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(filter_frame, text="Filter", 
                  command=self.filter_expenses).pack(side=tk.LEFT, padx=10)
        
        # Treeview for detailed expenses
        columns = ('ID', 'Date', 'Category', 'Description', 'Amount')
        self.detail_tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.detail_tree.heading(col, text=col)
            self.detail_tree.column(col, width=150, anchor=tk.CENTER)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.detail_tree.yview)
        h_scrollbar = ttk.Scrollbar(parent, orient=tk.HORIZONTAL, command=self.detail_tree.xview)
        self.detail_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.detail_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load initial data
        self.filter_expenses()
    
    def filter_expenses(self):
        """Filter and display expenses"""
        # Clear existing items
        for item in self.detail_tree.get_children():
            self.detail_tree.delete(item)
        
        # Get filtered expenses
        start_date = self.start_date_var.get() if self.start_date_var.get() else None
        end_date = self.end_date_var.get() if self.end_date_var.get() else None
        
        expenses_df = self.db.get_expenses(start_date, end_date)
        
        # Add to treeview
        for _, row in expenses_df.iterrows():
            self.detail_tree.insert('', 'end', values=(
                row['id'],
                row['date'],
                row['category'],
                row['description'],
                f"${row['amount']:.2f}"
            ))


def main():
    root = tk.Tk()
    app = ExpenseTrackerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
