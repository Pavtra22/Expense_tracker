"""
Enhanced Expense Tracker Application Launcher
Integrates all features: AI insights, mobile interface, budget alerts, interactive visualizations
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add current directory to path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import all enhanced modules
try:
    from database_optimized import OptimizedExpenseDatabase
    from ai_insights import SmartRecommendations, ExpenseAnalyzer
    from budget_manager import SmartBudgetManager
    from interactive_visualizations import InteractiveVisualizations
    ENHANCED_MODE = True
    print("✅ Enhanced mode enabled - all features available")
except ImportError as e:
    print(f"⚠️ Enhanced mode disabled - some features unavailable: {e}")
    ENHANCED_MODE = False

# Fallback imports
try:
    from database import ExpenseDatabase as OptimizedExpenseDatabase
except ImportError:
    print("❌ No database module found")

# Page configuration
st.set_page_config(
    page_title="💰 Enhanced Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/expense-tracker',
        'Report a bug': 'https://github.com/your-repo/expense-tracker/issues',
        'About': "Enhanced Expense Tracker v2.0 with AI, Mobile & Budget Features"
    }
)

# Initialize components
@st.cache_resource
def init_components():
    """Initialize all application components"""
    try:
        # Database
        db = OptimizedExpenseDatabase()
        
        # Enhanced components
        components = {'db': db}
        
        if ENHANCED_MODE:
            components.update({
                'recommendations': SmartRecommendations(db),
                'analyzer': ExpenseAnalyzer(db),
                'budget_manager': SmartBudgetManager(db),
                'visualizations': InteractiveVisualizations(db)
            })
        
        return components
    except Exception as e:
        st.error(f"Error initializing components: {e}")
        return None

# Enhanced CSS with mobile optimization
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
    
    /* Status indicators */
    .status-enabled {
        color: #00b894;
        font-weight: bold;
    }
    
    .status-disabled {
        color: #e74c3c;
        font-weight: bold;
    }
    
    .status-warning {
        color: #f39c12;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def show_system_status():
    """Show system status and feature availability"""
    st.subheader("🔧 System Status")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Enhanced Features:**")
        st.write(f"🤖 AI Insights: <span class='status-enabled'>Enabled</span>", unsafe_allow_html=True)
        st.write(f"📱 Mobile Interface: <span class='status-enabled'>Enabled</span>", unsafe_allow_html=True)
        st.write(f"🎯 Budget Management: <span class='status-enabled'>Enabled</span>", unsafe_allow_html=True)
        st.write(f"📊 Interactive Charts: <span class='status-enabled'>Enabled</span>", unsafe_allow_html=True)
    
    with col2:
        st.write("**Database:**")
        try:
            db = OptimizedExpenseDatabase()
            stats = db.get_database_stats() if hasattr(db, 'get_database_stats') else {}
            st.write(f"📊 Expenses: {stats.get('expense_count', 'N/A')}")
            st.write(f"📂 Categories: {stats.get('category_count', 'N/A')}")
            st.write(f"🎯 Budgets: {stats.get('budget_count', 'N/A')}")
            st.write(f"💾 Cache Size: {stats.get('cache_size', 'N/A')}")
        except Exception as e:
            st.write(f"❌ Database Error: {str(e)}")

def show_enhanced_dashboard():
    """Show enhanced dashboard with all features"""
    components = init_components()
    if not components:
        st.error("Failed to initialize components")
        return
    
    st.markdown('<h1 class="main-header">💰 Enhanced Expense Dashboard</h1>', unsafe_allow_html=True)
    
    # Get data
    expenses_df = components['db'].get_expenses()
    
    if expenses_df.empty:
        st.info("📝 Welcome to Enhanced Expense Tracker! Add your first expense to see the dashboard.")
        
        # Feature showcase
        st.subheader("🚀 Available Features")
        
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
    
    # Budget alerts
    if ENHANCED_MODE and 'budget_manager' in components:
        show_budget_alerts_enhanced(components['budget_manager'])
    
    # AI Insights Preview
    if ENHANCED_MODE and 'recommendations' in components:
        show_ai_insights_preview(components['recommendations'])
    
    # Recent expenses
    st.subheader("📋 Recent Expenses")
    recent_expenses = expenses_df.head(5)
    
    for _, expense in recent_expenses.iterrows():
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

def show_budget_alerts_enhanced(budget_manager):
    """Show enhanced budget alerts"""
    try:
        alerts = budget_manager.get_budget_alerts()
        
        if alerts:
            st.subheader("🚨 Budget Alerts")
            
            for alert in alerts[:3]:  # Show top 3 alerts
                if alert.alert_level.value == 'critical':
                    st.markdown(f"""
                    <div class="budget-alert">
                        <h4>🚨 {alert.title}</h4>
                        <p>{alert.message}</p>
                    </div>
                    """, unsafe_allow_html=True)
                elif alert.alert_level.value == 'warning':
                    st.markdown(f"""
                    <div class="budget-alert" style="background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);">
                        <h4>⚠️ {alert.title}</h4>
                        <p>{alert.message}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                if alert.recommendations:
                    with st.expander("Recommendations"):
                        for rec in alert.recommendations:
                            st.write(f"• {rec}")
        else:
            st.markdown("""
            <div class="budget-success">
                ✅ All budgets are on track!
            </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.warning(f"Budget alerts temporarily unavailable: {str(e)}")

def show_ai_insights_preview(recommendations_engine):
    """Show AI insights preview"""
    try:
        st.subheader("🤖 AI Insights Preview")
        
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
    """Show enhanced expense form"""
    components = init_components()
    if not components:
        st.error("Failed to initialize components")
        return
    
    st.markdown('<h1 class="main-header">➕ Add Enhanced Expense</h1>', unsafe_allow_html=True)
    
    with st.form("enhanced_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            expense_date = st.date_input(
                "📅 Date",
                value=date.today(),
                max_value=date.today(),
                key="enhanced_date"
            )
            
            # Category selection with icons
            categories = components['db'].get_categories()
            if categories and hasattr(categories[0], 'keys') and 'icon' in categories[0]:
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
            if hasattr(components['db'], 'get_currencies'):
                currencies = components['db'].get_currencies()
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
                    if hasattr(components['db'], 'add_expense') and 'currency_code' in components['db'].add_expense.__code__.co_varnames:
                        expense_id = components['db'].add_expense(
                            expense_date.strftime("%Y-%m-%d"),
                            category_id,
                            description,
                            amount,
                            currency_code=selected_currency,
                            tags=tags
                        )
                    else:
                        expense_id = components['db'].add_expense(
                            expense_date.strftime("%Y-%m-%d"),
                            category_id if isinstance(category_id, str) else selected_category.split(' ', 1)[1] if ' ' in selected_category else selected_category,
                            description,
                            amount
                        )
                    
                    if expense_id:
                        st.success("✅ Expense added successfully!")
                        
                        # Show AI insights if available
                        if ENHANCED_MODE and 'recommendations' in components:
                            st.info("🤖 Check AI Insights for personalized recommendations!")
                        
                        st.rerun()
                    else:
                        st.error("❌ Failed to add expense")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter a valid amount")

def show_ai_insights_page():
    """Show full AI insights page"""
    components = init_components()
    if not components or not ENHANCED_MODE:
        st.info("🤖 AI Insights are available in the enhanced version. Upgrade to access this feature!")
        return
    
    if 'recommendations' not in components:
        st.error("AI components not available")
        return
    
    st.markdown('<h1 class="main-header">🤖 AI-Powered Insights</h1>', unsafe_allow_html=True)
    
    try:
        # Import and use the AI insights dashboard
        from ai_insights import create_streamlit_ai_dashboard
        create_streamlit_ai_dashboard()
    except Exception as e:
        st.error(f"Error loading AI insights: {str(e)}")

def show_budget_management_page():
    """Show budget management page"""
    components = init_components()
    if not components or not ENHANCED_MODE:
        st.info("🎯 Budget Management is available in the enhanced version. Upgrade to access this feature!")
        return
    
    if 'budget_manager' not in components:
        st.error("Budget components not available")
        return
    
    st.markdown('<h1 class="main-header">🎯 Enhanced Budget Management</h1>', unsafe_allow_html=True)
    
    try:
        # Import and use the budget dashboard
        from budget_manager import create_streamlit_budget_dashboard
        create_streamlit_budget_dashboard()
    except Exception as e:
        st.error(f"Error loading budget management: {str(e)}")

def show_visualizations_page():
    """Show visualizations page"""
    components = init_components()
    if not components or not ENHANCED_MODE:
        st.info("📊 Interactive Visualizations are available in the enhanced version. Upgrade to access this feature!")
        return
    
    if 'visualizations' not in components:
        st.error("Visualization components not available")
        return
    
    st.markdown('<h1 class="main-header">📊 Interactive Visualizations</h1>', unsafe_allow_html=True)
    
    try:
        # Import and use the visualization dashboard
        from interactive_visualizations import create_streamlit_visualization_dashboard
        create_streamlit_visualization_dashboard()
    except Exception as e:
        st.error(f"Error loading visualizations: {str(e)}")

def show_enhanced_expense_list():
    """Show enhanced expense list"""
    components = init_components()
    if not components:
        st.error("Failed to initialize components")
        return
    
    st.markdown('<h1 class="main-header">📋 Enhanced Expenses</h1>', unsafe_allow_html=True)
    
    # Advanced filters
    with st.expander("🔍 Advanced Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input("From", value=date.today() - timedelta(days=30))
            end_date = st.date_input("To", value=date.today())
            
        with col2:
            # Category filter
            categories = components['db'].get_categories()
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
        if hasattr(components['db'], 'get_expenses_search'):
            expenses_df = components['db'].get_expenses_search(search_term)
        else:
            expenses_df = components['db'].get_expenses()
            expenses_df = expenses_df[
                expenses_df['description'].str.contains(search_term, case=False, na=False) |
                expenses_df.get('category_name', expenses_df.get('category', '')).str.contains(search_term, case=False, na=False)
            ]
    else:
        expenses_df = components['db'].get_expenses(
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
                        import json
                        tags = json.loads(expense['tags']) if expense['tags'] else []
                    else:
                        tags = expense['tags']
                    tags_display = " ".join([f"🏷️ {tag}" for tag in tags])
                    st.write(f"**Tags:** {tags_display}")
            
            with col2:
                if st.button("✏️ Edit", key=f"edit_{expense['id']}"):
                    st.session_state.edit_expense_id = expense['id']
                
                if st.button("🗑️ Delete", key=f"delete_{expense['id']}"):
                    if components['db'].delete_expense(expense['id']):
                        st.success("Expense deleted!")
                        st.rerun()

def main():
    """Main application function"""
    # Initialize session state
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'dashboard'
    
    # Sidebar navigation
    with st.sidebar:
        st.title("💰 Enhanced Tracker")
        
        # System status
        show_system_status()
        
        st.markdown("---")
        
        # Navigation
        page = st.radio("Navigate", [
            "📊 Dashboard",
            "➕ Add Expense", 
            "📋 Expenses",
            "🎯 Budgets",
            "🤖 AI Insights",
            "📈 Visualizations"
        ])
        
        # Quick stats
        st.markdown("---")
        st.markdown("### Quick Stats")
        
        components = init_components()
        if components:
            expenses_df = components['db'].get_expenses()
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
    
    # Main content based on page selection
    if page == "📊 Dashboard":
        show_enhanced_dashboard()
    elif page == "➕ Add Expense":
        show_enhanced_expense_form()
    elif page == "📋 Expenses":
        show_enhanced_expense_list()
    elif page == "🎯 Budgets":
        show_budget_management_page()
    elif page == "🤖 AI Insights":
        show_ai_insights_page()
    elif page == "📈 Visualizations":
        show_visualizations_page()

if __name__ == "__main__":
    # Import required modules
    from datetime import datetime, date, timedelta
    main()
