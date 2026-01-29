"""
Mobile-Optimized Streamlit Expense Tracker
Features: Responsive design, mobile-first UI, advanced analytics, budget tracking
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, date, timedelta
import calendar
from database_optimized import OptimizedExpenseDatabase
import json
from typing import Dict, List, Optional
import base64
from io import BytesIO

# Page configuration for mobile optimization
st.set_page_config(
    page_title="💰 Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",  # Collapsed for mobile
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "Personal Expense Tracker v2.0"
    }
)

# Initialize database
@st.cache_resource
def init_database():
    return OptimizedExpenseDatabase()

db = init_database()

# Custom CSS for mobile optimization
st.markdown("""
<style>
    /* Mobile-first responsive design */
    .main-header {
        font-size: 2rem;
        font-weight: bold;
        text-align: center;
        color: #2563eb;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .metric-card h3 {
        margin: 0;
        font-size: 1.5rem;
        font-weight: bold;
    }
    
    .metric-card p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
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
            font-size: 1.5rem;
        }
        
        .metric-card h3 {
            font-size: 1.25rem;
        }
        
        .stSelectbox > div > div {
            font-size: 16px; /* Prevents zoom on iOS */
        }
        
        .stTextInput > div > div > input {
            font-size: 16px; /* Prevents zoom on iOS */
        }
        
        .stNumberInput > div > div > input {
            font-size: 16px; /* Prevents zoom on iOS */
        }
    }
    
    /* Hide Streamlit branding for cleaner look */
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
        <a href="#reports" class="mobile-nav-item">
            <span>📈</span>
            <span>Reports</span>
        </a>
        <a href="#settings" class="mobile-nav-item">
            <span>⚙️</span>
            <span>Settings</span>
        </a>
    </div>
    """, unsafe_allow_html=True)

def create_metric_card(title: str, value: str, subtitle: str = "", color: str = "#667eea"):
    """Create a mobile-optimized metric card"""
    st.markdown(f"""
    <div class="metric-card" style="background: linear-gradient(135deg, {color} 0%, {color}80 100%);">
        <h3>{value}</h3>
        <p>{title}</p>
        {f'<small>{subtitle}</small>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)

def show_mobile_dashboard():
    """Mobile-optimized dashboard"""
    st.markdown('<h1 class="main-header">💰 Expense Dashboard</h1>', unsafe_allow_html=True)
    
    # Get data
    expenses_df = db.get_expenses()
    
    if expenses_df.empty:
        st.info("📝 No expenses recorded yet. Add your first expense to see the dashboard!")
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
    
    # Recent expenses
    st.subheader("📋 Recent Expenses")
    recent_expenses = expenses_df.head(5)
    
    for _, expense in recent_expenses.iterrows():
        with st.container():
            st.markdown(f"""
            <div class="expense-card">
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
    """Show budget alerts and status"""
    budgets = db.get_budgets()
    
    if not budgets:
        return
    
    current_month = datetime.now().strftime('%Y-%m')
    alerts_shown = 0
    
    for budget in budgets:
        if budget.period == 'monthly':
            status = db.get_budget_status(budget.id, 'monthly')
            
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
    
    if alerts_shown == 0:
        st.markdown("""
        <div class="budget-success">
            ✅ All budgets are on track!
        </div>
        """, unsafe_allow_html=True)

def show_mobile_expense_form():
    """Mobile-optimized expense form"""
    st.markdown('<h1 class="main-header">➕ Add Expense</h1>', unsafe_allow_html=True)
    
    with st.form("expense_form", clear_on_submit=True):
        # Date and amount in one row for mobile
        col1, col2 = st.columns(2)
        
        with col1:
            expense_date = st.date_input(
                "📅 Date",
                value=date.today(),
                max_value=date.today(),
                key="expense_date"
            )
        
        with col2:
            amount = st.number_input(
                "💰 Amount ($)",
                min_value=0.01,
                step=0.01,
                format="%.2f",
                key="expense_amount"
            )
        
        # Category selection with icons
        categories = db.get_categories()
        category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
        
        selected_category = st.selectbox(
            "📂 Category",
            options=list(category_options.keys()),
            key="expense_category"
        )
        
        # Description
        description = st.text_area(
            "📝 Description (Optional)",
            height=100,
            placeholder="Enter expense description...",
            key="expense_description"
        )
        
        # Tags
        tags_input = st.text_input(
            "🏷️ Tags (comma-separated)",
            placeholder="food, business, urgent",
            key="expense_tags"
        )
        
        # Submit button
        submitted = st.form_submit_button(
            "💾 Add Expense",
            use_container_width=True,
            type="primary"
        )
        
        if submitted:
            if amount > 0:
                try:
                    category_id = category_options[selected_category]
                    tags = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                    
                    expense_id = db.add_expense(
                        expense_date.strftime("%Y-%m-%d"),
                        category_id,
                        description,
                        amount,
                        tags=tags
                    )
                    
                    if expense_id:
                        st.success("✅ Expense added successfully!")
                        # Auto-redirect to dashboard after 2 seconds
                        st.markdown("""
                        <script>
                        setTimeout(function() {
                            window.location.hash = '#dashboard';
                        }, 2000);
                        </script>
                        """, unsafe_allow_html=True)
                    else:
                        st.error("❌ Failed to add expense")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter a valid amount")

def show_mobile_budget_manager():
    """Mobile-optimized budget management"""
    st.markdown('<h1 class="main-header">🎯 Budget Manager</h1>', unsafe_allow_html=True)
    
    # Budget overview
    budgets = db.get_budgets()
    
    if budgets:
        st.subheader("📊 Current Budgets")
        
        for budget in budgets:
            status = db.get_budget_status(budget.id, budget.period)
            
            # Progress bar
            progress = min(status['percentage'] / 100, 1.0)
            color = "red" if status['is_over_budget'] else "orange" if progress > 0.8 else "green"
            
            st.markdown(f"**{budget.category}** ({budget.period})")
            st.progress(progress)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Budget", f"${budget.amount:.0f}")
            with col2:
                st.metric("Spent", f"${status['spent']:.0f}")
            with col3:
                remaining = status['remaining']
                st.metric("Remaining", f"${remaining:.0f}", delta=f"{status['percentage']:.0f}%")
            
            st.divider()
    
    # Add new budget
    st.subheader("➕ Add New Budget")
    
    with st.form("budget_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            categories = db.get_categories()
            category_options = {f"{cat['icon']} {cat['name']}": cat['id'] for cat in categories}
            selected_category = st.selectbox("Category", list(category_options.keys()))
        
        with col2:
            period = st.selectbox("Period", ["monthly", "weekly", "yearly"])
        
        amount = st.number_input("Budget Amount ($)", min_value=0.01, step=0.01, format="%.2f")
        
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

def show_mobile_reports():
    """Mobile-optimized reports and analytics"""
    st.markdown('<h1 class="main-header">📈 Reports</h1>', unsafe_allow_html=True)
    
    # Report tabs
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "💰 Spending", "🎯 Budgets"])
    
    with tab1:
        show_overview_reports()
    
    with tab2:
        show_spending_analysis()
    
    with tab3:
        show_budget_analysis()

def show_overview_reports():
    """Show overview reports with mobile-optimized charts"""
    expenses_df = db.get_expenses()
    
    if expenses_df.empty:
        st.info("No data available for reports.")
        return
    
    # Category breakdown - mobile-friendly pie chart
    category_summary = db.get_summary_by_category()
    
    if not category_summary.empty:
        fig = px.pie(
            category_summary, 
            values='total_amount', 
            names='category_name',
            title="Expenses by Category",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(
            textposition='inside', 
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Amount: $%{value}<br>Percentage: %{percent}<extra></extra>'
        )
        fig.update_layout(
            font=dict(size=14),
            height=400,
            showlegend=True,
            legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Monthly trends - mobile-friendly line chart
    monthly_summary = db.get_monthly_summary()
    
    if not monthly_summary.empty:
        fig = px.line(
            monthly_summary, 
            x='month_str', 
            y='total_amount',
            title="Monthly Spending Trends",
            markers=True,
            line_shape='spline'
        )
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Amount ($)",
            height=400,
            font=dict(size=14)
        )
        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )
        st.plotly_chart(fig, use_container_width=True)

def show_spending_analysis():
    """Show detailed spending analysis"""
    expenses_df = db.get_expenses()
    
    if expenses_df.empty:
        st.info("No data available for analysis.")
        return
    
    # Spending patterns
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily spending pattern
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        expenses_df['day_of_week'] = expenses_df['date'].dt.day_name()
        
        daily_pattern = expenses_df.groupby('day_of_week')['amount'].mean().reset_index()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_pattern['day_of_week'] = pd.Categorical(daily_pattern['day_of_week'], categories=day_order, ordered=True)
        daily_pattern = daily_pattern.sort_values('day_of_week')
        
        fig = px.bar(
            daily_pattern, 
            x='day_of_week', 
            y='amount',
            title="Average Spending by Day",
            color='amount',
            color_continuous_scale='Blues'
        )
        fig.update_layout(height=300, font=dict(size=12))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Amount distribution
        fig = px.histogram(
            expenses_df, 
            x='amount', 
            nbins=15,
            title="Expense Amount Distribution",
            color_discrete_sequence=['#667eea']
        )
        fig.update_layout(height=300, font=dict(size=12))
        st.plotly_chart(fig, use_container_width=True)
    
    # Top expenses
    st.subheader("🔥 Top Expenses This Month")
    current_month = datetime.now().strftime("%Y-%m")
    monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
    
    if not monthly_expenses.empty:
        top_expenses = monthly_expenses.nlargest(5, 'amount')
        
        for _, expense in top_expenses.iterrows():
            with st.container():
                st.markdown(f"""
                <div class="expense-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{expense['category_name']}</strong>
                            <br>
                            <small style="color: #666;">{expense['date']} - {expense['description']}</small>
                        </div>
                        <div style="font-size: 1.2rem; font-weight: bold; color: #e74c3c;">
                            ${expense['amount']:.2f}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No expenses this month yet.")

def show_budget_analysis():
    """Show budget analysis and insights"""
    budgets = db.get_budgets()
    
    if not budgets:
        st.info("No budgets set up yet. Create your first budget to see analysis.")
        return
    
    # Budget performance chart
    budget_data = []
    for budget in budgets:
        status = db.get_budget_status(budget.id, budget.period)
        budget_data.append({
            'category': budget.category,
            'budget': budget.amount,
            'spent': status['spent'],
            'percentage': status['percentage']
        })
    
    budget_df = pd.DataFrame(budget_data)
    
    fig = px.bar(
        budget_df,
        x='category',
        y=['budget', 'spent'],
        title="Budget vs Actual Spending",
        barmode='group',
        color_discrete_map={'budget': '#2ecc71', 'spent': '#e74c3c'}
    )
    fig.update_layout(height=400, font=dict(size=12))
    st.plotly_chart(fig, use_container_width=True)
    
    # Budget insights
    st.subheader("💡 Budget Insights")
    
    over_budget = budget_df[budget_df['spent'] > budget_df['budget']]
    if not over_budget.empty:
        st.warning(f"⚠️ {len(over_budget)} categories are over budget")
        for _, row in over_budget.iterrows():
            overage = row['spent'] - row['budget']
            st.write(f"• {row['category']}: ${overage:.2f} over budget")
    
    on_track = budget_df[(budget_df['percentage'] <= 80) & (budget_df['spent'] <= budget_df['budget'])]
    if not on_track.empty:
        st.success(f"✅ {len(on_track)} categories are on track")
        for _, row in on_track.iterrows():
            remaining = row['budget'] - row['spent']
            st.write(f"• {row['category']}: ${remaining:.2f} remaining ({100-row['percentage']:.0f}% left)")

def show_mobile_expense_list():
    """Mobile-optimized expense list with search and filters"""
    st.markdown('<h1 class="main-header">📋 Expenses</h1>', unsafe_allow_html=True)
    
    # Search and filters
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search_term = st.text_input("🔍 Search expenses", placeholder="Search by description or category...")
    
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Date range filter
    col1, col2 = st.columns(2)
    
    with col1:
        start_date = st.date_input("From", value=date.today() - timedelta(days=30))
    
    with col2:
        end_date = st.date_input("To", value=date.today())
    
    # Category filter
    categories = db.get_categories()
    category_options = ["All"] + [f"{cat['icon']} {cat['name']}" for cat in categories]
    selected_category = st.selectbox("Category", category_options)
    
    # Get filtered expenses
    if search_term:
        expenses_df = db.get_expenses_search(search_term)
    else:
        expenses_df = db.get_expenses(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
    
    if selected_category != "All":
        category_name = selected_category.split(' ', 1)[1]
        expenses_df = expenses_df[expenses_df['category_name'] == category_name]
    
    if expenses_df.empty:
        st.info("No expenses found matching your criteria.")
        return
    
    # Summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total", f"${expenses_df['amount'].sum():.0f}")
    with col2:
        st.metric("Count", len(expenses_df))
    with col3:
        st.metric("Average", f"${expenses_df['amount'].mean():.0f}")
    
    # Expense list
    st.subheader(f"📄 {len(expenses_df)} Expenses")
    
    for _, expense in expenses_df.iterrows():
        with st.container():
            # Create expandable expense card
            with st.expander(f"{expense['category_icon']} {expense['category_name']} - ${expense['amount']:.2f}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Date:** {expense['date']}")
                    st.write(f"**Description:** {expense['description']}")
                    if expense['tags']:
                        tags_display = " ".join([f"🏷️ {tag}" for tag in expense['tags']])
                        st.write(f"**Tags:** {tags_display}")
                
                with col2:
                    if st.button("✏️", key=f"edit_{expense['id']}", help="Edit expense"):
                        st.session_state.edit_expense_id = expense['id']
                    
                    if st.button("🗑️", key=f"delete_{expense['id']}", help="Delete expense"):
                        if db.delete_expense(expense['id']):
                            st.success("Expense deleted!")
                            st.rerun()

def main():
    """Main application function"""
    # Initialize session state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'dashboard'
    
    # Mobile navigation
    create_mobile_navigation()
    
    # Sidebar for desktop users
    with st.sidebar:
        st.title("💰 Expense Tracker")
        
        # Navigation
        page = st.radio("Navigate", [
            "📊 Dashboard",
            "➕ Add Expense", 
            "📋 Expenses",
            "🎯 Budgets",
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
        budgets = db.get_budgets()
        
        if budgets:
            alerts = 0
            for budget in budgets:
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
    
    # Main content based on page selection
    if page == "📊 Dashboard":
        show_mobile_dashboard()
    elif page == "➕ Add Expense":
        show_mobile_expense_form()
    elif page == "📋 Expenses":
        show_mobile_expense_list()
    elif page == "🎯 Budgets":
        show_mobile_budget_manager()
    elif page == "📈 Reports":
        show_mobile_reports()

if __name__ == "__main__":
    main()
