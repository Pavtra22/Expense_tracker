"""
Enhanced Budget Management System with Smart Alerts
Features: Goal tracking, budget alerts, spending predictions, category budgets
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import json
from enum import Enum

class AlertLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

@dataclass
class BudgetAlert:
    budget_id: int
    category: str
    alert_level: AlertLevel
    title: str
    message: str
    current_spent: float
    budget_amount: float
    percentage_used: float
    days_remaining: int
    projected_overspend: Optional[float] = None
    recommendations: List[str] = None

@dataclass
class BudgetGoal:
    id: int
    category: str
    target_amount: float
    current_amount: float
    target_date: date
    progress_percentage: float
    is_achieved: bool
    days_remaining: int

class SmartBudgetManager:
    """Enhanced budget management with intelligent alerts and goal tracking"""
    
    def __init__(self, db):
        self.db = db
        self.alert_thresholds = {
            'warning': 75,  # 75% of budget used
            'critical': 90,  # 90% of budget used
            'over_budget': 100  # Over budget
        }
    
    def get_all_budgets(self) -> List[Dict]:
        """Get all active budgets with enhanced information"""
        if not hasattr(self.db, 'get_budgets'):
            return []
        
        budgets = self.db.get_budgets()
        enhanced_budgets = []
        
        for budget in budgets:
            status = self.db.get_budget_status(budget.id, budget.period)
            
            # Calculate additional metrics
            daily_average = self._calculate_daily_average(budget.id, budget.period)
            projected_spend = self._project_spending(budget.id, budget.period)
            days_remaining = self._get_days_remaining_in_period(budget.period)
            
            enhanced_budget = {
                'id': budget.id,
                'category': budget.category,
                'amount': budget.amount,
                'period': budget.period,
                'start_date': budget.start_date,
                'end_date': budget.end_date,
                'spent': status['spent'],
                'remaining': status['remaining'],
                'percentage': status['percentage'],
                'is_over_budget': status['is_over_budget'],
                'daily_average': daily_average,
                'projected_spend': projected_spend,
                'days_remaining': days_remaining,
                'alert_level': self._get_alert_level(status['percentage']),
                'recommendations': self._generate_budget_recommendations(budget, status)
            }
            
            enhanced_budgets.append(enhanced_budget)
        
        return enhanced_budgets
    
    def get_budget_alerts(self) -> List[BudgetAlert]:
        """Get all budget alerts with intelligent recommendations"""
        budgets = self.get_all_budgets()
        alerts = []
        
        for budget in budgets:
            if budget['percentage'] >= self.alert_thresholds['warning']:
                alert_level = self._get_alert_level(budget['percentage'])
                
                # Generate alert message
                if budget['is_over_budget']:
                    title = f"🚨 {budget['category']} Over Budget!"
                    message = f"You've exceeded your {budget['period']} budget by ${abs(budget['remaining']):.2f}"
                    recommendations = [
                        "Review recent expenses in this category",
                        "Consider reducing non-essential spending",
                        "Adjust budget for next period if needed"
                    ]
                elif budget['percentage'] >= self.alert_thresholds['critical']:
                    title = f"⚠️ {budget['category']} Budget Critical"
                    message = f"You've used {budget['percentage']:.0f}% of your {budget['period']} budget"
                    recommendations = [
                        "Monitor spending closely in this category",
                        "Consider temporary spending freeze",
                        "Look for ways to reduce costs"
                    ]
                else:
                    title = f"📊 {budget['category']} Budget Alert"
                    message = f"You've used {budget['percentage']:.0f}% of your {budget['period']} budget"
                    recommendations = [
                        "Track spending more carefully",
                        "Consider setting weekly limits",
                        "Review upcoming planned expenses"
                    ]
                
                # Calculate projected overspend
                projected_overspend = None
                if budget['projected_spend'] > budget['amount']:
                    projected_overspend = budget['projected_spend'] - budget['amount']
                
                alert = BudgetAlert(
                    budget_id=budget['id'],
                    category=budget['category'],
                    alert_level=alert_level,
                    title=title,
                    message=message,
                    current_spent=budget['spent'],
                    budget_amount=budget['amount'],
                    percentage_used=budget['percentage'],
                    days_remaining=budget['days_remaining'],
                    projected_overspend=projected_overspend,
                    recommendations=recommendations
                )
                
                alerts.append(alert)
        
        # Sort alerts by severity and percentage
        alert_priority = {AlertLevel.CRITICAL: 3, AlertLevel.WARNING: 2, AlertLevel.INFO: 1}
        alerts.sort(key=lambda x: (alert_priority[x.alert_level], -x.percentage_used), reverse=True)
        
        return alerts
    
    def get_spending_goals(self) -> List[BudgetGoal]:
        """Get spending reduction goals and targets"""
        budgets = self.get_all_budgets()
        goals = []
        
        for budget in budgets:
            # Create goal for next period
            next_period_start = self._get_next_period_start(budget['period'])
            target_amount = budget['amount'] * 0.9  # 10% reduction goal
            
            # Calculate current progress
            current_amount = budget['spent']
            progress_percentage = (current_amount / target_amount * 100) if target_amount > 0 else 0
            is_achieved = current_amount <= target_amount
            days_remaining = (next_period_start - date.today()).days
            
            goal = BudgetGoal(
                id=budget['id'],
                category=budget['category'],
                target_amount=target_amount,
                current_amount=current_amount,
                target_date=next_period_start,
                progress_percentage=progress_percentage,
                is_achieved=is_achieved,
                days_remaining=max(0, days_remaining)
            )
            
            goals.append(goal)
        
        return goals
    
    def get_budget_performance_analysis(self) -> Dict:
        """Get comprehensive budget performance analysis"""
        budgets = self.get_all_budgets()
        
        if not budgets:
            return {}
        
        # Overall statistics
        total_budgeted = sum(b['amount'] for b in budgets)
        total_spent = sum(b['spent'] for b in budgets)
        total_remaining = sum(b['remaining'] for b in budgets)
        overall_percentage = (total_spent / total_budgeted * 100) if total_budgeted > 0 else 0
        
        # Category analysis
        over_budget_categories = [b for b in budgets if b['is_over_budget']]
        warning_categories = [b for b in budgets if b['percentage'] >= self.alert_thresholds['warning']]
        
        # Spending velocity analysis
        velocity_analysis = self._analyze_spending_velocity(budgets)
        
        # Predictions
        predictions = self._predict_month_end_status(budgets)
        
        return {
            'overall': {
                'total_budgeted': total_budgeted,
                'total_spent': total_spent,
                'total_remaining': total_remaining,
                'percentage_used': overall_percentage,
                'is_over_budget': total_spent > total_budgeted
            },
            'categories': {
                'total_categories': len(budgets),
                'over_budget_count': len(over_budget_categories),
                'warning_count': len(warning_categories),
                'on_track_count': len(budgets) - len(warning_categories)
            },
            'velocity': velocity_analysis,
            'predictions': predictions,
            'alerts_count': len(self.get_budget_alerts())
        }
    
    def create_budget_recommendation(self, category: str, period: str = 'monthly') -> Dict:
        """Create intelligent budget recommendation based on spending history"""
        # Get spending history for category
        category_id = self.db.get_category_id_by_name(category)
        if not category_id:
            return {}
        
        # Get last 3 months of data
        end_date = date.today()
        start_date = end_date - timedelta(days=90)
        
        expenses_df = self.db.get_expenses(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d'),
            category_id
        )
        
        if expenses_df.empty:
            return {
                'recommended_budget': 500,  # Default recommendation
                'confidence': 'low',
                'reasoning': 'No spending history available'
            }
        
        # Calculate monthly average
        expenses_df['date'] = pd.to_datetime(expenses_df['date'])
        monthly_spending = expenses_df.groupby(expenses_df['date'].dt.to_period('M'))['amount'].sum()
        
        if len(monthly_spending) == 0:
            return {
                'recommended_budget': 500,
                'confidence': 'low',
                'reasoning': 'Insufficient spending history'
            }
        
        avg_spending = monthly_spending.mean()
        max_spending = monthly_spending.max()
        min_spending = monthly_spending.min()
        
        # Calculate recommendation
        if len(monthly_spending) >= 3:
            # Use 90th percentile for recommendation
            recommended_budget = np.percentile(monthly_spending, 90)
            confidence = 'high'
            reasoning = f"Based on {len(monthly_spending)} months of data"
        elif len(monthly_spending) >= 2:
            recommended_budget = avg_spending * 1.1  # 10% buffer
            confidence = 'medium'
            reasoning = "Based on limited spending history"
        else:
            recommended_budget = max_spending * 1.2  # 20% buffer
            confidence = 'low'
            reasoning = "Based on single month of data"
        
        return {
            'recommended_budget': round(recommended_budget, 2),
            'confidence': confidence,
            'reasoning': reasoning,
            'average_spending': round(avg_spending, 2),
            'max_spending': round(max_spending, 2),
            'min_spending': round(min_spending, 2),
            'data_points': len(monthly_spending)
        }
    
    def _calculate_daily_average(self, budget_id: int, period: str) -> float:
        """Calculate daily average spending for budget category"""
        if period == 'monthly':
            days = 30
        elif period == 'weekly':
            days = 7
        elif period == 'yearly':
            days = 365
        else:
            days = 30
        
        # Get current period expenses
        start_date = self._get_period_start(period)
        expenses_df = self.db.get_expenses(start_date.strftime('%Y-%m-%d'))
        
        if expenses_df.empty:
            return 0.0
        
        total_spent = expenses_df['amount'].sum()
        days_elapsed = (date.today() - start_date).days + 1
        
        return total_spent / days_elapsed if days_elapsed > 0 else 0.0
    
    def _project_spending(self, budget_id: int, period: str) -> float:
        """Project total spending for the period based on current trend"""
        daily_average = self._calculate_daily_average(budget_id, period)
        days_remaining = self._get_days_remaining_in_period(period)
        
        # Get current spent amount
        budgets = self.db.get_budgets(budget_id)
        if not budgets:
            return 0.0
        
        budget = budgets[0]
        status = self.db.get_budget_status(budget.id, period)
        current_spent = status['spent']
        
        # Project future spending
        projected_future = daily_average * days_remaining
        
        return current_spent + projected_future
    
    def _get_alert_level(self, percentage: float) -> AlertLevel:
        """Determine alert level based on percentage used"""
        if percentage >= self.alert_thresholds['over_budget']:
            return AlertLevel.CRITICAL
        elif percentage >= self.alert_thresholds['critical']:
            return AlertLevel.CRITICAL
        elif percentage >= self.alert_thresholds['warning']:
            return AlertLevel.WARNING
        else:
            return AlertLevel.INFO
    
    def _get_period_start(self, period: str) -> date:
        """Get the start date of current period"""
        today = date.today()
        
        if period == 'monthly':
            return date(today.year, today.month, 1)
        elif period == 'weekly':
            # Get Monday of current week
            days_since_monday = today.weekday()
            return today - timedelta(days=days_since_monday)
        elif period == 'yearly':
            return date(today.year, 1, 1)
        else:
            return today - timedelta(days=30)
    
    def _get_days_remaining_in_period(self, period: str) -> int:
        """Get days remaining in current period"""
        today = date.today()
        
        if period == 'monthly':
            # Get last day of current month
            if today.month == 12:
                last_day = date(today.year + 1, 1, 1) - timedelta(days=1)
            else:
                last_day = date(today.year, today.month + 1, 1) - timedelta(days=1)
            return (last_day - today).days + 1
        elif period == 'weekly':
            # Get Sunday of current week
            days_until_sunday = 6 - today.weekday()
            return days_until_sunday + 1
        elif period == 'yearly':
            # Get last day of current year
            last_day = date(today.year, 12, 31)
            return (last_day - today).days + 1
        else:
            return 30 - (today.day % 30)
    
    def _get_next_period_start(self, period: str) -> date:
        """Get start date of next period"""
        today = date.today()
        
        if period == 'monthly':
            if today.month == 12:
                return date(today.year + 1, 1, 1)
            else:
                return date(today.year, today.month + 1, 1)
        elif period == 'weekly':
            days_until_monday = (7 - today.weekday()) % 7
            if days_until_monday == 0:
                days_until_monday = 7
            return today + timedelta(days=days_until_monday)
        elif period == 'yearly':
            return date(today.year + 1, 1, 1)
        else:
            return today + timedelta(days=30)
    
    def _analyze_spending_velocity(self, budgets: List[Dict]) -> Dict:
        """Analyze spending velocity and trends"""
        total_daily_avg = sum(b['daily_average'] for b in budgets)
        
        # Find fastest and slowest spending categories
        fastest_category = max(budgets, key=lambda x: x['daily_average']) if budgets else None
        slowest_category = min(budgets, key=lambda x: x['daily_average']) if budgets else None
        
        return {
            'total_daily_average': total_daily_avg,
            'fastest_spending': fastest_category['category'] if fastest_category else None,
            'fastest_amount': fastest_category['daily_average'] if fastest_category else 0,
            'slowest_spending': slowest_category['category'] if slowest_category else None,
            'slowest_amount': slowest_category['daily_average'] if slowest_category else 0
        }
    
    def _predict_month_end_status(self, budgets: List[Dict]) -> Dict:
        """Predict budget status at end of month"""
        predictions = []
        
        for budget in budgets:
            projected_spend = budget['projected_spend']
            budget_amount = budget['amount']
            
            if projected_spend > budget_amount:
                overspend = projected_spend - budget_amount
                prediction = "over_budget"
            elif projected_spend > budget_amount * 0.9:
                prediction = "at_risk"
            else:
                prediction = "on_track"
            
            predictions.append({
                'category': budget['category'],
                'prediction': prediction,
                'projected_spend': projected_spend,
                'overspend': max(0, projected_spend - budget_amount)
            })
        
        over_budget_count = len([p for p in predictions if p['prediction'] == 'over_budget'])
        at_risk_count = len([p for p in predictions if p['prediction'] == 'at_risk'])
        on_track_count = len([p for p in predictions if p['prediction'] == 'on_track'])
        
        return {
            'predictions': predictions,
            'summary': {
                'over_budget_count': over_budget_count,
                'at_risk_count': at_risk_count,
                'on_track_count': on_track_count
            }
        }
    
    def _generate_budget_recommendations(self, budget, status: Dict) -> List[str]:
        """Generate intelligent recommendations for budget management"""
        recommendations = []
        
        if status['is_over_budget']:
            recommendations.extend([
                "Immediate action required - budget exceeded",
                "Review all expenses in this category",
                "Consider temporary spending freeze",
                "Adjust next period's budget"
            ])
        elif status['percentage'] >= 90:
            recommendations.extend([
                "Critical level reached - monitor closely",
                "Avoid non-essential expenses",
                "Look for cost-saving opportunities"
            ])
        elif status['percentage'] >= 75:
            recommendations.extend([
                "Warning level - track spending carefully",
                "Set weekly spending limits",
                "Review upcoming planned expenses"
            ])
        else:
            recommendations.extend([
                "Budget on track - maintain current spending pace",
                "Consider saving excess for future periods"
            ])
        
        return recommendations


def create_streamlit_budget_dashboard():
    """Create Streamlit dashboard for budget management"""
    import streamlit as st
    
    @st.cache_resource
    def get_budget_manager():
        from database_optimized import OptimizedExpenseDatabase
        db = OptimizedExpenseDatabase()
        return SmartBudgetManager(db)
    
    budget_manager = get_budget_manager()
    
    st.header("🎯 Enhanced Budget Management")
    
    # Get budget data
    budgets = budget_manager.get_all_budgets()
    alerts = budget_manager.get_budget_alerts()
    performance = budget_manager.get_budget_performance_analysis()
    
    # Overall performance metrics
    if performance:
        st.subheader("📊 Overall Performance")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Budget", 
                f"${performance['overall']['total_budgeted']:,.2f}",
                delta=f"{performance['overall']['percentage_used']:.1f}% used"
            )
        
        with col2:
            st.metric(
                "Total Spent", 
                f"${performance['overall']['total_spent']:,.2f}",
                delta=f"${performance['overall']['total_remaining']:,.2f} remaining"
            )
        
        with col3:
            st.metric(
                "Categories", 
                performance['categories']['total_categories'],
                delta=f"{performance['categories']['on_track_count']} on track"
            )
        
        with col4:
            st.metric(
                "Alerts", 
                performance['alerts_count'],
                delta=f"{performance['categories']['over_budget_count']} over budget"
            )
    
    # Budget alerts
    if alerts:
        st.subheader("🚨 Budget Alerts")
        
        for alert in alerts:
            if alert.alert_level == AlertLevel.CRITICAL:
                st.error(f"**{alert.title}**\n{alert.message}")
            elif alert.alert_level == AlertLevel.WARNING:
                st.warning(f"**{alert.title}**\n{alert.message}")
            else:
                st.info(f"**{alert.title}**\n{alert.message}")
            
            if alert.recommendations:
                with st.expander("Recommendations"):
                    for rec in alert.recommendations:
                        st.write(f"• {rec}")
            
            if alert.projected_overspend:
                st.write(f"⚠️ Projected overspend: ${alert.projected_overspend:.2f}")
            
            st.divider()
    
    # Budget details
    if budgets:
        st.subheader("📋 Budget Details")
        
        for budget in budgets:
            with st.expander(f"{budget['category']} - ${budget['amount']:.2f} ({budget['period']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Budget:** ${budget['amount']:.2f}")
                    st.write(f"**Spent:** ${budget['spent']:.2f}")
                    st.write(f"**Remaining:** ${budget['remaining']:.2f}")
                    st.write(f"**Percentage Used:** {budget['percentage']:.1f}%")
                
                with col2:
                    st.write(f"**Daily Average:** ${budget['daily_average']:.2f}")
                    st.write(f"**Days Remaining:** {budget['days_remaining']}")
                    st.write(f"**Projected Spend:** ${budget['projected_spend']:.2f}")
                    
                    # Progress bar
                    progress = min(budget['percentage'] / 100, 1.0)
                    color = "red" if budget['is_over_budget'] else "orange" if progress > 0.8 else "green"
                    st.progress(progress)
                
                # Recommendations
                if budget['recommendations']:
                    st.write("**Recommendations:**")
                    for rec in budget['recommendations']:
                        st.write(f"• {rec}")
    
    # Budget recommendations
    st.subheader("💡 Budget Recommendations")
    
    categories = [cat['name'] for cat in budget_manager.db.get_categories()]
    selected_category = st.selectbox("Select category for budget recommendation", categories)
    
    if st.button("Get Recommendation"):
        recommendation = budget_manager.create_budget_recommendation(selected_category)
        
        if recommendation:
            st.success(f"**Recommended Budget:** ${recommendation['recommended_budget']:.2f}")
            st.write(f"**Confidence:** {recommendation['confidence'].title()}")
            st.write(f"**Reasoning:** {recommendation['reasoning']}")
            
            if 'average_spending' in recommendation:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Average", f"${recommendation['average_spending']:.2f}")
                with col2:
                    st.metric("Maximum", f"${recommendation['max_spending']:.2f}")
                with col3:
                    st.metric("Minimum", f"${recommendation['min_spending']:.2f}")
    
    # Spending predictions
    if performance and 'predictions' in performance:
        st.subheader("🔮 Month-End Predictions")
        
        predictions = performance['predictions']['summary']
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("On Track", predictions['on_track_count'])
        with col2:
            st.metric("At Risk", predictions['at_risk_count'])
        with col3:
            st.metric("Over Budget", predictions['over_budget_count'])
        
        # Detailed predictions
        for pred in performance['predictions']['predictions']:
            if pred['prediction'] == 'over_budget':
                st.error(f"🚨 {pred['category']}: Projected to overspend by ${pred['overspend']:.2f}")
            elif pred['prediction'] == 'at_risk':
                st.warning(f"⚠️ {pred['category']}: At risk of overspending")
            else:
                st.success(f"✅ {pred['category']}: On track")
