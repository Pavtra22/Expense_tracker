import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import calendar
from database import ExpenseDatabase

# Page configuration
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
@st.cache_resource
def init_database():
    return ExpenseDatabase()

db = init_database()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .expense-form {
        background-color: #f8f9fa;
        padding: 2rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">💰 Personal Expense Tracker</h1>', unsafe_allow_html=True)
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "📊 Dashboard", 
        "➕ Add Expense", 
        "📋 Expense List", 
        "📈 Reports & Analytics"
    ])
    
    if page == "📊 Dashboard":
        show_dashboard()
    elif page == "➕ Add Expense":
        show_add_expense()
    elif page == "📋 Expense List":
        show_expense_list()
    elif page == "📈 Reports & Analytics":
        show_reports()
    
    # Sidebar info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Quick Stats")
    show_sidebar_stats()

def show_dashboard():
    """Main dashboard with overview metrics and charts"""
    st.header("📊 Expense Dashboard")
    
    # Get data
    expenses_df = db.get_expenses()
    
    if expenses_df.empty:
        st.info("No expenses recorded yet. Add your first expense to see the dashboard!")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_expenses = expenses_df['amount'].sum()
        st.metric("Total Expenses", f"${total_expenses:,.2f}")
    
    with col2:
        current_month = datetime.now().strftime("%Y-%m")
        # Ensure date column is string type before using .str accessor
        expenses_df['date'] = expenses_df['date'].astype(str)
        monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]['amount'].sum()
        st.metric("This Month", f"${monthly_expenses:,.2f}")
    
    with col3:
        total_transactions = len(expenses_df)
        st.metric("Total Transactions", total_transactions)
    
    with col4:
        avg_expense = expenses_df['amount'].mean()
        st.metric("Average Expense", f"${avg_expense:.2f}")
    
    st.markdown("---")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        # Category breakdown
        st.subheader("📊 Expenses by Category")
        category_summary = db.get_summary_by_category()
        
        if not category_summary.empty:
            fig = px.pie(category_summary, values='total_amount', names='category',
                        title="Expense Distribution by Category",
                        color_discrete_sequence=px.colors.qualitative.Set3)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data available")
    
    with col2:
        # Monthly trends
        st.subheader("📈 Monthly Trends")
        monthly_summary = db.get_monthly_summary()
        
        if not monthly_summary.empty:
            fig = px.line(monthly_summary, x='month_str', y='amount',
                         title="Monthly Expense Trends",
                         markers=True, line_shape='spline')
            fig.update_layout(xaxis_title="Month", yaxis_title="Amount ($)")
            fig.update_traces(line=dict(width=3), marker=dict(size=8))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No monthly data available")
    
    # Recent expenses
    st.subheader("📋 Recent Expenses")
    recent_expenses = expenses_df.head(10)[['date', 'category', 'description', 'amount']]
    st.dataframe(recent_expenses, use_container_width=True)

def show_add_expense():
    """Add new expense form"""
    st.header("➕ Add New Expense")
    
    # Form
    with st.container():
        st.markdown('<div class="expense-form">', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Date input
            expense_date = st.date_input(
                "Date",
                value=date.today(),
                max_value=date.today()
            )
            
            # Category selection
            categories = db.get_categories()
            category_names = [cat['name'] for cat in categories]
            category = st.selectbox("Category", category_names)
            
        with col2:
            # Amount input
            amount = st.number_input(
                "Amount ($)",
                min_value=0.01,
                step=0.01,
                format="%.2f"
            )
            
            # Description
            description = st.text_area("Description (Optional)", height=100)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Submit button
        if st.button("💾 Add Expense", type="primary", use_container_width=True):
            if amount > 0:
                try:
                    expense_id = db.add_expense(
                        expense_date.strftime("%Y-%m-%d"),
                        category,
                        description,
                        amount
                    )
                    
                    if expense_id:
                        st.success("✅ Expense added successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to add expense")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("⚠️ Please enter a valid amount")

def show_expense_list():
    """Display and manage expense list"""
    st.header("📋 Expense List")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Date range filter
        date_range = st.date_input(
            "Date Range",
            value=(date.today() - timedelta(days=30), date.today()),
            max_value=date.today()
        )
    
    with col2:
        # Category filter
        categories = db.get_categories()
        category_names = [cat['name'] for cat in categories]
        selected_category = st.selectbox("Filter by Category", ["All"] + category_names)
    
    with col3:
        # Amount range filter
        amount_range = st.slider(
            "Amount Range ($)",
            min_value=0.0,
            max_value=10000.0,
            value=(0.0, 10000.0),
            step=10.0
        )
    
    # Get filtered expenses
    start_date = date_range[0].strftime("%Y-%m-%d") if len(date_range) > 0 else None
    end_date = date_range[1].strftime("%Y-%m-%d") if len(date_range) > 1 else None
    
    expenses_df = db.get_expenses(start_date, end_date)
    
    if not expenses_df.empty:
        # Apply category filter
        if selected_category != "All":
            expenses_df = expenses_df[expenses_df['category'] == selected_category]
        
        # Apply amount filter
        expenses_df = expenses_df[
            (expenses_df['amount'] >= amount_range[0]) & 
            (expenses_df['amount'] <= amount_range[1])
        ]
        
        # Display expenses
        st.subheader(f"Found {len(expenses_df)} expenses")
        
        # Summary for filtered data
        if not expenses_df.empty:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Amount", f"${expenses_df['amount'].sum():,.2f}")
            with col2:
                st.metric("Average Amount", f"${expenses_df['amount'].mean():.2f}")
            with col3:
                st.metric("Count", len(expenses_df))
        
        # Display table
        display_df = expenses_df[['date', 'category', 'description', 'amount']].copy()
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:.2f}")
        
        st.dataframe(
            display_df,
            use_container_width=True,
            column_config={
                "date": "Date",
                "category": "Category",
                "description": "Description",
                "amount": "Amount"
            }
        )
        
        # Export option
        if st.button("📥 Export to CSV"):
            csv = expenses_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"expenses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    else:
        st.info("No expenses found for the selected criteria.")

def show_reports():
    """Advanced reports and analytics"""
    st.header("📈 Reports & Analytics")
    
    # Get data
    expenses_df = db.get_expenses()
    
    if expenses_df.empty:
        st.info("No expense data available for reports.")
        return
    
    # Report tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Category Analysis", "📈 Time Analysis", "💰 Spending Patterns", "🎯 Insights"])
    
    with tab1:
        st.subheader("Category Analysis")
        
        category_summary = db.get_summary_by_category()
        
        if not category_summary.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Bar chart
                fig = px.bar(category_summary, x='category', y='total_amount',
                           title="Total Amount by Category",
                           color='total_amount',
                           color_continuous_scale='Blues')
                fig.update_layout(xaxis_title="Category", yaxis_title="Amount ($)")
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Transaction count
                fig = px.bar(category_summary, x='category', y='transaction_count',
                           title="Number of Transactions by Category",
                           color='transaction_count',
                           color_continuous_scale='Greens')
                fig.update_layout(xaxis_title="Category", yaxis_title="Number of Transactions")
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
            
            # Category table
            st.subheader("Category Summary Table")
            category_summary['total_amount'] = category_summary['total_amount'].apply(lambda x: f"${x:.2f}")
            st.dataframe(category_summary, use_container_width=True)
    
    with tab2:
        st.subheader("Time Analysis")
        
        # Convert date column to datetime
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        
        # Weekly analysis
        expenses_df['week'] = expenses_df['date'].dt.to_period('W')
        weekly_summary = expenses_df.groupby('week')['amount'].sum().reset_index()
        weekly_summary['week_str'] = weekly_summary['week'].astype(str)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(weekly_summary, x='week_str', y='amount',
                         title="Weekly Expense Trends",
                         markers=True)
            fig.update_layout(xaxis_title="Week", yaxis_title="Amount ($)")
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Daily spending pattern
            expenses_df['day_of_week'] = expenses_df['date'].dt.day_name()
            daily_pattern = expenses_df.groupby('day_of_week')['amount'].mean().reset_index()
            
            # Reorder days
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            daily_pattern['day_of_week'] = pd.Categorical(daily_pattern['day_of_week'], categories=day_order, ordered=True)
            daily_pattern = daily_pattern.sort_values('day_of_week')
            
            fig = px.bar(daily_pattern, x='day_of_week', y='amount',
                        title="Average Spending by Day of Week")
            fig.update_layout(xaxis_title="Day of Week", yaxis_title="Average Amount ($)")
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Spending Patterns")
        
        # Amount distribution
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.histogram(expenses_df, x='amount', nbins=20,
                             title="Distribution of Expense Amounts",
                             labels={'amount': 'Amount ($)', 'count': 'Frequency'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Top categories by total amount
            top_categories = expenses_df.groupby('category')['amount'].sum().nlargest(5)
            fig = px.pie(values=top_categories.values, names=top_categories.index,
                        title="Top 5 Categories by Total Amount")
            st.plotly_chart(fig, use_container_width=True)
        
        # Spending velocity (amount over time)
        expenses_df_sorted = expenses_df.sort_values('date')
        expenses_df_sorted['cumulative_amount'] = expenses_df_sorted['amount'].cumsum()
        
        fig = px.line(expenses_df_sorted, x='date', y='cumulative_amount',
                     title="Cumulative Spending Over Time")
        fig.update_layout(xaxis_title="Date", yaxis_title="Cumulative Amount ($)")
        st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.subheader("Insights & Recommendations")
        
        # Calculate insights
        total_amount = expenses_df['amount'].sum()
        avg_daily = expenses_df.groupby('date')['amount'].sum().mean()
        most_expensive_category = expenses_df.groupby('category')['amount'].sum().idxmax()
        most_expensive_amount = expenses_df.groupby('category')['amount'].sum().max()
        
        # Current month analysis
        current_month = datetime.now().strftime("%Y-%m")
        # Ensure date column is string type before using .str accessor
        expenses_df['date'] = expenses_df['date'].astype(str)
        monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
        monthly_total = monthly_expenses['amount'].sum() if not monthly_expenses.empty else 0
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Key Statistics")
            st.metric("Total Expenses", f"${total_amount:,.2f}")
            st.metric("Average Daily Spending", f"${avg_daily:.2f}")
            st.metric("Most Expensive Category", f"{most_expensive_category} (${most_expensive_amount:.2f})")
            st.metric("This Month Total", f"${monthly_total:,.2f}")
        
        with col2:
            st.markdown("### 💡 Insights")
            
            # Spending trend analysis
            if len(expenses_df) >= 2:
                recent_avg = expenses_df.tail(10)['amount'].mean()
                older_avg = expenses_df.head(10)['amount'].mean()
                
                if recent_avg > older_avg * 1.1:
                    st.warning("⚠️ Your recent spending is higher than earlier periods. Consider reviewing your expenses.")
                elif recent_avg < older_avg * 0.9:
                    st.success("✅ Great job! Your recent spending is lower than earlier periods.")
                else:
                    st.info("📊 Your spending has been relatively consistent.")
            
            # Category insights
            if most_expensive_amount > total_amount * 0.4:
                st.warning(f"⚠️ {most_expensive_category} represents over 40% of your total expenses. Consider diversifying your spending.")
            
            # Monthly projection
            if monthly_total > 0:
                days_in_month = calendar.monthrange(datetime.now().year, datetime.now().month)[1]
                current_day = datetime.now().day
                projected_monthly = (monthly_total / current_day) * days_in_month
                
                st.info(f"📈 Based on current spending, you're projected to spend ${projected_monthly:.2f} this month.")

def show_sidebar_stats():
    """Show quick stats in sidebar"""
    try:
        expenses_df = db.get_expenses()
        
        if not expenses_df.empty:
            # Quick stats
            total = expenses_df['amount'].sum()
            count = len(expenses_df)
            
            st.sidebar.metric("Total Expenses", f"${total:,.2f}")
            st.sidebar.metric("Total Transactions", count)
            
            # This month
            current_month = datetime.now().strftime("%Y-%m")
            # Ensure date column is string type before using .str accessor
            expenses_df['date'] = expenses_df['date'].astype(str)
            monthly_expenses = expenses_df[expenses_df['date'].str.startswith(current_month)]
            if not monthly_expenses.empty:
                monthly_total = monthly_expenses['amount'].sum()
                st.sidebar.metric("This Month", f"${monthly_total:,.2f}")
            
            # Top category
            top_category = expenses_df.groupby('category')['amount'].sum().idxmax()
            st.sidebar.metric("Top Category", top_category)
        
    except Exception as e:
        st.sidebar.error("Error loading stats")

if __name__ == "__main__":
    main()
