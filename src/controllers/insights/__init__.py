"""Insights domain: dashboard (FR-03), spending analytics (FR-18) and trends (FR-19)."""
from controllers.insights.analytics import analytics_bp
from controllers.insights.dashboard import dashboard_bp
from controllers.insights.trends import trends_bp

BLUEPRINTS = (dashboard_bp, analytics_bp, trends_bp)
