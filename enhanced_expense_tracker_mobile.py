"""
Enhanced Mobile-Optimized Expense Tracker with AI Insights
Features: Mobile-first responsive design, AI-powered insights, budget alerts, interactive visualizations
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, date, timedelta
import calendar
import json
from typing import Dict, List, Optional
import base64
from io import BytesIO

# Import enhanced modules
try:
    from database_optimized import OptimizedExpenseDatabase
    from ai_insights import SmartRecommendations, ExpenseAnalyzer
    ENHANCED_MODE = True
except ImportError:
    from database import ExpenseDatabase as OptimizedExpenseDatabase
    ENHANCED_MODE = False

# Page configuration for mobile optimization
st.set_page_config(
    page_title="💰 Enhanced Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "Enhanced Expense Tracker v2.0 with AI & Mobile Support"
    }
)

# Initialize database
@st.cache_resource
def init_database():
    return OptimizedExpenseDatabase()

db = init_database()

# Initialize AI components if available
@st.cache_resource
def init_ai_components():
    if ENHANCED_MODE:
        return SmartRecommendations(db), ExpenseAnalyzer(db)
    return None, None

recommendations_engine, analyzer = init_ai_components()

# Enhanced Mobile-First CSS
st.markdown("""
<style>
    /* Mobile-first responsive design */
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
    
    .budget-alert {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .budget-success {
        background: linear-gradient(135deg, #00b894 0%, #00a085 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
    }
    
    .expense-card {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #2563eb;
    }
    
    .category-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 500;
        margin: 0.25rem;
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
    
    /* Mobile navigation */
    .mobile-nav {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        border-top: 1px solid #e0e0e0;
        padding: 0.5rem;
        z-index: 1000;
        display: flex;
        justify-content: space-around;
        align-items: center;
    }
    
    .mobile-nav-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 0.5rem;
        text-decoration: none;
        color: #666;
        font-size: 0.75rem;
    }
    
    .mobile-nav-item.active {
        color: #2563eb;
    }
    
    .mobile-nav-item i {
        font-size: 1.25rem;
        margin-bottom: 0.25rem;
    }
    
    /* Chart containers for mobile */
    .mobile-chart {
        height: 300px;
        overflow: hidden;
    }
    
    /* Loading animations */
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #f3f3f3;
        border-top: 3px solid #3498db;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
</style>
""", unsafe_allow_html=True)

def create_mobile_navigation():
    """Create mobile-friendly bottom navigation"""
    st.markdown("""
    <div class="mobile-nav">
        <a href="#dashboard" class="mobile-nav-item active">
            <span>📊</span>
            <span>Dashboard</span>
        </a>
        <a href="#expenses" class="mobile-nav-item">
            <span>💰</span>
            <span>Expenses</span>
        </a>
        <a href="#budgets" class="mobile-nav-item">
            <span>🎯</span>
            <span>Budgets</span>
        </a>
        <a href="#ai-insights" class="mobile-nav-item">
            <span>🤖</span>
            <span>AI Insights</span>
        </a>
        <a href="#reports" class="mobile-nav-item">
            <span>📈</span>
            <span>Reports</span>
        </a>
    </div>
    """, unsafe_allow_html=True)

def create_metric_card(title: str, value: str, subtitle: str = "", color: str = "#4facfe"):
    """Create a mobile-optimized metric card"""
    st.markdown(f"""
    <div class="metric-card" style="background: linear-gradient(135deg, {color} 0%, {color}80 100%);">
        <h3 style="margin: 0; font-size: 1.5rem; font-weight: bold;">{value}</h3>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">{title}</p>
        {f'<small>{subtitle}</small>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)

def show_enhanced_dashboard():
    """Enhanced dashboard with AI insights and mobile optimization"""
    st.markdown('<h1 class="main-header">💰 Enhanced Dashboard</h1>', unsafe_allow_html=True)
    
    # Get data
    expenses_df = db.get_expenses()
    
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
                <h3>📱 Mobile Optimized</h3>
                <p>Responsive design that works perfectly on all devices</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="feature-card">
                <h3>🎯 Smart Budgets</h3>
                <p>Intelligent budget tracking with alerts and goal management</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div class="feature-card">
                <h3>📊 Interactive Charts</h3>
                <p>Beautiful visualizations with Plotly for better insights</p>
            </div>
            """, unsafe_allow_html=True)
        
        return
    
    # Key metrics in mobile-friendly grid
    col1, col2 = st.columns(2)
    
    with col1:
        total_expenses = expenses_df['amount'].sum()
        create_metric_card("Total Expenses", f"${total_expenses:,.0f}", "All time", "#667eea")
    
    with col2:
        current_month = datetime.now().strftime("%Y-%m")
        monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]['amount'].sum()
        create_metric_card("This Month", f"${monthly_expenses:,.0f}", "Current month", "#764ba2")
    
    col3, col4 = st.columns(2)
    
    with col3:
        total_transactions = len(expenses_df)
        create_metric_card("Transactions", str(total_transactions), "Total count", "#f093fb")
    
    with col4:
        avg_expense = expenses_df['amount'].mean()
        create_metric_card("Average", f"${avg_expense:.0f}", "Per expense", "#4facfe")
    
    # Budget alerts
    show_budget_alerts()
    
    # AI Insights Preview
    if ENHANCED_MODE and recommendations_engine:
        show_ai_insights_preview()
    
    # Recent expenses
    st.subheader("📋 Recent Expenses")
    recent_expenses = expenses_df.head(5)
    
    for _, expense in recent_expenses.iterrows():
        with st.container():
            category_name = expense.get('category_name', expense.get('category', 'Unknown'))
            description = expense.get('description', '')[:30] + '...' if len(expense.get('description', '')) > 30 else expense.get('description', '')
            
            st.markdown(f"""
            <div class="expense-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong>{category_name}</strong>
                        <br>
                        <small style="color: #666;">{expense['date']} - {description}</small>
                    </div>
                    <div style="font-size: 1.2rem; font-weight: bold; color: #e74c3c;">
                        ${expense['amount']:.2f}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("➕ Add Expense", use_container_width=True, type="primary"):
            st.session_state.current_page = "add_expense"
            st.rerun()
    
    with col2:
        if st.button("📊 View Reports", use_container_width=True):
            st.session_state.current_page = "reports"
            st.rerun()

def show_budget_alerts():
    """Show budget alerts and status with enhanced visualization"""
    if hasattr(db, 'get_budgets'):
        budgets = db.get_budgets()
    else:
        # Fallback for basic database
        budgets = []
    
    if not budgets:
        return
    
    current_month = datetime.now().strftime('%Y-%m')
    alerts_shown = 0
    
    for budget in budgets:
        if hasattr(budget, 'period') and budget.period == 'monthly':
            if hasattr(db, 'get_budget_status'):
                status = db.get_budget_status(budget.id, 'monthly')
            else:
                continue
            
            if status['is_over_budget']:
                st.markdown(f"""
                <div class="budget-alert">
                    🚨 <strong>Budget Alert!</strong><br>
                    {budget.category} is over budget by ${abs(status['remaining']):.2f}
                </div>
                """, unsafe_allow_html=True)
                alerts_shown += 1
            elif status['percentage'] > 80:
                st.markdown(f"""
                <div class="budget-alert" style="background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);">
                    ⚠️ <strong>Budget Warning!</strong><br>
                    {budget.category} is {status['percentage']:.0f}% used
                </div>
                """, unsafe_allow_html=True)
                alerts_shown += 1
    
    if alerts_shown == 0 and budgets:
        st.markdown("""
        <div class="budget-success">
            ✅ All budgets are on track!
        </div>
        """, unsafe_allow_html=True)

def show_ai_insights_preview():
    """Show AI insights preview on dashboard"""
    if not ENHANCED_MODE or not recommendations_engine:
        return
    
    st.subheader("🤖 AI Insights Preview")
    
    try:
        insights_summary = recommendations_engine.get_spending_insights_summary()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Top Category", insights_summary.get('top_category', 'N/A'))
            st.metric("Spending Trend", insights_summary.get('spending_trend', 'stable').title())
        
        with col2:
            st.metric("Recommendations", insights_summary.get('recommendations_count', 0))
            if insights_summary.get('forecast_30_days', 0) > 0:
                st.metric("30-Day Forecast", f"${insights_summary['forecast_30_days']:,.2f}")
        
        # Show top recommendation
        recommendations = recommendations_engine.get_personalized_recommendations()
        if recommendations:
            top_rec = recommendations[0]
            st.markdown(f"""
            <div class="ai-insight-card">
                <h4>💡 {top_rec['title']}</h4>
                <p>{top_rec['description']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.warning(f"AI insights temporarily unavailable: {str(e)}")

def show_enhanced_expense_form():
    """Enhanced expense form with mobile optimization"""
    st.markdown('<h1 class="main-header">➕ Add Expense</h1>', unsafe_allow_html=True)
    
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
            
            # Category selection with icons
            categories = db.get_categories()
            if hasattr(categories[0], 'keys') and 'icon' in categories[0]:
                category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
            else:
                category_options = {cat['name']: cat.get('id', cat['name']) for cat in categories}
            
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
            
            # Currency selection (if available)
            if hasattr(db, 'get_currencies'):
                currencies = db.get_currencies()
                currency_options = [currency.code for currency in currencies]
                selected_currency = st.selectbox(
                    "💱 Currency",
                    options=currency_options,
                    index=0,
                    key="enhanced_currency"
                )
            else:
                selected_currency = 'USD'
        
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
                    
                    # Add expense with enhanced features if available
                    if hasattr(db, 'add_expense') and 'currency_code' in db.add_expense.__code__.co_varnames:
                        expense_id = db.add_expense(
                            expense_date.strftime("%Y-%m-%d"),
                            category_id,
                            description,
                            amount,
                            currency_code=selected_currency,
                            tags=tags
                        )
                    else:
                        expense_id = db.add_expense(
                            expense_date.strftime("%Y-%m-%d"),
                            category_id if isinstance(category_id, str) else selected_category.split(' ', 1)[1] if ' ' in selected_category else selected_category,
                            description,
                            amount
                        )
                    
                    if expense_id:
                        st.success("✅ Expense added successfully!")
                        
                        # Show AI insights if available
                        if ENHANCED_MODE and recommendations_engine:
                            st.info("🤖 Check AI Insights for personalized recommendations!")
                        
                        st.rerun()
                    else:
                        st.error("❌ Failed to add expense")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter a valid amount")

def show_enhanced_expense_list():
    """Enhanced expense list with mobile optimization and advanced filtering"""
    st.markdown('<h1 class="main-header">📋 Enhanced Expenses</h1>', unsafe_allow_html=True)
    
    # Advanced filters
    with st.expander("🔍 Advanced Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("From", value=date.today() - timedelta(days=30))
            end_date = st.date_input("To", value=date.today())
            
        with col2:
            # Category filter
            categories = db.get_categories()
            category_options = ["All"] + [cat['name'] for cat in categories]
            selected_category = st.selectbox("Category", category_options)
            
            # Amount range filter
            amount_range = st.slider(
                "Amount Range ($)",
                min_value=0.0,
                max_value=10000.0,
                value=(0.0, 10000.0),
                step=10.0
            )
    
    # Search functionality
    search_term = st.text_input("🔍 Search expenses", placeholder="Search by description or category...")
    
    # Get filtered expenses
    if search_term:
        if hasattr(db, 'get_expenses_search'):
            expenses_df = db.get_expenses_search(search_term)
        else:
            expenses_df = db.get_expenses()
            expenses_df = expenses_df[
                expenses_df['description'].str.contains(search_term, case=False, na=False) |
                expenses_df.get('category_name', expenses_df.get('category', '')).str.contains(search_term, case=False, na=False)
            ]
    else:
        expenses_df = db.get_expenses(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    
    if selected_category != "All":
        category_name = selected_category
        expenses_df = expenses_df[expenses_df.get('category_name', expenses_df.get('category', '')) == category_name]
    
    # Apply amount filter
    expenses_df = expenses_df[
        (expenses_df['amount'] >= amount_range[0]) & 
        (expenses_df['amount'] <= amount_range[1])
    ]
    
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
        with st.expander(f"{expense.get('category_name', expense.get('category', 'Unknown'))} - ${expense['amount']:.2f} - {expense['date']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Date:** {expense['date']}")
                st.write(f"**Category:** {expense.get('category_name', expense.get('category', 'Unknown'))}")
                st.write(f"**Description:** {expense.get('description', 'No description')}")
                
                if 'currency_code' in expense:
                    st.write(f"**Currency:** {expense['currency_code']}")
                
                if 'tags' in expense and expense['tags']:
                    if isinstance(expense['tags'], str):
                        tags = json.loads(expense['tags']) if expense['tags'] else []
                    else:
                        tags = expense['tags']
                    tags_display = " ".join([f"🏷️ {tag}" for tag in tags])
                    st.write(f"**Tags:** {tags_display}")
            
            with col2:
                if st.button("✏️ Edit", key=f"edit_{expense['id']}"):
                    st.session_state.edit_expense_id = expense['id']
                
                if st.button("🗑️ Delete", key=f"delete_{expense['id']}"):
                    if db.delete_expense(expense['id']):
                        st.success("Expense deleted!")
                        st.rerun()

def show_enhanced_budget_manager():
    """Enhanced budget management with mobile optimization"""
    st.markdown('<h1 class="main-header">🎯 Enhanced Budget Manager</h1>', unsafe_allow_html=True)
    
    # Check if budget functionality is available
    if not hasattr(db, 'get_budgets'):
        st.info("Budget management is available in the enhanced version. Upgrade to access this feature!")
        return
    
    # Budget overview
    budgets = db.get_budgets()
    
    if budgets:
        st.subheader("📊 Current Budgets")
        
        for budget in budgets:
            status = db.get_budget_status(budget.id, budget.period)
            
            # Progress bar with enhanced visualization
            progress = min(status['percentage'] / 100, 1.0)
            color = "red" if status['is_over_budget'] else "orange" if progress > 0.8 else "green"
            
            st.markdown(f"**{budget.category}** ({budget.period})")
            
            # Enhanced progress bar
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = status['percentage'],
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': f"{budget.category} Budget"},
                delta = {'reference': 100},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': color},
                    'steps': [
                        {'range': [0, 80], 'color': "lightgray"},
                        {'range': [80, 100], 'color': "orange"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 100
                    }
                }
            ))
            fig.update_layout(height=200)
            st.plotly_chart(fig, use_container_width=True)
            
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
    st.subheader("➕ Add New Budget")
    
    with st.form("budget_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            categories = db.get_categories()
            category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories if 'icon' in cat}
            if not category_options:
                category_options = {cat['name']: cat['id'] for cat in categories}
            
            selected_category = st.selectbox("Category", list(category_options.keys()))
            
            period = st.selectbox("Period", ["monthly", "weekly", "yearly"])
        
        with col2:
            amount = st.number_input("Budget Amount", min_value=0.01, step=0.01, format="%.2f")
            start_date = st.date_input("Start Date", value=date.today())
        
        end_date = st.date_input("End Date (Optional)", value=None)
        
        if st.form_submit_button("💾 Add Budget", use_container_width=True, type="primary"):
            try:
                category_id = category_options[selected_category]
                end_date_str = end_date.strftime('%Y-%m-%d') if end_date else None
                
                budget_id = db.add_budget(
                    category_id, amount, period,
                    start_date.strftime('%Y-%m-%d'), end_date_str
                )
                
                if budget_id:
                    st.success("✅ Budget added successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to add budget")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

def show_ai_insights():
    """AI insights dashboard with enhanced features"""
    st.markdown('<h1 class="main-header">🤖 AI-Powered Insights</h1>', unsafe_allow_html=True)
    
    if not ENHANCED_MODE or not recommendations_engine:
        st.info("🤖 AI Insights are available in the enhanced version. Upgrade to access this feature!")
        
        # Show basic insights
        expenses_df = db.get_expenses()
        if not expenses_df.empty:
            st.subheader("📊 Basic Spending Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Category breakdown
                if hasattr(db, 'get_summary_by_category'):
                    category_summary = db.get_summary_by_category()
                else:
                    category_summary = expenses_df.groupby(expenses_df.get('category_name', expenses_df.get('category', 'category')))['amount'].sum().reset_index()
                    category_summary.columns = ['category_name', 'total_amount']
                
                if not category_summary.empty:
                    fig = px.pie(
                        category_summary,
                        values='total_amount',
                        names='category_name',
                        title="Expenses by Category"
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Monthly trends
                expenses_df['date'] = pd.to_datetime(expenses_df['date'])
                monthly_spending = expenses_df.groupby(expenses_df['date'].dt.to_period('M'))['amount'].sum().reset_index()
                monthly_spending['month_str'] = monthly_spending['date'].astype(str)
                
                fig = px.line(
                    monthly_spending,
                    x='month_str',
                    y='amount',
                    title="Monthly Spending Trends",
                    markers=True
                )
                st.plotly_chart(fig, use_container_width=True)
        
        return
    
    # Enhanced AI insights
    try:
        # Get insights summary
        summary = recommendations_engine.get_spending_insights_summary()
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Expenses", f"${summary['total_expenses']:,.2f}")
        
        with col2:
            st.metric("Daily Average", f"${summary['average_daily']:,.2f}")
        
        with col3:
            st.metric("Top Category", summary['top_category'] or "N/A")
        
        with col4:
            st.metric("Spending Trend", summary['spending_trend'].title())
        
        # Forecast
        if summary['forecast_30_days'] > 0:
            st.subheader("📊 30-Day Forecast")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Forecasted Spending", f"${summary['forecast_30_days']:,.2f}")
            
            with col2:
                confidence_percent = summary['confidence'] * 100
                st.metric("Confidence", f"{confidence_percent:.1f}%")
        
        # Recommendations
        st.subheader("💡 Smart Recommendations")
        
        recommendations = recommendations_engine.get_personalized_recommendations()
        
        if recommendations:
            for i, rec in enumerate(recommendations[:5]):  # Show top 5
                priority_color = {'high': '#ff6b6b', 'medium': '#f39c12', 'low': '#2ecc71'}.get(rec['priority'], '#3498db')
                
                with st.expander(f"{rec['title']} ({rec['priority'].title()} Priority)"):
                    st.write(rec['description'])
                    
                    if rec.get('actions'):
                        st.write("**Suggested Actions:**")
                        for action in rec['actions']:
                            st.write(f"• {action}")
                    
                    if rec.get('confidence'):
                        st.progress(rec['confidence'])
                        st.caption(f"Confidence: {rec['confidence']*100:.1f}%")
        else:
            st.info("Add more expense data to get personalized recommendations!")
        
        # Spending patterns
        st.subheader("📈 Spending Pattern Analysis")
        
        insights = analyzer.analyze_spending_patterns()
        
        if insights:
            for insight in insights[:3]:  # Show top 3 insights
                severity_emoji = {'high': '🚨', 'medium': '⚠️', 'low': '💡'}.get(insight.severity, '📊')
                
                st.info(f"{severity_emoji} **{insight.title}**\n\n{insight.description}")
                
                if insight.action_items:
                    with st.expander("Action Items"):
                        for item in insight.action_items:
                            st.write(f"• {item}")
        else:
            st.info("No significant patterns detected. Keep tracking your expenses!")
    
    except Exception as e:
        st.error(f"Error loading AI insights: {str(e)}")

def show_enhanced_reports():
    """Enhanced reports with interactive visualizations"""
    st.markdown('<h1 class="main-header">📈 Enhanced Reports</h1>', unsafe_allow_html=True)
    
    # Report controls
    with st.expander("📊 Report Controls", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("Start Date", value=date.today() - timedelta(days=90))
            end_date = st.date_input("End Date", value=date.today())
            
        with col2:
            report_type = st.selectbox("Report Type", ["category", "monthly", "weekly", "daily"])
    
    # Get data
    expenses_df = db.get_expenses(
        start_date.strftime('%Y-%m-%d'),
        end_date.strftime('%Y-%m-%d')
    )
    
    if expenses_df.empty:
        st.info("No data available for the selected period.")
        return
    
    # Report tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "💰 Category Analysis", "📈 Trends", "🎯 Insights"])
    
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
            category_name = expense.get('category_name', expense.get('category', 'Unknown'))
            st.write(f"**${expense['amount']:.2f}** - {category_name} ({expense['date']})")
    
    with tab2:
        # Category breakdown
        if hasattr(db, 'get_summary_by_category'):
            category_summary = db.get_summary_by_category(
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )
        else:
            category_summary = expenses_df.groupby(expenses_df.get('category_name', expenses_df.get('category', 'category')))['amount'].sum().reset_index()
            category_summary.columns = ['category_name', 'total_amount']
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                category_summary,
                values='total_amount',
                names='category_name',
                title="Expenses by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                category_summary,
                x='category_name',
                y='total_amount',
                title="Category Comparison"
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
        
        # Weekly pattern
        expenses_df['day_of_week'] = expenses_df['date'].dt.day_name()
        weekly_pattern = expenses_df.groupby('day_of_week')['amount'].mean().reset_index()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekly_pattern['day_of_week'] = pd.Categorical(weekly_pattern['day_of_week'], categories=day_order, ordered=True)
        weekly_pattern = weekly_pattern.sort_values('day_of_week')
        
        fig = px.bar(
            weekly_pattern,
            x='day_of_week',
            y='amount',
            title="Average Spending by Day of Week"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        # AI Insights
        if ENHANCED_MODE and analyzer:
            try:
                insights = analyzer.analyze_spending_patterns()
                
                if insights:
                    st.subheader("🤖 AI-Generated Insights")
                    
                    for insight in insights[:5]:
                        severity_emoji = {'high': '🚨', 'medium': '⚠️', 'low': '💡'}.get(insight.severity, '📊')
                        
                        st.markdown(f"""
                        <div class="ai-insight-card">
                            <h4>{severity_emoji} {insight.title}</h4>
                            <p>{insight.description}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if insight.action_items:
                            with st.expander("Action Items"):
                                for item in insight.action_items:
                                    st.write(f"• {item}")
                else:
                    st.info("No insights available. Add more data to get personalized insights!")
            
            except Exception as e:
                st.warning(f"AI insights temporarily unavailable: {str(e)}")
        else:
            st.info("AI insights are available in the enhanced version!")

def main():
    """Main application function"""
    # Initialize session state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'dashboard'
    
    # Mobile navigation
    create_mobile_navigation()
    
    # Sidebar for desktop users
    with st.sidebar:
        st.title("💰 Enhanced Tracker")
        
        # Navigation
        page = st.radio("Navigate", [
            "📊 Dashboard",
            "➕ Add Expense", 
            "📋 Expenses",
            "🎯 Budgets",
            "🤖 AI Insights",
            "📈 Reports"
        ])
        
        # Quick stats
        st.markdown("---")
        st.markdown("### Quick Stats")
        
        expenses_df = db.get_expenses()
        if not expenses_df.empty:
            total = expenses_df['amount'].sum()
            count = len(expenses_df)
            
            st.metric("Total Expenses", f"${total:,.0f}")
            st.metric("Total Transactions", count)
            
            # This month
            current_month = datetime.now().strftime("%Y-%m")
            monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
            if not monthly_expenses.empty:
                monthly_total = monthly_expenses['amount'].sum()
                st.metric("This Month", f"${monthly_total:,.0f}")
        
        # Budget alerts
        st.markdown("---")
        st.markdown("### Budget Alerts")
        
        if hasattr(db, 'get_budgets'):
            budgets = db.get_budgets()
            
            if budgets:
                alerts = 0
                for budget in budgets:
                    if hasattr(db, 'get_budget_status'):
                        status = db.get_budget_status(budget.id, budget.period)
                        if status['is_over_budget']:
                            alerts += 1
                            st.error(f"🚨 {budget.category} over budget")
                        elif status['percentage'] > 80:
                            st.warning(f"⚠️ {budget.category} {status['percentage']:.0f}% used")
                
                if alerts == 0:
                    st.success("✅ All budgets on track")
            else:
                st.info("No budgets set")
        else:
            st.info("Budget features in enhanced version")
    
    # Main content based on page selection
    if page == "📊 Dashboard":
        show_enhanced_dashboard()
    elif page == "➕ Add Expense":
        show_enhanced_expense_form()
    elif page == "📋 Expenses":
        show_enhanced_expense_list()
    elif page == "🎯 Budgets":
        show_enhanced_budget_manager()
    elif page == "🤖 AI Insights":
        show_ai_insights()
    elif page == "📈 Reports":
        show_enhanced_reports()

if __name__ == "__main__":
    main()
