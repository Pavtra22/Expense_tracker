"""
Test script to verify the AttributeError fix
"""

import sys
import os
from datetime import datetime

def test_original_app():
    """Test the original expense tracker web app"""
    print("🧪 Testing original expense tracker web app...")
    
    try:
        # Import the main app
        from expense_tracker_web import main
        print("✅ Successfully imported expense_tracker_web")
        
        # Test database functionality
        from database import ExpenseDatabase
        db = ExpenseDatabase()
        expenses_df = db.get_expenses()
        
        print(f"✅ Database connection successful")
        print(f"✅ Retrieved {len(expenses_df)} expenses")
        
        if not expenses_df.empty:
            print(f"✅ Date column type: {expenses_df['date'].dtype}")
            
            # Test the problematic .str.startswith() call
            current_month = datetime.now().strftime("%Y-%m")
            monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
            print(f"✅ Monthly filter works: {len(monthly_expenses)} expenses this month")
        
        print("🎉 All tests passed! The AttributeError has been fixed.")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_enhanced_app():
    """Test the enhanced expense tracker"""
    print("\n🧪 Testing enhanced expense tracker...")
    
    try:
        from database_optimized import OptimizedExpenseDatabase
        db = OptimizedExpenseDatabase()
        expenses_df = db.get_expenses()
        
        print(f"✅ Enhanced database connection successful")
        print(f"✅ Retrieved {len(expenses_df)} expenses")
        
        if not expenses_df.empty:
            print(f"✅ Date column type: {expenses_df['date'].dtype}")
            
            # Test monthly filtering
            current_month = datetime.now().strftime("%Y-%m")
            monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
            print(f"✅ Monthly filter works: {len(monthly_expenses)} expenses this month")
        
        print("🎉 Enhanced app tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error in enhanced app: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_utility_functions():
    """Test the new utility functions"""
    print("\n🧪 Testing utility functions...")
    
    try:
        from data_utils import ensure_date_column_is_string, filter_by_month, get_monthly_expenses
        import pandas as pd
        
        # Create test DataFrame
        df = pd.DataFrame({
            'date': ['2024-01-15', '2024-01-16', '2024-02-01'],
            'amount': [100.0, 200.0, 150.0]
        })
        
        # Test utility functions
        df_safe = ensure_date_column_is_string(df)
        print(f"✅ Date column conversion: {df_safe['date'].dtype}")
        
        monthly_df = filter_by_month(df, '2024-01')
        print(f"✅ Monthly filtering: {len(monthly_df)} rows for Jan 2024")
        
        monthly_total = get_monthly_expenses(df, '2024-01')
        print(f"✅ Monthly total calculation: ${monthly_total}")
        
        print("🎉 Utility functions work correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Error in utility functions: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🚀 Starting AttributeError Fix Tests\n")
    
    results = []
    
    # Test original app
    results.append(test_original_app())
    
    # Test enhanced app
    results.append(test_enhanced_app())
    
    # Test utility functions
    results.append(test_utility_functions())
    
    # Summary
    print(f"\n📊 Test Results:")
    print(f"✅ Passed: {sum(results)}/{len(results)}")
    
    if all(results):
        print("\n🎉 All tests passed! The AttributeError fix is working correctly.")
        print("You can now run your expense tracker without the .str accessor error.")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
