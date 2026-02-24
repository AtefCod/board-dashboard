"""
Chart and visualization creation using Plotly.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def create_cost_breakdown_chart(data):
    """
    Create a horizontal bar chart showing cost breakdown.
    
    Args:
        data (pandas.Series or dict): Cost data indexed by category
        
    Returns:
        plotly.graph_objects.Figure: Plotly figure
    """
    
    if isinstance(data, pd.Series):
        data_dict = data.to_dict()
    else:
        data_dict = data
    
    fig = go.Figure(data=[
        go.Bar(
            y=list(data_dict.keys()),
            x=list(data_dict.values()),
            orientation='h',
            marker=dict(color='#1f77b4')
        )
    ])
    
    fig.update_layout(
        title='Cost to Date by Category',
        xaxis_title='Cost ($)',
        yaxis_title='Category',
        hovermode='closest',
        height=400
    )
    
    return fig


def create_budget_vs_actual_chart(df):
    """
    Create a grouped bar chart comparing budget vs actual costs.
    
    Args:
        df (pandas.DataFrame): Data with columns for project, budget, and actual
        
    Returns:
        plotly.graph_objects.Figure: Plotly figure
    """
    
    # Rename columns for consistency
    df_plot = df.copy()
    if 'Revised Contract Total' in df_plot.columns:
        df_plot.rename(columns={'Revised Contract Total': 'Budget'}, inplace=True)
    if 'Cost To Date Total' in df_plot.columns:
        df_plot.rename(columns={'Cost To Date Total': 'Actual'}, inplace=True)
    
    fig = go.Figure(data=[
        go.Bar(name='Budget', x=df_plot['Prime Contract #'], y=df_plot.get('Budget', []), marker_color='#1f77b4'),
        go.Bar(name='Actual', x=df_plot['Prime Contract #'], y=df_plot.get('Actual', []), marker_color='#ff7f0e')
    ])
    
    fig.update_layout(
        title='Budget vs Actual Cost by Project',
        xaxis_title='Project',
        yaxis_title='Amount ($)',
        barmode='group',
        hovermode='x unified',
        height=400
    )
    
    return fig


def create_cash_flow_chart(df):
    """
    Create a line chart showing cash flow trends.
    
    Args:
        df (pandas.DataFrame): Data with date and cash flow columns
        
    Returns:
        plotly.graph_objects.Figure: Plotly figure
    """
    
    fig = px.line(
        df,
        title='Cash Flow Trend',
        markers=True
    )
    
    fig.update_layout(
        xaxis_title='Date',
        yaxis_title='Cash Flow ($)',
        hovermode='x unified',
        height=400
    )
    
    return fig


def create_project_health_gauge(health_score):
    """
    Create a gauge chart showing portfolio health.
    
    Args:
        health_score (int): Score from 0-100
        
    Returns:
        plotly.graph_objects.Figure: Plotly gauge figure
    """
    
    fig = go.Figure(go.Indicator(
        mode='gauge+number+delta',
        value=health_score,
        title={'text': 'Portfolio Health Score'},
        delta={'reference': 80},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': 'darkblue'},
            'steps': [
                {'range': [0, 40], 'color': '#ff6b6b'},
                {'range': [40, 70], 'color': '#ffd93d'},
                {'range': [70, 100], 'color': '#6bcf7f'}
            ],
            'threshold': {
                'line': {'color': 'red', 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=400)
    return fig


def create_project_comparison_chart(projects_data):
    """
    Create a comparison chart for multiple projects.
    
    Args:
        projects_data (pandas.DataFrame): Project comparison data
        
    Returns:
        plotly.graph_objects.Figure: Plotly figure
    """
    
    fig = px.bar(
        projects_data,
        x='Prime Contract #',
        y=['Revised Contract Total', 'Cost To Date Total'],
        barmode='group',
        title='Project-wise Budget vs Cost Comparison',
        labels={'value': 'Amount ($)', 'variable': 'Type'}
    )
    
    fig.update_layout(
        hovermode='x unified',
        height=400
    )
    
    return fig


def create_cash_flow_waterfall(df):
    """
    Create a waterfall chart showing cash flow breakdown.
    
    Args:
        df (pandas.DataFrame): Data with revenue, costs, and cash flow
        
    Returns:
        plotly.graph_objects.Figure: Plotly waterfall figure
    """
    
    total_revenue = df['Revised Contract Total'].sum() if 'Revised Contract Total' in df.columns else 0
    total_cost = df['Cost To Date Total'].sum() if 'Cost To Date Total' in df.columns else 0
    net_cash = total_revenue - total_cost
    
    fig = go.Figure(go.Waterfall(
        name='Cash Flow',
        orientation='v',
        x=['Revenue', 'Costs', 'Net Cash Flow'],
        textposition='outside',
        y=[total_revenue, -total_cost, net_cash],
        connector={'line': {'color': 'rgba(63, 63, 63, 0.2)'}},
        decreasing={'marker': {'color': '#ff6b6b'}},
        increasing={'marker': {'color': '#6bcf7f'}}
    ))
    
    fig.update_layout(
        title='Portfolio Cash Flow Waterfall',
        yaxis_title='Amount ($)',
        height=400
    )
    
    return fig
