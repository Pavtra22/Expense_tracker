"""
Integrated Enhanced Expense Tracker
Combines all enhanced features: AI insights, multi-currency, receipt management, PWA support
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import json
import os
import sys

# Import all enhanced modules
from database_optimized import OptimizedExpenseDatabase
from ai_insights import SmartRecommendations, ExpenseAnalyzer, create_streamlit_ai_dashboard
from multi_currency import CurrencyManager, MultiCurrencyExpenseManager, create_streamlit_currency_dashboard
from receipt_manager import ReceiptManager, create_streamlit_receipt_dashboard
from pwa_config import create_streamlit_pwa_integration

# Page configuration for PWA
st.set_page_config(
    page_title="💰 Enhanced Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "Enhanced Expense Tracker v2.0 with AI, Multi-Currency & PWA Support"
    }
)

# Initialize PWA integration
@st.cache_resource
def init_pwa():
    pwa_integration = create_streamlit_pwa_integration()
    return pwa_integration

pwa_integration = init_pwa()

# Initialize all components
@st.cache_resource
def init_components():
    # Database
    db = OptimizedExpenseDatabase()
    
    # AI Components
    recommendations_engine = SmartRecommendations(db)
    analyzer = ExpenseAnalyzer(db)
    
    # Currency Manager
    currency_manager = CurrencyManager()
    multi_currency_manager = MultiCurrencyExpenseManager(db, currency_manager)
    
    # Receipt Manager
    receipt_manager = ReceiptManager(db)
    
    return {
        'db': db,
        'recommendations': recommendations_engine,
        'analyzer': analyzer,
        'currency_manager': currency_manager,
        'multi_currency_manager': multi_currency_manager,
        'receipt_manager': receipt_manager
    }

components = init_components()

# Add PWA features
pwa_integration['add_meta_tags']()
pwa_integration['create_install_button']()
pwa_integration['create_status_indicator']()

def main():
    """Main application function"""
    
    # Custom CSS for enhanced mobile experience
    st.markdown("""
    <style>
        /* Enhanced mobile-first responsive design */
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            text-align: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 1rem;
        }
        
        .feature-card {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            margin: 1rem 0;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .metric-card {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin: 0.5rem 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .ai-insight-card {
            background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            margin: 1rem 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        /* Mobile responsive adjustments */
        @media (max-width: 768px) {
            .main-header {
                font-size: 1.8rem;
            }
            
            .feature-card {
                padding: 1rem;
                margin: 0.5rem 0;
            }
            
            .stSelectbox > div > div {
                font-size: 16px;
            }
            
            .stTextInput > div > div > input {
                font-size: 16px;
            }
            
            .stNumberInput > div > div > input {
                font-size: 16px;
            }
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Custom sidebar styling */
        .css-1d391kg {
            padding-top: 3rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">💰 Enhanced Expense Tracker</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.title("🧭 Navigation")
        
        # Main navigation
        page = st.radio("Choose a page", [
            "🏠 Dashboard",
            "➕ Add Expense", 
            "📋 Expenses",
            "🎯 Budgets",
            "🔄 Recurring",
            "📈 Reports",
            "🤖 AI Insights",
            "💱 Multi-Currency",
            "📄 Receipts",
            "⚙️ Settings"
        ])
        
        # Quick stats in sidebar
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        
        expenses_df = components['db'].get_expenses()
        if not expenses_df.empty:
            total = expenses_df['amount'].sum()
            count = len(expenses_df)
            
            st.metric("Total Expenses", f"${total:,.2f}")
            st.metric("Transactions", count)
            
            # This month
            current_month = datetime.now().strftime("%Y-%m")
            monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
            if not monthly_expenses.empty:
                monthly_total = monthly_expenses['amount'].sum()
                st.metric("This Month", f"${monthly_total:,.2f}")
        
        # AI insights summary
        st.markdown("---")
        st.markdown("### 🤖 AI Insights")
        
        insights_summary = components['recommendations'].get_spending_insights_summary()
        st.metric("Recommendations", insights_summary['recommendations_count'])
        
        if insights_summary['forecast_30_days'] > 0:
            st.metric("30-Day Forecast", f"${insights_summary['forecast_30_days']:,.2f}")
    
    # Main content based on page selection
    if page == "🏠 Dashboard":
        show_enhanced_dashboard()
    elif page == "➕ Add Expense":
        show_enhanced_expense_form()
    elif page == "📋 Expenses":
        show_enhanced_expense_list()
    elif page == "🎯 Budgets":
        show_budget_management()
    elif page == "🔄 Recurring":
        show_recurring_management()
    elif page == "📈 Reports":
        show_enhanced_reports()
    elif page == "🤖 AI Insights":
        show_ai_insights()
    elif page == "💱 Multi-Currency":
        show_currency_management()
    elif page == "📄 Receipts":
        show_receipt_management()
    elif page == "⚙️ Settings":
        show_settings()

def show_enhanced_dashboard():
    """Enhanced dashboard with all features"""
    st.header("🏠 Enhanced Dashboard")
    
    # Get data
    expenses_df = components['db'].get_expenses()
    
    if expenses_df.empty:
        st.info("📝 Welcome to Enhanced Expense Tracker! Add your first expense to see the dashboard.")
        
        # Feature showcase
        st.subheader("🚀 New Features")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="feature-card">
                <h3>🤖 AI Insights</h3>
                <p>Get personalized spending recommendations and anomaly detection</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-card">
                <h3>💱 Multi-Currency</h3>
                <p>Support for 20+ currencies with real-time exchange rates</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="feature-card">
                <h3>📄 Receipt OCR</h3>
                <p>Upload receipt images for automatic expense extraction</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-card">
                <h3>📱 PWA Ready</h3>
                <p>Install as a mobile app with offline functionality</p>
            </div>
            """, unsafe_allow_html=True)
        
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_expenses = expenses_df['amount'].sum()
        st.markdown(f"""
        <div class="metric-card">
            <h3>${total_expenses:,.2f}</h3>
            <p>Total Expenses</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        current_month = datetime.now().strftime("%Y-%m")
        monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]['amount'].sum()
        st.markdown(f"""
        <div class="metric-card">
            <h3>${monthly_expenses:,.2f}</h3>
            <p>This Month</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_transactions = len(expenses_df)
        st.markdown(f"""
        <div class="metric-card">
            <h3>{total_transactions}</h3>
            <p>Transactions</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_expense = expenses_df['amount'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <h3>${avg_expense:.2f}</h3>
            <p>Average</p>
        </div>
        """, unsafe_allow_html=True)
    
    # AI Insights Preview
    st.subheader("🤖 AI Insights Preview")
    
    insights_summary = components['recommendations'].get_spending_insights_summary()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Top Category", insights_summary['top_category'] or "N/A")
        st.metric("Spending Trend", insights_summary['spending_trend'].title())
    
    with col2:
        st.metric("Recommendations", insights_summary['recommendations_count'])
        if insights_summary['forecast_30_days'] > 0:
            st.metric("30-Day Forecast", f"${insights_summary['forecast_30_days']:,.2f}")
    
    # Recent expenses
    st.subheader("📋 Recent Expenses")
    recent_expenses = expenses_df.head(5)
    
    for _, expense in recent_expenses.iterrows():
        with st.container():
            st.markdown(f"""
            <div style="
                background: white;
                border-radius: 10px;
                padding: 1rem;
                margin: 0.5rem 0;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                border-left: 4px solid #2563eb;
            ">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong>{expense['category_name']}</strong>
                        <br>
                        <small style="color: #666;">{expense['date']} - {expense['description'][:30]}...</small>
                    </div>
                    <div style="font-size: 1.2rem; font-weight: bold; color: #e74c3c;">
                        ${expense['amount']:.2f}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

def show_enhanced_expense_form():
    """Enhanced expense form with all features"""
    st.header("➕ Add Enhanced Expense")
    
    with st.form("enhanced_expense_form", clear_on_submit=True):
        # Basic information
        col1, col2 = st.columns(2)
        
        with col1:
            expense_date = st.date_input(
                "📅 Date",
                value=date.today(),
                max_value=date.today(),
                key="enhanced_date"
            )
            
            # Category selection
            categories = components['db'].get_categories()
            category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
            selected_category = st.selectbox(
                "📂 Category",
                options=list(category_options.keys()),
                key="enhanced_category"
            )
        
        with col2:
            amount = st.number_input(
                "💰 Amount",
                min_value=0.01,
                step=0.01,
                format="%.2f",
                key="enhanced_amount"
            )
            
            # Currency selection
            currencies = components['currency_manager'].get_all_currencies()
            currency_codes = [currency.code for currency in currencies]
            selected_currency = st.selectbox(
                "💱 Currency",
                options=currency_codes,
                index=0,  # Default to first currency (USD)
                key="enhanced_currency"
            )
        
        # Description and tags
        description = st.text_area(
            "📝 Description (Optional)",
            height=100,
            placeholder="Enter expense description...",
            key="enhanced_description"
        )
        
        tags_input = st.text_input(
            "🏷️ Tags (comma-separated)",
            placeholder="food, business, urgent",
            key="enhanced_tags"
        )
        
        # Receipt upload
        st.subheader("📄 Receipt Upload (Optional)")
        uploaded_file = st.file_uploader(
            "Choose a receipt image",
            type=['jpg', 'jpeg', 'png', 'tiff', 'bmp', 'webp'],
            help="Upload a clear image of your receipt for automatic processing",
            key="enhanced_receipt"
        )
        
        # Submit button
        submitted = st.form_submit_button(
            "💾 Add Enhanced Expense",
            use_container_width=True,
            type="primary"
        )
        
        if submitted:
            if amount > 0:
                try:
                    category_id = category_options[selected_category]
                    tags = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                    
                    # Add expense
                    expense_id = components['multi_currency_manager'].add_expense_multi_currency(
                        expense_date.strftime("%Y-%m-%d"),
                        category_id,
                        description,
                        amount,
                        selected_currency,
                        tags=tags
                    )
                    
                    if expense_id:
                        # Process receipt if uploaded
                        if uploaded_file:
                            temp_path = f"temp_{uploaded_file.name}"
                            with open(temp_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())
                            
                            receipt_result = components['receipt_manager'].upload_receipt(temp_path, expense_id)
                            
                            if receipt_result['success']:
                                st.success("✅ Expense and receipt added successfully!")
                                
                                # Show extracted data
                                data = receipt_result['extracted_data']
                                if data['merchant_name'] or data['total_amount'] > 0:
                                    st.info(f"📄 Receipt processed: {data['merchant_name']} - ${data['total_amount']:.2f}")
                            else:
                                st.warning("⚠️ Expense added but receipt processing failed")
                            
                            # Clean up temp file
                            os.remove(temp_path)
                        else:
                            st.success("✅ Expense added successfully!")
                        
                        st.rerun()
                    else:
                        st.error("❌ Failed to add expense")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter a valid amount")

def show_enhanced_expense_list():
    """Enhanced expense list with all features"""
    st.header("📋 Enhanced Expense List")
    
    # Advanced filters
    with st.expander("🔍 Advanced Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("From", value=date.today() - timedelta(days=30))
            end_date = st.date_input("To", value=date.today())
            
        with col2:
            # Currency filter
            currencies = components['currency_manager'].get_all_currencies()
            currency_options = ["All"] + [currency.code for currency in currencies]
            selected_currency = st.selectbox("Currency", currency_options)
            
            # Category filter
            categories = components['db'].get_categories()
            category_options = ["All"] + [cat['name'] for cat in categories]
            selected_category = st.selectbox("Category", category_options)
    
    # Get filtered expenses
    if selected_currency != "All":
        expenses_df = components['multi_currency_manager'].get_expenses_in_currency(
            selected_currency, 
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    else:
        expenses_df = components['db'].get_expenses(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    
    if selected_category != "All":
        expenses_df = expenses_df[expenses_df['category_name'] == selected_category]
    
    if expenses_df.empty:
        st.info("No expenses found matching your criteria.")
        return
    
    # Summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Amount", f"${expenses_df['amount'].sum():,.2f}")
    with col2:
        st.metric("Count", len(expenses_df))
    with col3:
        st.metric("Average", f"${expenses_df['amount'].mean():.2f}")
    
    # Enhanced expense display
    st.subheader(f"📄 {len(expenses_df)} Expenses")
    
    for _, expense in expenses_df.iterrows():
        with st.expander(f"{expense['category_name']} - ${expense['amount']:.2f} - {expense['date']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Date:** {expense['date']}")
                st.write(f"**Category:** {expense['category_name']}")
                st.write(f"**Description:** {expense['description']}")
                st.write(f"**Currency:** {expense.get('currency_code', 'USD')}")
                
                if 'tags' in expense and expense['tags']:
                    tags_display = " ".join([f"🏷️ {tag}" for tag in expense['tags']])
                    st.write(f"**Tags:** {tags_display}")
            
            with col2:
                # Check if receipt exists
                receipts = components['receipt_manager'].get_receipts(expense['id'])
                
                if receipts:
                    st.success("📄 Receipt attached")
                    if st.button("View Receipt", key=f"view_{expense['id']}"):
                        # This would open receipt viewer
                        st.info("Receipt viewer would open here")
                else:
                    st.info("No receipt")
                
                if st.button("Edit", key=f"edit_{expense['id']}"):
                    st.info("Edit functionality would open here")

def show_budget_management():
    """Budget management with enhanced features"""
    st.header("🎯 Enhanced Budget Management")
    
    # Budget overview
    budgets = components['db'].get_budgets()
    
    if budgets:
        st.subheader("📊 Current Budgets")
        
        for budget in budgets:
            status = components['db'].get_budget_status(budget.id, budget.period)
            
            # Progress bar
            progress = min(status['percentage'] / 100, 1.0)
            color = "red" if status['is_over_budget'] else "orange" if progress > 0.8 else "green"
            
            st.markdown(f"**{budget.category}** ({budget.period})")
            st.progress(progress)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Budget", f"${budget.amount:.2f}")
            with col2:
                st.metric("Spent", f"${status['spent']:.2f}")
            with col3:
                remaining = status['remaining']
                st.metric("Remaining", f"${remaining:.2f}", delta=f"{status['percentage']:.0f}%")
            
            st.divider()
    
    # Add new budget
    with st.expander("➕ Add New Budget", expanded=False):
        with st.form("budget_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                categories = components['db'].get_categories()
                category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
                selected_category = st.selectbox("Category", list(category_options.keys()))
                
                period = st.selectbox("Period", ["monthly", "weekly", "yearly"])
            
            with col2:
                amount = st.number_input("Budget Amount", min_value=0.01, step=0.01, format="%.2f")
                start_date = st.date_input("Start Date", value=date.today())
            
            if st.form_submit_button("💾 Add Budget", use_container_width=True, type="primary"):
                try:
                    category_id = category_options[selected_category]
                    
                    budget_id = components['db'].add_budget(
                        category_id, amount, period,
                        start_date.strftime('%Y-%m-%d'), None
                    )
                    
                    if budget_id:
                        st.success("✅ Budget added successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to add budget")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

def show_recurring_management():
    """Recurring expenses management"""
    st.header("🔄 Recurring Expenses Management")
    
    # Recurring expenses list
    recurring_expenses = components['db'].get_recurring_expenses()
    
    if recurring_expenses:
        st.subheader("📋 Active Recurring Expenses")
        
        for recurring in recurring_expenses:
            with st.expander(f"{recurring.name} - ${recurring.amount:.2f} ({recurring.frequency})"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Category:** {recurring.category}")
                    st.write(f"**Amount:** ${recurring.amount:.2f}")
                    st.write(f"**Frequency:** {recurring.frequency}")
                    st.write(f"**Next Date:** {recurring.next_date}")
                    st.write(f"**Description:** {recurring.description}")
                
                with col2:
                    if st.button("Process Now", key=f"process_{recurring.id}"):
                        try:
                            created_expenses = components['db'].process_recurring_expenses()
                            if created_expenses:
                                st.success(f"✅ Processed {len(created_expenses)} recurring expenses!")
                                st.rerun()
                            else:
                                st.info("No recurring expenses due")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
    
    # Add new recurring expense
    with st.expander("➕ Add Recurring Expense", expanded=False):
        with st.form("recurring_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Name", placeholder="e.g., Netflix Subscription")
                categories = components['db'].get_categories()
                category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
                selected_category = st.selectbox("Category", list(category_options.keys()))
                
            with col2:
                amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
                frequency = st.selectbox("Frequency", ["daily", "weekly", "monthly", "yearly"])
                next_date = st.date_input("Next Date", value=date.today())
            
            description = st.text_area("Description", placeholder="Optional description")
            
            if st.form_submit_button("💾 Add Recurring Expense", use_container_width=True, type="primary"):
                try:
                    category_id = category_options[selected_category]
                    
                    recurring_id = components['db'].add_recurring_expense(
                        name, category_id, amount, frequency,
                        next_date.strftime('%Y-%m-%d'), description
                    )
                    
                    if recurring_id:
                        st.success("✅ Recurring expense added successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to add recurring expense")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

def show_enhanced_reports():
    """Enhanced reports with all features"""
    st.header("📈 Enhanced Reports & Analytics")
    
    # Report controls
    with st.expander("📊 Report Controls", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("Start Date", value=date.today() - timedelta(days=90))
            end_date = st.date_input("End Date", value=date.today())
            
        with col2:
            report_currency = st.selectbox(
                "Report Currency",
                options=[currency.code for currency in components['currency_manager'].get_all_currencies()],
                index=0
            )
            
            report_type = st.selectbox("Report Type", ["category", "monthly", "weekly", "daily"])
    
    # Generate reports
    if report_currency == "USD":
        expenses_df = components['db'].get_expenses(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    else:
        expenses_df = components['multi_currency_manager'].get_expenses_in_currency(
            report_currency,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    
    if expenses_df.empty:
        st.info("No data available for the selected period.")
        return
    
    # Report tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "💰 Category Analysis", "📈 Trends", "🌍 Currency Breakdown"])
    
    with tab1:
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Amount", f"${expenses_df['amount'].sum():,.2f}")
        with col2:
            st.metric("Transaction Count", len(expenses_df))
        with col3:
            st.metric("Average Amount", f"${expenses_df['amount'].mean():.2f}")
        with col4:
            st.metric("Max Amount", f"${expenses_df['amount'].max():.2f}")
        
        # Top expenses
        st.subheader("🔥 Top 5 Expenses")
        top_expenses = expenses_df.nlargest(5, 'amount')
        
        for _, expense in top_expenses.iterrows():
            st.write(f"**${expense['amount']:.2f}** - {expense['category_name']} ({expense['date']})")
    
    with tab2:
        # Category breakdown
        category_summary = expenses_df.groupby('category_name')['amount'].sum().sort_values(ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                category_summary,
                values='amount',
                names=category_summary.index,
                title="Expenses by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                category_summary,
                title="Category Comparison",
                labels={'index': 'Category', 'value': 'Amount'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Time trends
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        daily_spending = expenses_df.groupby(expenses_df['date'].dt.date)['amount'].sum()
        
        fig = px.line(
            daily_spending,
            title="Daily Spending Trends",
            labels={'index': 'Date', 'value': 'Amount'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        # Currency breakdown
        if 'currency_code' in expenses_df.columns:
            currency_breakdown = components['multi_currency_manager'].get_currency_breakdown()
            
            if not currency_breakdown.empty:
                fig = px.bar(
                    currency_breakdown,
                    x='currency_code',
                    y='total_amount',
                    title="Spending by Currency"
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Multi-currency data not available")

def show_ai_insights():
    """AI insights dashboard"""
    st.header("🤖 AI-Powered Insights")
    
    # Use the AI insights dashboard
    create_streamlit_ai_dashboard()

def show_currency_management():
    """Multi-currency management"""
    st.header("💱 Multi-Currency Management")
    
    # Use the currency dashboard
    create_streamlit_currency_dashboard()

def show_receipt_management():
    """Receipt management"""
    st.header("📄 Receipt Management")
    
    # Use the receipt dashboard
    create_streamlit_receipt_dashboard()

def show_settings():
    """Enhanced settings"""
    st.header("⚙️ Enhanced Settings")
    
    # Database settings
    with st.expander("🗄️ Database Management", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Backup Database", use_container_width=True):
                # This would implement backup functionality
                st.info("Backup functionality would be implemented here")
            
            if st.button("🗑️ Clear Cache", use_container_width=True):
                components['db'].clear_cache()
                st.success("Cache cleared successfully!")
        
        with col2:
            if st.button("📊 Database Stats", use_container_width=True):
                stats = components['db'].get_database_stats()
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Expenses", stats['expense_count'])
                    st.metric("Categories", stats['category_count'])
                with col2:
                    st.metric("Budgets", stats['budget_count'])
                    st.metric("Cache Size", stats['cache_size'])
    
    # Currency settings
    with st.expander("💱 Currency Settings", expanded=False):
        if st.button("🔄 Update Exchange Rates", use_container_width=True):
            with st.spinner("Updating exchange rates..."):
                success = components['currency_manager'].update_exchange_rates()
                if success:
                    st.success("Exchange rates updated successfully!")
                else:
                    st.error("Failed to update exchange rates")
    
    # Receipt settings
    with st.expander("📄 Receipt Settings", expanded=False):
        stats = components['receipt_manager'].get_receipt_stats()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Receipts", stats['total_receipts'])
        with col2:
            st.metric("Matched", stats['matched_receipts'])
        with col3:
            st.metric("Storage Used", f"{stats['total_size_mb']:.2f} MB")
    
    # PWA settings
    with st.expander("📱 PWA Settings", expanded=False):
        st.info("Progressive Web App features are enabled!")
        
        st.markdown("""
        **PWA Features:**
        - ✅ App manifest configured
        - ✅ Service worker active
        - ✅ Offline functionality
        - ✅ Installable on mobile devices
        - ✅ Push notifications ready
        """)

if __name__ == "__main__":
    main()
