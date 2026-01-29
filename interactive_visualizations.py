"""
Enhanced Interactive Visualizations for Expense Tracker
Features: Plotly charts, Seaborn plots, interactive dashboards, mobile-optimized charts
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
import streamlit as st

class InteractiveVisualizations:
    """Enhanced visualization system with interactive charts and mobile optimization"""
    
    def __init__(self, db):
        self.db = db
        self.color_palette = px.colors.qualitative.Set3
        self.mobile_height = 300
        self.desktop_height = 400
    
    def create_dashboard_overview(self, expenses_df: pd.DataFrame) -> Dict[str, go.Figure]:
        """Create comprehensive dashboard overview charts"""
        charts = {}
        
        if expenses_df.empty:
            return charts
        
        # Category breakdown pie chart
        charts['category_pie'] = self.create_category_breakdown_pie(expenses_df)
        
        # Monthly trends line chart
        charts['monthly_trends'] = self.create_monthly_trends_chart(expenses_df)
        
        # Spending velocity chart
        charts['spending_velocity'] = self.create_spending_velocity_chart(expenses_df)
        
        # Daily spending pattern
        charts['daily_pattern'] = self.create_daily_spending_pattern(expenses_df)
        
        # Amount distribution histogram
        charts['amount_distribution'] = self.create_amount_distribution(expenses_df)
        
        # Category comparison bar chart
        charts['category_comparison'] = self.create_category_comparison(expenses_df)
        
        return charts
    
    def create_category_breakdown_pie(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create interactive category breakdown pie chart"""
        if expenses_df.empty:
            return go.Figure()
        
        # Get category summary
        if hasattr(self.db, 'get_summary_by_category'):
            category_summary = self.db.get_summary_by_category()
        else:
            category_summary = expenses_df.groupby(
                expenses_df.get('category_name', expenses_df.get('category', 'category'))
            )['amount'].sum().reset_index()
            category_summary.columns = ['category_name', 'total_amount']
        
        if category_summary.empty:
            return go.Figure()
        
        # Create pie chart with enhanced styling
        fig = go.Figure(data=[go.Pie(
            labels=category_summary['category_name'],
            values=category_summary['total_amount'],
            hole=0.4,
            textinfo='label+percent+value',
            texttemplate='%{label}<br>%{percent}<br>$%{value:,.0f}',
            hovertemplate='<b>%{label}</b><br>Amount: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>',
            marker=dict(
                colors=self.color_palette,
                line=dict(color='#FFFFFF', width=2)
            ),
            pull=[0.1 if i == 0 else 0 for i in range(len(category_summary))]  # Pull largest slice
        )])
        
        fig.update_layout(
            title={
                'text': "Expenses by Category",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            height=self.mobile_height,
            font=dict(size=12),
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.02
            ),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        
        return fig
    
    def create_monthly_trends_chart(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create interactive monthly trends chart with forecasting"""
        if expenses_df.empty:
            return go.Figure()
        
        # Get monthly data
        if hasattr(self.db, 'get_monthly_summary'):
            monthly_data = self.db.get_monthly_summary()
        else:
            expenses_df['date'] = pd.to_datetime(expenses_df['date'])
            monthly_data = expenses_df.groupby(expenses_df['date'].dt.to_period('M'))['amount'].sum().reset_index()
            monthly_data['month_str'] = monthly_data['date'].astype(str)
        
        if monthly_data.empty:
            return go.Figure()
        
        # Create line chart with trend
        fig = go.Figure()
        
        # Add main line
        fig.add_trace(go.Scatter(
            x=monthly_data['month_str'],
            y=monthly_data['total_amount'],
            mode='lines+markers',
            name='Monthly Spending',
            line=dict(color='#3498db', width=3),
            marker=dict(size=8, color='#2980b9'),
            hovertemplate='<b>%{x}</b><br>Amount: $%{y:,.2f}<extra></extra>'
        ))
        
        # Add trend line
        if len(monthly_data) >= 3:
            x_numeric = list(range(len(monthly_data)))
            z = np.polyfit(x_numeric, monthly_data['total_amount'], 1)
            trend_line = np.poly1d(z)(x_numeric)
            
            fig.add_trace(go.Scatter(
                x=monthly_data['month_str'],
                y=trend_line,
                mode='lines',
                name='Trend',
                line=dict(color='#e74c3c', width=2, dash='dash'),
                hovertemplate='<b>Trend</b><br>Amount: $%{y:,.2f}<extra></extra>'
            ))
        
        # Add average line
        avg_amount = monthly_data['total_amount'].mean()
        fig.add_hline(
            y=avg_amount,
            line_dash="dot",
            line_color="gray",
            annotation_text=f"Average: ${avg_amount:,.0f}",
            annotation_position="top right"
        )
        
        fig.update_layout(
            title={
                'text': "Monthly Spending Trends",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Month",
            yaxis_title="Amount ($)",
            height=self.mobile_height,
            font=dict(size=12),
            hovermode='x unified',
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig
    
    def create_spending_velocity_chart(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create spending velocity chart showing cumulative spending over time"""
        if expenses_df.empty:
            return go.Figure()
        
        # Sort by date and calculate cumulative spending
        expenses_df_sorted = expenses_df.sort_values('date')
        expenses_df_sorted['cumulative_amount'] = expenses_df_sorted['amount'].cumsum()
        
        # Create area chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=expenses_df_sorted['date'],
            y=expenses_df_sorted['cumulative_amount'],
            mode='lines',
            fill='tonexty',
            name='Cumulative Spending',
            line=dict(color='#9b59b6', width=3),
            fillcolor='rgba(155, 89, 182, 0.3)',
            hovertemplate='<b>%{x}</b><br>Cumulative: $%{y:,.2f}<extra></extra>'
        ))
        
        # Add milestone markers
        total_amount = expenses_df_sorted['cumulative_amount'].iloc[-1]
        milestones = [total_amount * 0.25, total_amount * 0.5, total_amount * 0.75, total_amount]
        
        for i, milestone in enumerate(milestones):
            if milestone <= total_amount:
                fig.add_hline(
                    y=milestone,
                    line_dash="dot",
                    line_color="rgba(128, 128, 128, 0.5)",
                    annotation_text=f"{25 * (i + 1)}%: ${milestone:,.0f}",
                    annotation_position="top right"
                )
        
        fig.update_layout(
            title={
                'text': "Spending Velocity",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Date",
            yaxis_title="Cumulative Amount ($)",
            height=self.mobile_height,
            font=dict(size=12),
            hovermode='x unified',
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig
    
    def create_daily_spending_pattern(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create daily spending pattern chart showing spending by day of week"""
        if expenses_df.empty:
            return go.Figure()
        
        # Convert date and get day of week
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        expenses_df['day_of_week'] = expenses_df['date'].dt.day_name()
        
        # Calculate average spending by day
        daily_pattern = expenses_df.groupby('day_of_week')['amount'].mean().reset_index()
        
        # Reorder days
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_pattern['day_of_week'] = pd.Categorical(daily_pattern['day_of_week'], categories=day_order, ordered=True)
        daily_pattern = daily_pattern.sort_values('day_of_week')
        
        # Create bar chart
        fig = px.bar(
            daily_pattern,
            x='day_of_week',
            y='amount',
            title="Average Spending by Day of Week",
            color='amount',
            color_continuous_scale='Blues',
            hover_data={'amount': ':.2f'}
        )
        
        fig.update_traces(
            hovertemplate='<b>%{x}</b><br>Average: $%{y:.2f}<extra></extra>',
            marker_line_color='white',
            marker_line_width=2
        )
        
        fig.update_layout(
            title={
                'text': "Daily Spending Pattern",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Day of Week",
            yaxis_title="Average Amount ($)",
            height=self.mobile_height,
            font=dict(size=12),
            showlegend=False,
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig
    
    def create_amount_distribution(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create amount distribution histogram"""
        if expenses_df.empty:
            return go.Figure()
        
        # Create histogram
        fig = go.Figure(data=[go.Histogram(
            x=expenses_df['amount'],
            nbinsx=20,
            marker_color='#3498db',
            marker_line_color='white',
            marker_line_width=1,
            hovertemplate='<b>Amount Range</b><br>Count: %{y}<br>Amount: $%{x}<extra></extra>'
        )])
        
        # Add statistics
        mean_amount = expenses_df['amount'].mean()
        median_amount = expenses_df['amount'].median()
        
        fig.add_vline(
            x=mean_amount,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Mean: ${mean_amount:.2f}",
            annotation_position="top"
        )
        
        fig.add_vline(
            x=median_amount,
            line_dash="dash",
            line_color="orange",
            annotation_text=f"Median: ${median_amount:.2f}",
            annotation_position="bottom"
        )
        
        fig.update_layout(
            title={
                'text': "Expense Amount Distribution",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Amount ($)",
            yaxis_title="Frequency",
            height=self.mobile_height,
            font=dict(size=12),
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig
    
    def create_category_comparison(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create category comparison chart with multiple metrics"""
        if expenses_df.empty:
            return go.Figure()
        
        # Get category summary
        if hasattr(self.db, 'get_summary_by_category'):
            category_summary = self.db.get_summary_by_category()
        else:
            category_summary = expenses_df.groupby(
                expenses_df.get('category_name', expenses_df.get('category', 'category'))
            ).agg({
                'amount': ['sum', 'count', 'mean']
            }).round(2)
            category_summary.columns = ['total_amount', 'transaction_count', 'average_amount']
            category_summary = category_summary.reset_index()
            category_summary.columns = ['category_name', 'total_amount', 'transaction_count', 'average_amount']
        
        if category_summary.empty:
            return go.Figure()
        
        # Create subplot with secondary y-axis
        fig = make_subplots(
            specs=[[{"secondary_y": True}]],
            subplot_titles=("Category Comparison",)
        )
        
        # Add total amount bars
        fig.add_trace(
            go.Bar(
                x=category_summary['category_name'],
                y=category_summary['total_amount'],
                name='Total Amount',
                marker_color='#3498db',
                hovertemplate='<b>%{x}</b><br>Total: $%{y:,.2f}<extra></extra>'
            ),
            secondary_y=False
        )
        
        # Add transaction count line
        fig.add_trace(
            go.Scatter(
                x=category_summary['category_name'],
                y=category_summary['transaction_count'],
                mode='lines+markers',
                name='Transaction Count',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=8),
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': "Category Comparison: Amount vs Transactions",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            height=self.desktop_height,
            font=dict(size=12),
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        # Update axes
        fig.update_xaxes(title_text="Category")
        fig.update_yaxes(title_text="Total Amount ($)", secondary_y=False)
        fig.update_yaxes(title_text="Transaction Count", secondary_y=True)
        
        return fig
    
    def create_budget_progress_chart(self, budgets_data: List[Dict]) -> go.Figure:
        """Create budget progress chart with gauge indicators"""
        if not budgets_data:
            return go.Figure()
        
        # Create gauge chart for each budget
        fig = make_subplots(
            rows=len(budgets_data),
            cols=1,
            specs=[[{"type": "indicator"}] for _ in budgets_data],
            subplot_titles=[f"{budget['category']} Budget" for budget in budgets_data]
        )
        
        for i, budget in enumerate(budgets_data):
            # Determine color based on percentage
            if budget['percentage'] >= 100:
                color = "red"
            elif budget['percentage'] >= 90:
                color = "orange"
            elif budget['percentage'] >= 75:
                color = "yellow"
            else:
                color = "green"
            
            fig.add_trace(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=budget['percentage'],
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': f"{budget['category']}"},
                    delta={'reference': 100},
                    gauge={
                        'axis': {'range': [None, 100]},
                        'bar': {'color': color},
                        'steps': [
                            {'range': [0, 75], 'color': "lightgray"},
                            {'range': [75, 90], 'color': "yellow"},
                            {'range': [90, 100], 'color': "orange"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 100
                        }
                    }
                ),
                row=i+1, col=1
            )
        
        fig.update_layout(
            title={
                'text': "Budget Progress Overview",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            height=200 * len(budgets_data),
            font=dict(size=12),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        
        return fig
    
    def create_heatmap_calendar(self, expenses_df: pd.DataFrame) -> go.Figure:
        """Create calendar heatmap showing spending patterns by date"""
        if expenses_df.empty:
            return go.Figure()
        
        # Prepare data for heatmap
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        expenses_df['year'] = expenses_df['date'].dt.year
        expenses_df['month'] = expenses_df['date'].dt.month
        expenses_df['day'] = expenses_df['date'].dt.day
        
        # Group by date and sum amounts
        daily_spending = expenses_df.groupby(['year', 'month', 'day'])['amount'].sum().reset_index()
        
        # Create heatmap data
        heatmap_data = []
        for _, row in daily_spending.iterrows():
            date_str = f"{int(row['year'])}-{int(row['month']):02d}-{int(row['day']):02d}"
            heatmap_data.append({
                'date': date_str,
                'amount': row['amount']
            })
        
        if not heatmap_data:
            return go.Figure()
        
        heatmap_df = pd.DataFrame(heatmap_data)
        
        # Create calendar heatmap
        fig = px.density_heatmap(
            heatmap_df,
            x=pd.to_datetime(heatmap_df['date']).dt.day,
            y=pd.to_datetime(heatmap_df['date']).dt.month,
            z=heatmap_df['amount'],
            title="Daily Spending Heatmap",
            color_continuous_scale='Reds',
            hover_data={'amount': ':.2f'}
        )
        
        fig.update_layout(
            title={
                'text': "Daily Spending Heatmap",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Day of Month",
            yaxis_title="Month",
            height=self.desktop_height,
            font=dict(size=12),
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig
    
    def create_forecasting_chart(self, expenses_df: pd.DataFrame, days_ahead: int = 30) -> go.Figure:
        """Create spending forecast chart with prediction intervals"""
        if expenses_df.empty or len(expenses_df) < 7:
            return go.Figure()
        
        # Prepare data
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        daily_spending = expenses_df.groupby('date')['amount'].sum().reset_index()
        daily_spending = daily_spending.sort_values('date')
        
        # Simple forecasting using moving average
        window_size = min(7, len(daily_spending))
        daily_spending['moving_avg'] = daily_spending['amount'].rolling(window=window_size, min_periods=1).mean()
        
        # Create forecast
        last_date = daily_spending['date'].iloc[-1]
        forecast_dates = pd.date_range(start=last_date + timedelta(days=1), periods=days_ahead, freq='D')
        
        # Simple linear trend
        if len(daily_spending) > 1:
            x = np.arange(len(daily_spending))
            y = daily_spending['amount'].values
            z = np.polyfit(x, y, 1)
            trend_line = np.poly1d(z)
            
            # Extend trend for forecast
            forecast_x = np.arange(len(daily_spending), len(daily_spending) + days_ahead)
            forecast_values = trend_line(forecast_x)
            
            # Add some randomness for prediction intervals
            std_dev = daily_spending['amount'].std()
            upper_bound = forecast_values + 1.96 * std_dev
            lower_bound = forecast_values - 1.96 * std_dev
        else:
            forecast_values = np.full(days_ahead, daily_spending['amount'].mean())
            upper_bound = forecast_values
            lower_bound = forecast_values
        
        # Create chart
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=daily_spending['date'],
            y=daily_spending['amount'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='#3498db', width=3),
            marker=dict(size=6),
            hovertemplate='<b>%{x}</b><br>Amount: $%{y:.2f}<extra></extra>'
        ))
        
        # Forecast
        fig.add_trace(go.Scatter(
            x=forecast_dates,
            y=forecast_values,
            mode='lines',
            name='Forecast',
            line=dict(color='#e74c3c', width=3, dash='dash'),
            hovertemplate='<b>%{x}</b><br>Forecast: $%{y:.2f}<extra></extra>'
        ))
        
        # Prediction intervals
        fig.add_trace(go.Scatter(
            x=forecast_dates,
            y=upper_bound,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast_dates,
            y=lower_bound,
            mode='lines',
            line=dict(width=0),
            fill='tonexty',
            fillcolor='rgba(231, 76, 60, 0.2)',
            name='95% Confidence Interval',
            hoverinfo='skip'
        ))
        
        fig.update_layout(
            title={
                'text': f"Spending Forecast ({days_ahead} days)",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16, 'color': '#2c3e50'}
            },
            xaxis_title="Date",
            yaxis_title="Amount ($)",
            height=self.desktop_height,
            font=dict(size=12),
            hovermode='x unified',
            margin=dict(l=20, r=20, t=40, b=40)
        )
        
        return fig


def create_streamlit_visualization_dashboard():
    """Create Streamlit dashboard for interactive visualizations"""
    import streamlit as st
    
    @st.cache_resource
    def get_visualization_engine():
        from database_optimized import OptimizedExpenseDatabase
        db = OptimizedExpenseDatabase()
        return InteractiveVisualizations(db)
    
    viz_engine = get_visualization_engine()
    
    st.header("📊 Interactive Visualizations")
    
    # Get data
    expenses_df = viz_engine.db.get_expenses()
    
    if expenses_df.empty:
        st.info("No data available for visualizations. Add some expenses to see charts!")
        return
    
    # Dashboard overview
    st.subheader("📈 Dashboard Overview")
    
    charts = viz_engine.create_dashboard_overview(expenses_df)
    
    # Display charts in responsive grid
    col1, col2 = st.columns(2)
    
    with col1:
        if 'category_pie' in charts:
            st.plotly_chart(charts['category_pie'], use_container_width=True)
        
        if 'monthly_trends' in charts:
            st.plotly_chart(charts['monthly_trends'], use_container_width=True)
    
    with col2:
        if 'spending_velocity' in charts:
            st.plotly_chart(charts['spending_velocity'], use_container_width=True)
        
        if 'daily_pattern' in charts:
            st.plotly_chart(charts['daily_pattern'], use_container_width=True)
    
    # Full-width charts
    if 'amount_distribution' in charts:
        st.plotly_chart(charts['amount_distribution'], use_container_width=True)
    
    if 'category_comparison' in charts:
        st.plotly_chart(charts['category_comparison'], use_container_width=True)
    
    # Advanced visualizations
    st.subheader("🔮 Advanced Analytics")
    
    tab1, tab2, tab3 = st.tabs(["📅 Calendar Heatmap", "🔮 Forecasting", "🎯 Budget Progress"])
    
    with tab1:
        if 'calendar_heatmap' not in charts:
            charts['calendar_heatmap'] = viz_engine.create_heatmap_calendar(expenses_df)
        st.plotly_chart(charts['calendar_heatmap'], use_container_width=True)
    
    with tab2:
        days_ahead = st.slider("Forecast Days", 7, 90, 30)
        if 'forecasting' not in charts:
            charts['forecasting'] = viz_engine.create_forecasting_chart(expenses_df, days_ahead)
        st.plotly_chart(charts['forecasting'], use_container_width=True)
    
    with tab3:
        if hasattr(viz_engine.db, 'get_budgets'):
            budgets = viz_engine.db.get_budgets()
            if budgets:
                budgets_data = []
                for budget in budgets:
                    status = viz_engine.db.get_budget_status(budget.id, budget.period)
                    budgets_data.append({
                        'category': budget.category,
                        'percentage': status['percentage']
                    })
                
                if budgets_data:
                    budget_chart = viz_engine.create_budget_progress_chart(budgets_data)
                    st.plotly_chart(budget_chart, use_container_width=True)
                else:
                    st.info("No budget data available")
            else:
                st.info("No budgets set up yet")
        else:
            st.info("Budget features available in enhanced version")
    
    # Custom chart builder
    st.subheader("🛠️ Custom Chart Builder")
    
    col1, col2 = st.columns(2)
    
    with col1:
        chart_type = st.selectbox(
            "Chart Type",
            ["Category Breakdown", "Monthly Trends", "Daily Pattern", "Amount Distribution"]
        )
    
    with col2:
        date_range = st.selectbox(
            "Date Range",
            ["Last 30 days", "Last 90 days", "Last year", "All time"]
        )
    
    if st.button("Generate Custom Chart"):
        # Filter data based on date range
        if date_range == "Last 30 days":
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
            filtered_df = viz_engine.db.get_expenses(start_date)
        elif date_range == "Last 90 days":
            start_date = (date.today() - timedelta(days=90)).strftime('%Y-%m-%d')
            filtered_df = viz_engine.db.get_expenses(start_date)
        elif date_range == "Last year":
            start_date = (date.today() - timedelta(days=365)).strftime('%Y-%m-%d')
            filtered_df = viz_engine.db.get_expenses(start_date)
        else:
            filtered_df = expenses_df
        
        # Generate selected chart
        if chart_type == "Category Breakdown":
            custom_chart = viz_engine.create_category_breakdown_pie(filtered_df)
        elif chart_type == "Monthly Trends":
            custom_chart = viz_engine.create_monthly_trends_chart(filtered_df)
        elif chart_type == "Daily Pattern":
            custom_chart = viz_engine.create_daily_spending_pattern(filtered_df)
        elif chart_type == "Amount Distribution":
            custom_chart = viz_engine.create_amount_distribution(filtered_df)
        
        st.plotly_chart(custom_chart, use_container_width=True)
