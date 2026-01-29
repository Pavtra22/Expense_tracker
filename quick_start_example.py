"""
Quick Start Example - Enhanced Expense Tracker
Demonstrates how to use all the enhanced features
"""

import streamlit as st
from datetime import datetime, date, timedelta
import pandas as pd

# Import enhanced modules
try:
    from database_optimized import OptimizedExpenseDatabase
    from ai_insights import SmartRecommendations, ExpenseAnalyzer
    from budget_manager import SmartBudgetManager
    from interactive_visualizations import InteractiveVisualizations
    ENHANCED_MODE = True
    print("✅ Enhanced mode enabled")
except ImportError as e:
    print(f"⚠️ Enhanced mode disabled: {e}")
    ENHANCED_MODE = False

def main():
    """Quick start example showing all features"""
    
    st.set_page_config(
        page_title="Enhanced Expense Tracker - Quick Start",
        page_icon="🚀",
        layout="wide"
    )
    
    st.title("🚀 Enhanced Expense Tracker - Quick Start Example")
    
    st.markdown("""
    This example demonstrates all the enhanced features of your expense tracker:
    - 🤖 AI-powered insights and recommendations
    - 📱 Mobile-optimized responsive interface
    - 🎯 Smart budget management with alerts
    - 📊 Interactive visualizations with Plotly
    """)
    
    # Initialize components
    if ENHANCED_MODE:
        db = OptimizedExpenseDatabase()
        recommendations_engine = SmartRecommendations(db)
        analyzer = ExpenseAnalyzer(db)
        budget_manager = SmartBudgetManager(db)
        viz_engine = InteractiveVisualizations(db)
        
        st.success("✅ All enhanced components loaded successfully!")
    else:
        st.warning("⚠️ Enhanced mode not available. Using basic functionality.")
        return
    
    # Example 1: Add Sample Data
    st.header("📝 Example 1: Adding Sample Expenses")
    
    if st.button("Add Sample Expenses"):
        sample_expenses = [
            ("2024-01-15", "Food & Dining", "Lunch at restaurant", 25.50),
            ("2024-01-15", "Transportation", "Uber ride", 12.75),
            ("2024-01-16", "Shopping", "New shirt", 45.00),
            ("2024-01-16", "Food & Dining", "Groceries", 85.30),
            ("2024-01-17", "Entertainment", "Movie tickets", 32.00),
            ("2024-01-17", "Transportation", "Gas", 35.20),
            ("2024-01-18", "Food & Dining", "Coffee", 4.50),
            ("2024-01-18", "Healthcare", "Pharmacy", 28.75),
        ]
        
        for date_str, category, description, amount in sample_expenses:
            # Get category ID
            categories = db.get_categories()
            category_id = next((cat['id'] for cat in categories if cat['name'] == category), 1)
            
            db.add_expense(date_str, category_id, description, amount)
        
        st.success(f"✅ Added {len(sample_expenses)} sample expenses!")
        st.rerun()
    
    # Example 2: AI Insights
    st.header("🤖 Example 2: AI-Powered Insights")
    
    expenses_df = db.get_expenses()
    if not expenses_df.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Spending Summary")
            insights_summary = recommendations_engine.get_spending_insights_summary()
            
            st.metric("Total Expenses", f"${insights_summary['total_expenses']:,.2f}")
            st.metric("Daily Average", f"${insights_summary['average_daily']:.2f}")
            st.metric("Top Category", insights_summary['top_category'] or "N/A")
            st.metric("Spending Trend", insights_summary['spending_trend'].title())
        
        with col2:
            st.subheader("💡 Smart Recommendations")
            recommendations = recommendations_engine.get_personalized_recommendations()
            
            if recommendations:
                for i, rec in enumerate(recommendations[:3]):
                    with st.expander(f"{rec['title']} ({rec['priority'].title()})"):
                        st.write(rec['description'])
                        if rec.get('actions'):
                            st.write("**Actions:**")
                            for action in rec['actions']:
                                st.write(f"• {action}")
            else:
                st.info("Add more expenses to get personalized recommendations!")
    else:
        st.info("Add some expenses first to see AI insights!")
    
    # Example 3: Budget Management
    st.header("🎯 Example 3: Smart Budget Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Create Budgets")
        
        if st.button("Create Sample Budgets"):
            categories = db.get_categories()
            
            # Create budgets for top categories
            food_category = next((cat for cat in categories if "Food" in cat['name']), None)
            transport_category = next((cat for cat in categories if "Transport" in cat['name']), None)
            
            if food_category:
                db.add_budget(food_category['id'], 300.0, "monthly", "2024-01-01")
                st.success(f"✅ Created ${300} monthly budget for {food_category['name']}")
            
            if transport_category:
                db.add_budget(transport_category['id'], 150.0, "monthly", "2024-01-01")
                st.success(f"✅ Created ${150} monthly budget for {transport_category['name']}")
            
            st.rerun()
    
    with col2:
        st.subheader("🚨 Budget Alerts")
        budgets = db.get_budgets()
        
        if budgets:
            alerts = budget_manager.get_budget_alerts()
            
            if alerts:
                for alert in alerts[:2]:  # Show top 2 alerts
                    if alert.alert_level.value == 'critical':
                        st.error(f"🚨 {alert.title}")
                    elif alert.alert_level.value == 'warning':
                        st.warning(f"⚠️ {alert.title}")
                    else:
                        st.info(f"📊 {alert.title}")
                    
                    st.write(alert.message)
            else:
                st.success("✅ All budgets are on track!")
        else:
            st.info("Create some budgets to see alerts!")
    
    # Example 4: Interactive Visualizations
    st.header("📊 Example 4: Interactive Visualizations")
    
    if not expenses_df.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Category Breakdown")
            category_chart = viz_engine.create_category_breakdown_pie(expenses_df)
            st.plotly_chart(category_chart, use_container_width=True)
        
        with col2:
            st.subheader("📅 Monthly Trends")
            trends_chart = viz_engine.create_monthly_trends_chart(expenses_df)
            st.plotly_chart(trends_chart, use_container_width=True)
        
        # Full-width charts
        st.subheader("🚀 Spending Velocity")
        velocity_chart = viz_engine.create_spending_velocity_chart(expenses_df)
        st.plotly_chart(velocity_chart, use_container_width=True)
        
        st.subheader("📊 Daily Spending Pattern")
        daily_chart = viz_engine.create_daily_spending_pattern(expenses_df)
        st.plotly_chart(daily_chart, use_container_width=True)
    else:
        st.info("Add some expenses to see visualizations!")
    
    # Example 5: Advanced Features
    st.header("🔮 Example 5: Advanced Features")
    
    tab1, tab2, tab3 = st.tabs(["📈 Forecasting", "🎯 Budget Progress", "📅 Calendar View"])
    
    with tab1:
        if not expenses_df.empty:
            st.subheader("🔮 Spending Forecast")
            forecast_chart = viz_engine.create_forecasting_chart(expenses_df, days_ahead=30)
            st.plotly_chart(forecast_chart, use_container_width=True)
        else:
            st.info("Add expenses to see forecasting!")
    
    with tab2:
        budgets = db.get_budgets()
        if budgets:
            st.subheader("🎯 Budget Progress Gauges")
            budgets_data = []
            for budget in budgets:
                status = db.get_budget_status(budget.id, budget.period)
                budgets_data.append({
                    'category': budget.category,
                    'percentage': status['percentage']
                })
            
            if budgets_data:
                progress_chart = viz_engine.create_budget_progress_chart(budgets_data)
                st.plotly_chart(progress_chart, use_container_width=True)
        else:
            st.info("Create budgets to see progress gauges!")
    
    with tab3:
        if not expenses_df.empty:
            st.subheader("📅 Calendar Heatmap")
            heatmap_chart = viz_engine.create_heatmap_calendar(expenses_df)
            st.plotly_chart(heatmap_chart, use_container_width=True)
        else:
            st.info("Add expenses to see calendar heatmap!")
    
    # Example 6: Mobile Optimization Demo
    st.header("📱 Example 6: Mobile Optimization")
    
    st.markdown("""
    ### Mobile-First Features:
    
    ✅ **Responsive Design**: Automatically adapts to mobile screens  
    ✅ **Touch-Friendly**: Large buttons and touch targets  
    ✅ **Mobile Navigation**: Bottom navigation for easy thumb access  
    ✅ **Optimized Charts**: Charts resize for mobile viewing  
    ✅ **Progressive Web App**: Installable on mobile devices  
    
    ### Try on Mobile:
    1. Open this app on your mobile device
    2. Notice how the interface adapts
    3. Charts automatically resize
    4. Navigation is touch-friendly
    5. Install as PWA for app-like experience
    """)
    
    # Mobile metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📱 Mobile Ready", "100%", "Responsive")
    
    with col2:
        st.metric("⚡ Performance", "Fast", "Optimized")
    
    with col3:
        st.metric("🎯 Features", "All", "Enhanced")
    
    # Example 7: Integration Examples
    st.header("🔧 Example 7: Integration Examples")
    
    st.markdown("""
    ### How to Integrate with Your Existing Apps:
    
    #### Streamlit Integration:
    ```python
    # Add to your existing Streamlit app
    from ai_insights import create_streamlit_ai_dashboard
    from budget_manager import create_streamlit_budget_dashboard
    from interactive_visualizations import create_streamlit_visualization_dashboard
    
    if page == "AI Insights":
        create_streamlit_ai_dashboard()
    elif page == "Budgets":
        create_streamlit_budget_dashboard()
    elif page == "Charts":
        create_streamlit_visualization_dashboard()
    ```
    
    #### Tkinter Integration:
    ```python
    # Add to your existing Tkinter app
    from ai_insights import create_tkinter_ai_dashboard
    
    def show_ai_insights(self):
        AIInsightsWindow = create_tkinter_ai_dashboard()
        self.ai_window = AIInsightsWindow(self.root, self.db)
    ```
    """)
    
    # Performance Stats
    st.header("📊 Performance & Statistics")
    
    if ENHANCED_MODE:
        stats = db.get_database_stats()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("💾 Expenses", stats.get('expense_count', 0))
        
        with col2:
            st.metric("📂 Categories", stats.get('category_count', 0))
        
        with col3:
            st.metric("🎯 Budgets", stats.get('budget_count', 0))
        
        with col4:
            st.metric("⚡ Cache Size", stats.get('cache_size', 0))
    
    # Final Tips
    st.header("💡 Tips & Best Practices")
    
    st.markdown("""
    ### 🚀 Getting the Most Out of Your Enhanced Tracker:
    
    1. **📱 Mobile First**: Use on mobile for best experience
    2. **🤖 AI Insights**: Check regularly for personalized recommendations
    3. **🎯 Budget Alerts**: Set up budgets for better financial control
    4. **📊 Visualizations**: Use charts to understand spending patterns
    5. **🔄 Regular Updates**: Add expenses regularly for better insights
    
    ### 🔧 Customization:
    
    - **Categories**: Add custom categories for your needs
    - **Tags**: Use tags to organize expenses
    - **Currencies**: Support for multiple currencies
    - **Themes**: Customize colors and styling
    
    ### 📈 Advanced Usage:
    
    - **API Integration**: Connect with bank accounts (future feature)
    - **Multi-User**: Share with family members (future feature)
    - **Export**: Export data for external analysis
    - **Backup**: Regular database backups
    """)
    
    st.success("🎉 You're all set! Your Enhanced Expense Tracker is ready to use!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    **Enhanced Expense Tracker v2.0** | 
    🤖 AI-Powered | 📱 Mobile-Optimized | 🎯 Smart Budgets | 📊 Interactive Charts
    
    Ready to transform your expense tracking experience! 🚀
    """)

if __name__ == "__main__":
    main()
