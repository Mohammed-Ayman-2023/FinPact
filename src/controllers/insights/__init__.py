"""Insights domain: dashboard, spending analytics (FR-18) and spending trends (FR-19)."""
from controllers.insights.fr18_spending_analytics_controller import analytics_bp
from controllers.insights.dashboard_controller import dashboard_bp
from controllers.insights.fr19_spending_trends_controller import trends_bp

BLUEPRINTS = (dashboard_bp, analytics_bp, trends_bp)
