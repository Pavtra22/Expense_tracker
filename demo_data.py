#!/usr/bin/env python3
"""
Demo Data Generator for Expense Tracker
Adds sample expense data to demonstrate the application features
"""

from database import ExpenseDatabase
from datetime import datetime, timedelta
import random

def generate_demo_data():
    """Generate sample expense data for demonstration"""
    
    print("Generating demo expense data...")
    
    # Initialize database
    db = ExpenseDatabase()
    
    # Sample categories and their typical spending patterns
    categories_data = [
        ("Food & Dining", 0.3),      # 30% of expenses
        ("Transportation", 0.15),    # 15% of expenses
        ("Shopping", 0.2),           # 20% of expenses
        ("Entertainment", 0.1),      # 10% of expenses
        ("Healthcare", 0.05),        # 5% of expenses
        ("Utilities", 0.1),          # 10% of expenses
        ("Travel", 0.05),            # 5% of expenses
        ("Education", 0.03),         # 3% of expenses
        ("Other", 0.02)              # 2% of expenses
    ]
    
    # Sample descriptions for each category
    descriptions = {
        "Food & Dining": [
            "Lunch at restaurant", "Coffee shop", "Grocery shopping", 
            "Takeout dinner", "Breakfast cafe", "Food delivery"
        ],
        "Transportation": [
            "Gas station", "Public transport", "Uber ride", 
            "Parking fee", "Car maintenance", "Taxi fare"
        ],
        "Shopping": [
            "Clothing store", "Online purchase", "Electronics", 
            "Home supplies", "Bookstore", "Gift shop"
        ],
        "Entertainment": [
            "Movie theater", "Concert tickets", "Streaming service", 
            "Sports event", "Gaming purchase", "Theater show"
        ],
        "Healthcare": [
            "Pharmacy", "Doctor visit", "Health insurance", 
            "Dental checkup", "Prescription", "Medical supplies"
        ],
        "Utilities": [
            "Electric bill", "Water bill", "Internet service", 
            "Phone bill", "Gas bill", "Trash service"
        ],
        "Travel": [
            "Hotel booking", "Flight ticket", "Train ticket", 
            "Travel insurance", "Tourist attraction", "Souvenirs"
        ],
        "Education": [
            "Course fee", "Books", "Online course", 
            "Software license", "Training material", "Certification"
        ],
        "Other": [
            "Bank fee", "ATM withdrawal", "Donation", 
            "Subscription", "Miscellaneous", "Service charge"
        ]
    }
    
    # Generate expenses for the last 3 months
    start_date = datetime.now() - timedelta(days=90)
    current_date = datetime.now()
    
    total_expenses = 0
    expense_count = 0
    
    while start_date < current_date:
        # Generate 1-5 expenses per day (random)
        daily_expense_count = random.randint(1, 5)
        
        for _ in range(daily_expense_count):
            # Select category based on probability
            category = random.choices(
                [cat[0] for cat in categories_data],
                weights=[cat[1] for cat in categories_data]
            )[0]
            
            # Generate amount based on category (typical spending ranges)
            amount_ranges = {
                "Food & Dining": (5, 50),
                "Transportation": (2, 30),
                "Shopping": (10, 200),
                "Entertainment": (8, 100),
                "Healthcare": (15, 150),
                "Utilities": (30, 200),
                "Travel": (50, 500),
                "Education": (20, 300),
                "Other": (5, 50)
            }
            
            min_amount, max_amount = amount_ranges[category]
            amount = round(random.uniform(min_amount, max_amount), 2)
            
            # Select random description
            description = random.choice(descriptions[category])
            
            # Add some variation to the date (not exactly same day)
            expense_date = start_date + timedelta(
                hours=random.randint(8, 20),
                minutes=random.randint(0, 59)
            )
            
            # Add expense to database
            db.add_expense(
                expense_date.strftime("%Y-%m-%d"),
                category,
                description,
                amount
            )
            
            total_expenses += amount
            expense_count += 1
        
        # Move to next day
        start_date += timedelta(days=1)
    
    print(f"✅ Generated {expense_count} sample expenses totaling ${total_expenses:.2f}")
    print(f"📊 Data covers the last 3 months")
    print(f"💾 Data saved to expenses.db")
    print()
    print("You can now run the application to see the demo data:")
    print("  python run_app.py")
    print()

def clear_demo_data():
    """Clear all demo data from the database"""
    db = ExpenseDatabase()
    
    # Get current expense count
    expenses_df = db.get_expenses()
    current_count = len(expenses_df)
    
    if current_count == 0:
        print("No expenses found in the database.")
        return
    
    confirm = input(f"Are you sure you want to delete all {current_count} expenses? (yes/no): ")
    
    if confirm.lower() == 'yes':
        # Clear all expenses (keep categories)
        with db.db_path as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM expenses")
            conn.commit()
        
        print(f"✅ Deleted {current_count} expenses from the database.")
    else:
        print("Operation cancelled.")

def main():
    """Main function"""
    print("=" * 50)
    print("🎭 Expense Tracker Demo Data Manager")
    print("=" * 50)
    print()
    print("Choose an option:")
    print("1. Generate demo data")
    print("2. Clear all data")
    print("3. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-3): ").strip()
            
            if choice == "1":
                generate_demo_data()
                break
            elif choice == "2":
                clear_demo_data()
                break
            elif choice == "3":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
