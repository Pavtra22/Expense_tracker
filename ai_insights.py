"""
AI-Powered Insights and Recommendations for Expense Tracker
Features: Spending pattern analysis, anomaly detection, smart recommendations
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
import json
from dataclasses import dataclass
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import warnings
warnings.filterwarnings('ignore')

@dataclass
class SpendingInsight:
    type: str  # 'anomaly', 'trend', 'pattern', 'recommendation'
    title: str
    description: str
    severity: str  # 'low', 'medium', 'high'
    confidence: float  # 0-1
    category: str
    amount: Optional[float] = None
    date: Optional[str] = None
    action_items: List[str] = None

class ExpenseAnalyzer:
    def __init__(self, db):
        self.db = db
        self.scaler = StandardScaler()
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
    
    def analyze_spending_patterns(self) -> List[SpendingInsight]:
        """Analyze spending patterns and generate insights"""
        insights = []
        
        # Get expense data
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            return insights
        
        # Convert date column
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        
        # Generate different types of insights
        insights.extend(self.detect_spending_anomalies(expenses_df))
        insights.extend(self.analyze_spending_trends(expenses_df))
        insights.extend(self.identify_spending_patterns(expenses_df))
        insights.extend(self.generate_recommendations(expenses_df))
        
        # Sort by severity and confidence
        insights.sort(key=lambda x: (self._severity_score(x.severity), -x.confidence), reverse=True)
        
        return insights
    
    def detect_spending_anomalies(self, expenses_df: pd.DataFrame) -> List[SpendingInsight]:
        """Detect unusual spending patterns"""
        insights = []
        
        # Daily spending anomalies
        daily_spending = expenses_df.groupby('date')['amount'].sum().reset_index()
        
        if len(daily_spending) > 10:  # Need sufficient data
            # Detect outliers using IQR method
            Q1 = daily_spending['amount'].quantile(0.25)
            Q3 = daily_spending['amount'].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = daily_spending[
                (daily_spending['amount'] < lower_bound) | 
                (daily_spending['amount'] > upper_bound)
            ]
            
            for _, outlier in outliers.iterrows():
                if outlier['amount'] > upper_bound:
                    insights.append(SpendingInsight(
                        type='anomaly',
                        title='Unusually High Daily Spending',
                        description=f"Spent ${outlier['amount']:.2f} on {outlier['date'].strftime('%Y-%m-%d')}, which is significantly above your normal range.",
                        severity='medium',
                        confidence=0.8,
                        category='spending_pattern',
                        amount=outlier['amount'],
                        date=outlier['date'].strftime('%Y-%m-%d'),
                        action_items=[
                            "Review what caused this high spending",
                            "Consider if this was a one-time expense",
                            "Check if this fits your budget"
                        ]
                    ))
        
        # Category spending anomalies
        category_summary = expenses_df.groupby('category_name')['amount'].sum()
        mean_category_spending = category_summary.mean()
        std_category_spending = category_summary.std()
        
        for category, total_amount in category_summary.items():
            z_score = (total_amount - mean_category_spending) / std_category_spending
            
            if z_score > 2:  # More than 2 standard deviations above mean
                insights.append(SpendingInsight(
                    type='anomaly',
                    title=f'High Spending in {category}',
                    description=f"You've spent ${total_amount:.2f} in {category}, which is significantly above your average category spending.",
                    severity='medium',
                    confidence=0.7,
                    category=category,
                    amount=total_amount,
                    action_items=[
                        f"Review your {category} expenses",
                        "Consider setting a budget for this category",
                        "Look for ways to reduce spending in this area"
                    ]
                ))
        
        return insights
    
    def analyze_spending_trends(self, expenses_df: pd.DataFrame) -> List[SpendingInsight]:
        """Analyze spending trends over time"""
        insights = []
        
        # Monthly spending trend
        monthly_spending = expenses_df.groupby(expenses_df['date'].dt.to_period('M'))['amount'].sum()
        
        if len(monthly_spending) >= 3:
            # Calculate trend
            months = list(range(len(monthly_spending)))
            amounts = monthly_spending.values
            
            # Simple linear regression to find trend
            slope = np.polyfit(months, amounts, 1)[0]
            
            if slope > 0:
                trend_direction = "increasing"
                severity = 'medium' if slope < amounts.mean() * 0.1 else 'high'
            else:
                trend_direction = "decreasing"
                severity = 'low'
            
            insights.append(SpendingInsight(
                type='trend',
                title=f'Monthly Spending is {trend_direction.title()}',
                description=f"Your monthly spending shows a {trend_direction} trend. Average monthly change: ${slope:.2f}",
                severity=severity,
                confidence=0.6,
                category='spending_trend',
                action_items=[
                    "Monitor your spending patterns",
                    "Consider adjusting your budget",
                    "Review your financial goals"
                ]
            ))
        
        # Weekly spending pattern
        expenses_df['day_of_week'] = expenses_df['date'].dt.day_name()
        weekly_pattern = expenses_df.groupby('day_of_week')['amount'].mean()
        
        # Check for significant differences
        max_day = weekly_pattern.idxmax()
        min_day = weekly_pattern.idxmin()
        max_amount = weekly_pattern.max()
        min_amount = weekly_pattern.min()
        
        if max_amount > min_amount * 1.5:  # 50% difference
            insights.append(SpendingInsight(
                type='pattern',
                title=f'Spending Pattern: Higher on {max_day}s',
                description=f"You tend to spend more on {max_day}s (${max_amount:.2f} average) compared to {min_day}s (${min_amount:.2f} average).",
                severity='low',
                confidence=0.7,
                category='weekly_pattern',
                action_items=[
                    f"Plan ahead for {max_day}s",
                    "Consider meal prep or budgeting for weekends",
                    "Track what causes higher spending on these days"
                ]
            ))
        
        return insights
    
    def identify_spending_patterns(self, expenses_df: pd.DataFrame) -> List[SpendingInsight]:
        """Identify recurring spending patterns"""
        insights = []
        
        # Category clustering analysis
        if len(expenses_df) > 20:
            # Prepare data for clustering
            category_amounts = expenses_df.groupby('category_name')['amount'].sum()
            
            # Normalize amounts for clustering
            amounts_normalized = self.scaler.fit_transform(category_amounts.values.reshape(-1, 1))
            
            # Perform clustering
            if len(category_amounts) >= 3:
                kmeans = KMeans(n_clusters=min(3, len(category_amounts)), random_state=42)
                clusters = kmeans.fit_predict(amounts_normalized)
                
                # Identify high-spending clusters
                cluster_centers = kmeans.cluster_centers_.flatten()
                high_spending_cluster = np.argmax(cluster_centers)
                
                high_spending_categories = category_amounts.iloc[clusters == high_spending_cluster].index.tolist()
                
                if len(high_spending_categories) > 0:
                    insights.append(SpendingInsight(
                        type='pattern',
                        title='High-Spending Category Group',
                        description=f"Your spending analysis shows that {', '.join(high_spending_categories)} are your highest spending categories.",
                        severity='medium',
                        confidence=0.6,
                        category='category_analysis',
                        action_items=[
                            "Review spending in these categories",
                            "Consider setting specific budgets",
                            "Look for optimization opportunities"
                        ]
                    ))
        
        # Seasonal patterns
        expenses_df['month'] = expenses_df['date'].dt.month
        monthly_avg = expenses_df.groupby('month')['amount'].mean()
        
        # Find months with significantly different spending
        overall_avg = monthly_avg.mean()
        high_months = monthly_avg[monthly_avg > overall_avg * 1.2]
        
        if len(high_months) > 0:
            month_names = [datetime(2023, month, 1).strftime('%B') for month in high_months.index]
            insights.append(SpendingInsight(
                type='pattern',
                title='Seasonal Spending Pattern',
                description=f"Your spending tends to be higher in {', '.join(month_names)}.",
                severity='low',
                confidence=0.5,
                category='seasonal_pattern',
                action_items=[
                    "Plan for higher expenses in these months",
                    "Consider seasonal budgeting",
                    "Look for seasonal deals or alternatives"
                ]
            ))
        
        return insights
    
    def generate_recommendations(self, expenses_df: pd.DataFrame) -> List[SpendingInsight]:
        """Generate smart recommendations based on spending analysis"""
        insights = []
        
        # Budget recommendations
        budgets = self.db.get_budgets()
        category_summary = self.db.get_summary_by_category()
        
        if not budgets and not category_summary.empty:
            # Suggest budgets for high-spending categories
            top_categories = category_summary.head(3)
            
            for _, category in top_categories.iterrows():
                suggested_budget = category['total_amount'] * 1.1  # 10% buffer
                
                insights.append(SpendingInsight(
                    type='recommendation',
                    title=f'Consider Setting a Budget for {category["category_name"]}',
                    description=f"Based on your spending history, consider setting a monthly budget of ${suggested_budget:.2f} for {category['category_name']}.",
                    severity='low',
                    confidence=0.8,
                    category=category['category_name'],
                    amount=suggested_budget,
                    action_items=[
                        "Go to Budget Management",
                        f"Set a monthly budget for {category['category_name']}",
                        "Track your progress against the budget"
                    ]
                ))
        
        # Savings recommendations
        total_spending = expenses_df['amount'].sum()
        monthly_avg = expenses_df.groupby(expenses_df['date'].dt.to_period('M'))['amount'].sum().mean()
        
        # Suggest savings opportunities
        category_analysis = expenses_df.groupby('category_name')['amount'].sum().sort_values(ascending=False)
        
        # Find categories where small reductions could yield significant savings
        for category, amount in category_analysis.head(5).items():
            potential_savings = amount * 0.1  # 10% reduction
            if potential_savings > 50:  # Only suggest if savings > $50
                insights.append(SpendingInsight(
                    type='recommendation',
                    title=f'Savings Opportunity: {category}',
                    description=f"Reducing your {category} spending by just 10% could save you ${potential_savings:.2f} per period.",
                    severity='low',
                    confidence=0.7,
                    category=category,
                    amount=potential_savings,
                    action_items=[
                        f"Review your {category} expenses",
                        "Look for cheaper alternatives",
                        "Set a savings goal for this category"
                    ]
                ))
        
        # Emergency fund recommendation
        if monthly_avg > 0:
            emergency_fund_target = monthly_avg * 3  # 3 months of expenses
            
            insights.append(SpendingInsight(
                type='recommendation',
                title='Build an Emergency Fund',
                description=f"Consider building an emergency fund equivalent to 3 months of expenses (${emergency_fund_target:.2f}).",
                severity='medium',
                confidence=0.9,
                category='financial_planning',
                amount=emergency_fund_target,
                action_items=[
                    "Set up automatic savings",
                    "Create a separate emergency fund account",
                    "Start with small, regular contributions"
                ]
            ))
        
        return insights
    
    def _severity_score(self, severity: str) -> int:
        """Convert severity to numeric score for sorting"""
        severity_map = {'low': 1, 'medium': 2, 'high': 3}
        return severity_map.get(severity, 1)
    
    def get_spending_forecast(self, days_ahead: int = 30) -> Dict:
        """Generate spending forecast for the next N days"""
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            return {'forecast': 0, 'confidence': 0, 'trend': 'stable'}
        
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        
        # Calculate daily averages
        daily_spending = expenses_df.groupby('date')['amount'].sum()
        
        if len(daily_spending) < 7:
            return {'forecast': 0, 'confidence': 0, 'trend': 'insufficient_data'}
        
        # Calculate trends
        recent_days = min(30, len(daily_spending))
        recent_data = daily_spending.tail(recent_days)
        
        # Simple linear trend
        days = np.arange(len(recent_data))
        amounts = recent_data.values
        
        if len(amounts) > 1:
            slope = np.polyfit(days, amounts, 1)[0]
            daily_avg = amounts.mean()
            
            # Forecast
            forecast_amount = daily_avg * days_ahead + slope * days_ahead
            
            # Calculate confidence based on data consistency
            std_dev = amounts.std()
            confidence = max(0.1, min(0.9, 1 - (std_dev / daily_avg) if daily_avg > 0 else 0.1))
            
            # Determine trend
            if slope > daily_avg * 0.05:
                trend = 'increasing'
            elif slope < -daily_avg * 0.05:
                trend = 'decreasing'
            else:
                trend = 'stable'
            
            return {
                'forecast': max(0, forecast_amount),
                'confidence': confidence,
                'trend': trend,
                'daily_average': daily_avg,
                'trend_slope': slope
            }
        
        return {'forecast': 0, 'confidence': 0, 'trend': 'stable'}


class SmartRecommendations:
    """Smart recommendation engine for expense management"""
    
    def __init__(self, db):
        self.db = db
        self.analyzer = ExpenseAnalyzer(db)
    
    def get_personalized_recommendations(self) -> List[Dict]:
        """Get personalized recommendations based on user's spending patterns"""
        recommendations = []
        
        # Get user's spending data
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            return [{
                'type': 'getting_started',
                'title': 'Welcome to Smart Expense Tracking!',
                'description': 'Start by adding your first expense to get personalized insights and recommendations.',
                'priority': 'high',
                'actions': ['Add your first expense', 'Set up categories', 'Create a budget']
            }]
        
        # Analyze spending patterns
        insights = self.analyzer.analyze_spending_patterns()
        
        # Convert insights to recommendations
        for insight in insights:
            recommendations.append({
                'type': insight.type,
                'title': insight.title,
                'description': insight.description,
                'priority': insight.severity,
                'confidence': insight.confidence,
                'category': insight.category,
                'actions': insight.action_items or []
            })
        
        # Add specific recommendations based on data
        recommendations.extend(self._generate_budget_recommendations(expenses_df))
        recommendations.extend(self._generate_savings_recommendations(expenses_df))
        recommendations.extend(self._generate_category_recommendations(expenses_df))
        
        # Sort by priority and confidence
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        recommendations.sort(key=lambda x: (priority_order.get(x.get('priority', 'low'), 1), x.get('confidence', 0)), reverse=True)
        
        return recommendations[:10]  # Return top 10 recommendations
    
    def _generate_budget_recommendations(self, expenses_df: pd.DataFrame) -> List[Dict]:
        """Generate budget-related recommendations"""
        recommendations = []
        
        budgets = self.db.get_budgets()
        category_summary = self.db.get_summary_by_category()
        
        if not budgets:
            # Suggest creating budgets
            top_categories = category_summary.head(3)
            
            for _, category in top_categories.iterrows():
                monthly_avg = category['total_amount'] / 3  # Rough monthly average
                
                recommendations.append({
                    'type': 'budget',
                    'title': f'Set a Budget for {category["category_name"]}',
                    'description': f'Consider setting a monthly budget of ${monthly_avg:.2f} based on your spending history.',
                    'priority': 'medium',
                    'confidence': 0.8,
                    'category': category['category_name'],
                    'actions': [
                        'Go to Budget Management',
                        f'Set monthly budget for {category["category_name"]}',
                        'Track progress weekly'
                    ]
                })
        
        return recommendations
    
    def _generate_savings_recommendations(self, expenses_df: pd.DataFrame) -> List[Dict]:
        """Generate savings-related recommendations"""
        recommendations = []
        
        # Analyze spending by category for savings opportunities
        category_analysis = expenses_df.groupby('category_name')['amount'].sum().sort_values(ascending=False)
        
        for category, amount in category_analysis.head(5).items():
            # Suggest 10% reduction
            potential_savings = amount * 0.1
            
            if potential_savings > 100:  # Only suggest if significant savings
                recommendations.append({
                    'type': 'savings',
                    'title': f'Save ${potential_savings:.2f} on {category}',
                    'description': f'Reducing {category} spending by 10% could save you ${potential_savings:.2f}.',
                    'priority': 'medium',
                    'confidence': 0.7,
                    'category': category,
                    'actions': [
                        f'Review {category} expenses',
                        'Look for cheaper alternatives',
                        'Set a savings target'
                    ]
                })
        
        return recommendations
    
    def _generate_category_recommendations(self, expenses_df: pd.DataFrame) -> List[Dict]:
        """Generate category-specific recommendations"""
        recommendations = []
        
        # Find categories with unusual spending patterns
        category_summary = expenses_df.groupby('category_name').agg({
            'amount': ['sum', 'count', 'mean'],
            'date': 'min'
        }).round(2)
        
        category_summary.columns = ['total', 'count', 'average', 'first_expense']
        category_summary = category_summary.sort_values('total', ascending=False)
        
        # Suggest optimizing high-frequency, low-amount categories
        high_frequency_categories = category_summary[category_summary['count'] > 10]
        
        for category, data in high_frequency_categories.iterrows():
            if data['average'] < 50 and data['total'] > 500:  # Many small expenses
                recommendations.append({
                    'type': 'optimization',
                    'title': f'Optimize {category} Spending',
                    'description': f'You have {int(data["count"])} small {category} expenses. Consider bundling or finding bulk options.',
                    'priority': 'low',
                    'confidence': 0.6,
                    'category': category,
                    'actions': [
                        f'Review {category} expense frequency',
                        'Look for bulk or subscription options',
                        'Set spending limits for small purchases'
                    ]
                })
        
        return recommendations
    
    def get_spending_insights_summary(self) -> Dict:
        """Get a summary of key spending insights"""
        expenses_df = self.db.get_expenses()
        
        if expenses_df.empty:
            return {
                'total_expenses': 0,
                'average_daily': 0,
                'top_category': None,
                'spending_trend': 'stable',
                'recommendations_count': 0
            }
        
        # Calculate key metrics
        total_expenses = expenses_df['amount'].sum()
        daily_avg = expenses_df.groupby('date')['amount'].sum().mean()
        
        # Top category
        top_category = expenses_df.groupby('category_name')['amount'].sum().idxmax()
        
        # Spending trend
        forecast = self.analyzer.get_spending_forecast(30)
        spending_trend = forecast['trend']
        
        # Count of recommendations
        recommendations = self.get_personalized_recommendations()
        
        return {
            'total_expenses': total_expenses,
            'average_daily': daily_avg,
            'top_category': top_category,
            'spending_trend': spending_trend,
            'recommendations_count': len(recommendations),
            'forecast_30_days': forecast['forecast'],
            'confidence': forecast['confidence']
        }


def create_ai_insights_dashboard(streamlit_app=False):
    """Create AI insights dashboard for either Streamlit or Tkinter"""
    if streamlit_app:
        return create_streamlit_ai_dashboard()
    else:
        return create_tkinter_ai_dashboard()


def create_streamlit_ai_dashboard():
    """Create Streamlit AI insights dashboard"""
    import streamlit as st
    
    @st.cache_resource
    def get_ai_components():
        from database_optimized import OptimizedExpenseDatabase
        db = OptimizedExpenseDatabase()
        return SmartRecommendations(db)
    
    recommendations_engine = get_ai_components()
    
    st.header("🤖 AI-Powered Insights")
    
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
            priority_color = {'high': 'red', 'medium': 'orange', 'low': 'green'}.get(rec['priority'], 'blue')
            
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
    
    analyzer = ExpenseAnalyzer(recommendations_engine.db)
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


def create_tkinter_ai_dashboard():
    """Create Tkinter AI insights dashboard"""
    import tkinter as tk
    from tkinter import ttk
    
    class AIInsightsWindow:
        def __init__(self, parent, db):
            self.db = db
            self.recommendations_engine = SmartRecommendations(db)
            
            # Create window
            self.window = tk.Toplevel(parent)
            self.window.title("🤖 AI-Powered Insights")
            self.window.geometry("800x600")
            
            self.create_widgets()
            self.load_insights()
        
        def create_widgets(self):
            """Create the dashboard widgets"""
            # Main notebook
            notebook = ttk.Notebook(self.window)
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Summary tab
            summary_frame = ttk.Frame(notebook)
            notebook.add(summary_frame, text="📊 Summary")
            self.create_summary_tab(summary_frame)
            
            # Recommendations tab
            rec_frame = ttk.Frame(notebook)
            notebook.add(rec_frame, text="💡 Recommendations")
            self.create_recommendations_tab(rec_frame)
            
            # Insights tab
            insights_frame = ttk.Frame(notebook)
            notebook.add(insights_frame, text="🔍 Insights")
            self.create_insights_tab(insights_frame)
        
        def create_summary_tab(self, parent):
            """Create summary tab"""
            # Key metrics frame
            metrics_frame = ttk.LabelFrame(parent, text="Key Metrics", padding="10")
            metrics_frame.pack(fill=tk.X, padx=10, pady=10)
            
            self.total_label = ttk.Label(metrics_frame, text="Total Expenses: $0.00", font=('Segoe UI', 12, 'bold'))
            self.total_label.pack(anchor=tk.W, pady=2)
            
            self.daily_avg_label = ttk.Label(metrics_frame, text="Daily Average: $0.00", font=('Segoe UI', 10))
            self.daily_avg_label.pack(anchor=tk.W, pady=2)
            
            self.top_category_label = ttk.Label(metrics_frame, text="Top Category: N/A", font=('Segoe UI', 10))
            self.top_category_label.pack(anchor=tk.W, pady=2)
            
            self.trend_label = ttk.Label(metrics_frame, text="Spending Trend: Stable", font=('Segoe UI', 10))
            self.trend_label.pack(anchor=tk.W, pady=2)
            
            # Forecast frame
            forecast_frame = ttk.LabelFrame(parent, text="30-Day Forecast", padding="10")
            forecast_frame.pack(fill=tk.X, padx=10, pady=10)
            
            self.forecast_label = ttk.Label(forecast_frame, text="Forecast: $0.00", font=('Segoe UI', 11, 'bold'))
            self.forecast_label.pack(anchor=tk.W, pady=2)
            
            self.confidence_label = ttk.Label(forecast_frame, text="Confidence: 0%", font=('Segoe UI', 10))
            self.confidence_label.pack(anchor=tk.W, pady=2)
        
        def create_recommendations_tab(self, parent):
            """Create recommendations tab"""
            # Recommendations list
            rec_frame = ttk.LabelFrame(parent, text="Smart Recommendations", padding="10")
            rec_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Treeview for recommendations
            columns = ('Priority', 'Title', 'Category', 'Confidence')
            self.rec_tree = ttk.Treeview(rec_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                self.rec_tree.heading(col, text=col)
                self.rec_tree.column(col, width=150, anchor=tk.CENTER)
            
            rec_scrollbar = ttk.Scrollbar(rec_frame, orient=tk.VERTICAL, command=self.rec_tree.yview)
            self.rec_tree.configure(yscrollcommand=rec_scrollbar.set)
            
            self.rec_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            rec_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Details frame
            details_frame = ttk.LabelFrame(parent, text="Details", padding="10")
            details_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
            
            self.details_text = tk.Text(details_frame, height=6, wrap=tk.WORD, font=('Segoe UI', 9))
            details_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
            self.details_text.configure(yscrollcommand=details_scrollbar.set)
            
            self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Bind selection event
            self.rec_tree.bind('<<TreeviewSelect>>', self.on_recommendation_select)
        
        def create_insights_tab(self, parent):
            """Create insights tab"""
            # Insights list
            insights_frame = ttk.LabelFrame(parent, text="Spending Insights", padding="10")
            insights_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Text widget for insights
            self.insights_text = tk.Text(insights_frame, wrap=tk.WORD, font=('Segoe UI', 10))
            insights_scrollbar = ttk.Scrollbar(insights_frame, orient=tk.VERTICAL, command=self.insights_text.yview)
            self.insights_text.configure(yscrollcommand=insights_scrollbar.set)
            
            self.insights_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            insights_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def load_insights(self):
            """Load all insights and recommendations"""
            # Load summary
            summary = self.recommendations_engine.get_spending_insights_summary()
            
            self.total_label.config(text=f"Total Expenses: ${summary['total_expenses']:,.2f}")
            self.daily_avg_label.config(text=f"Daily Average: ${summary['average_daily']:,.2f}")
            self.top_category_label.config(text=f"Top Category: {summary['top_category'] or 'N/A'}")
            self.trend_label.config(text=f"Spending Trend: {summary['spending_trend'].title()}")
            
            if summary['forecast_30_days'] > 0:
                self.forecast_label.config(text=f"Forecast: ${summary['forecast_30_days']:,.2f}")
                confidence_percent = summary['confidence'] * 100
                self.confidence_label.config(text=f"Confidence: {confidence_percent:.1f}%")
            
            # Load recommendations
            recommendations = self.recommendations_engine.get_personalized_recommendations()
            
            for rec in recommendations:
                confidence_percent = f"{rec.get('confidence', 0)*100:.1f}%" if rec.get('confidence') else "N/A"
                
                self.rec_tree.insert('', 'end', values=(
                    rec['priority'].title(),
                    rec['title'][:40] + '...' if len(rec['title']) > 40 else rec['title'],
                    rec.get('category', 'General'),
                    confidence_percent
                ))
            
            # Load insights
            analyzer = ExpenseAnalyzer(self.db)
            insights = analyzer.analyze_spending_patterns()
            
            insights_text = ""
            for insight in insights:
                severity_emoji = {'high': '🚨', 'medium': '⚠️', 'low': '💡'}.get(insight.severity, '📊')
                
                insights_text += f"{severity_emoji} {insight.title}\n"
                insights_text += f"{insight.description}\n"
                
                if insight.action_items:
                    insights_text += "Action Items:\n"
                    for item in insight.action_items:
                        insights_text += f"• {item}\n"
                
                insights_text += "\n" + "="*50 + "\n\n"
            
            self.insights_text.insert(tk.END, insights_text or "No insights available. Add more expense data to get personalized insights!")
        
        def on_recommendation_select(self, event):
            """Handle recommendation selection"""
            selection = self.rec_tree.selection()
            if not selection:
                return
            
            item = self.rec_tree.item(selection[0])
            title = item['values'][1]
            
            # Find the full recommendation
            recommendations = self.recommendations_engine.get_personalized_recommendations()
            for rec in recommendations:
                if rec['title'].startswith(title.replace('...', '')):
                    # Display details
                    self.details_text.delete(1.0, tk.END)
                    self.details_text.insert(tk.END, f"Title: {rec['title']}\n\n")
                    self.details_text.insert(tk.END, f"Description: {rec['description']}\n\n")
                    
                    if rec.get('actions'):
                        self.details_text.insert(tk.END, "Suggested Actions:\n")
                        for action in rec['actions']:
                            self.details_text.insert(tk.END, f"• {action}\n")
                    
                    break
    
    return AIInsightsWindow
