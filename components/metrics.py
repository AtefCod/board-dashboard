"""
Metrics calculations for financial analysis and portfolio health.
"""

import pandas as pd


def calculate_portfolio_metrics(df):
    """
    Calculate key financial metrics for the entire portfolio.
    
    Args:
        df (pandas.DataFrame): Master dataframe with all project data
        
    Returns:
        dict: Dictionary of calculated metrics
    """
    
    metrics = {}
    
    # Revenue metrics - Use 'Revised Contract Total'
    if 'Revised Contract Total' in df.columns:
        metrics['total_revenue'] = df['Revised Contract Total'].sum()
    else:
        metrics['total_revenue'] = 0
    
    # Cost metrics - Use 'Cost To Date Total'
    if 'Cost To Date Total' in df.columns:
        metrics['total_cost'] = df['Cost To Date Total'].sum()
    else:
        metrics['total_cost'] = 0
    
    # Invoice metrics - Track what's been billed
    if 'Prime Invoice Total' in df.columns:
        metrics['total_invoiced'] = df['Prime Invoice Total'].sum()
    else:
        metrics['total_invoiced'] = 0
    
    # Cash flow - Use 'Cash Flow Total' if available, otherwise calculate
    if 'Cash Flow Total' in df.columns:
        metrics['net_cash_flow'] = df['Cash Flow Total'].sum()
    else:
        metrics['net_cash_flow'] = metrics['total_invoiced'] - metrics['total_cost']
    
    # Calculate variances as percentages
    if metrics['total_revenue'] > 0:
        metrics['cost_to_revenue_ratio'] = (metrics['total_cost'] / metrics['total_revenue']) * 100
        metrics['revenue_variance'] = ((metrics['total_revenue'] - metrics['total_cost']) / metrics['total_revenue']) * 100
    else:
        metrics['cost_to_revenue_ratio'] = 0
        metrics['revenue_variance'] = 0
    
    metrics['cost_variance'] = ((metrics['total_cost'] - metrics['total_revenue']) / metrics['total_revenue'] * 100) if metrics['total_revenue'] > 0 else 0
    
    # Portfolio health score (0-100)
    # Based on cost to revenue ratio and cash flow position
    if metrics['total_revenue'] > 0:
        cost_ratio = metrics['total_cost'] / metrics['total_revenue']
        
        # Ideal ratio is around 0.7-0.8 (20-30% margin)
        if cost_ratio <= 0.65:
            health_score = 100
        elif cost_ratio <= 0.75:
            health_score = 95 - ((cost_ratio - 0.65) / 0.1 * 5)
        elif cost_ratio <= 0.85:
            health_score = 90 - ((cost_ratio - 0.75) / 0.1 * 15)
        elif cost_ratio <= 0.95:
            health_score = 75 - ((cost_ratio - 0.85) / 0.1 * 25)
        else:
            health_score = max(30, 50 - ((cost_ratio - 0.95) / 0.05 * 20))
        
        # Adjust for negative cash flow
        if metrics['net_cash_flow'] < 0:
            health_score = max(30, health_score - 15)
    else:
        health_score = 50
    
    metrics['portfolio_health'] = max(0, min(100, int(health_score)))
    
    # Count of projects
    if 'Prime Contract #' in df.columns:
        metrics['num_projects'] = df['Prime Contract #'].nunique()
    elif 'ProjectID' in df.columns:
        metrics['num_projects'] = df['ProjectID'].nunique()
    else:
        metrics['num_projects'] = 0
    
    # Count of cost codes
    if 'Job Cost Code Description' in df.columns:
        metrics['num_cost_codes'] = df['Job Cost Code Description'].nunique()
    else:
        metrics['num_cost_codes'] = 0
    
    return metrics


def calculate_project_metrics(df, project_id):
    """
    Calculate metrics for a specific project.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        project_id: Project identifier
        
    Returns:
        dict: Project-specific metrics
    """
    
    project_data = df[df['Prime Contract #'] == project_id]
    
    metrics = {
        'project_id': project_id,
    }
    
    # Revenue
    if 'Revised Contract Total' in project_data.columns and len(project_data) > 0:
        metrics['revenue'] = project_data['Revised Contract Total'].iloc[0]
    else:
        metrics['revenue'] = 0
    
    # Cost
    if 'Cost To Date Total' in project_data.columns:
        metrics['cost_to_date'] = project_data['Cost To Date Total'].sum()
    else:
        metrics['cost_to_date'] = 0
    
    # Cash Flow
    if 'Cash Flow Total' in project_data.columns:
        metrics['cash_flow'] = project_data['Cash Flow Total'].sum()
    else:
        metrics['cash_flow'] = metrics['revenue'] - metrics['cost_to_date']
    
    # Percentage complete (estimated from cost to revenue ratio)
    if metrics['revenue'] > 0:
        metrics['percent_complete'] = min(100, int((metrics['cost_to_date'] / metrics['revenue']) * 100))
    else:
        metrics['percent_complete'] = 0
    
    # Remaining budget
    metrics['remaining_budget'] = max(0, metrics['revenue'] - metrics['cost_to_date'])
    
    # Cost overrun
    metrics['overrun'] = max(0, metrics['cost_to_date'] - metrics['revenue'])
    
    # Status
    if metrics['cash_flow'] < 0:
        metrics['status'] = 'At Risk'
    elif metrics['overrun'] > 0:
        metrics['status'] = 'Over Budget'
    elif metrics['percent_complete'] > 90:
        metrics['status'] = 'Near Completion'
    else:
        metrics['status'] = 'On Track'
    
    return metrics


def calculate_cost_code_metrics(df, project_id, cost_code):
    """
    Calculate metrics for a specific cost code within a project.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        project_id: Project identifier
        cost_code (str): Job Cost Code Description
        
    Returns:
        dict: Cost code-specific metrics
    """
    
    data = df[
        (df['Prime Contract #'] == project_id) &
        (df['Job Cost Code Description'] == cost_code)
    ]
    
    metrics = {
        'project_id': project_id,
        'cost_code': cost_code,
    }
    
    if len(data) == 0:
        metrics['cost'] = 0
        metrics['cash_flow'] = 0
        return metrics
    
    if 'Cost To Date Total' in data.columns:
        metrics['cost'] = data['Cost To Date Total'].sum()
    else:
        metrics['cost'] = 0
    
    if 'Cash Flow Total' in data.columns:
        metrics['cash_flow'] = data['Cash Flow Total'].sum()
    else:
        metrics['cash_flow'] = 0
    
    return metrics


def identify_risk_areas(df):
    """
    Identify projects and cost codes with financial risks.
    Specifically flags negative cash flow (no invoices yet) and cost overruns.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        
    Returns:
        dict: Risk assessment with categorized risks
    """
    
    risks = {
        'negative_cash_flow': [],
        'cost_overruns': [],
        'high_burn_rate': []
    }
    
    if df.empty:
        return risks
    
    # Negative cash flow - Flag cost codes where invoices < costs
    if 'Cash Flow Total' in df.columns:
        negative = df[df['Cash Flow Total'] < -100]  # Threshold to ignore rounding errors
        for _, row in negative.iterrows():
            risks['negative_cash_flow'].append({
                'project': row.get('Prime Contract #', row.get('ProjectID', 'Unknown')),
                'cost_code': row.get('Job Cost Code Description', 'Unknown'),
                'cash_flow': row['Cash Flow Total']
            })
        
        # Sort by worst cash flow first
        risks['negative_cash_flow'] = sorted(risks['negative_cash_flow'], 
                                             key=lambda x: x['cash_flow'])
    
    # Cost overruns (where cost to date exceeds contract total)
    if 'Revised Contract Total' in df.columns and 'Cost To Date Total' in df.columns:
        df_temp = df.copy()
        df_temp['Overrun'] = df_temp['Cost To Date Total'] - df_temp['Revised Contract Total']
        overruns = df_temp[df_temp['Overrun'] > 0]
        
        for _, row in overruns.iterrows():
            overage = row.get('Overrun', 0)
            if overage > 0:
                risks['cost_overruns'].append({
                    'project': row.get('Prime Contract #', row.get('ProjectID', 'Unknown')),
                    'cost_code': row.get('Job Cost Code Description', 'Unknown'),
                    'overage_amount': overage
                })
        
        # Sort by largest overrun first
        risks['cost_overruns'] = sorted(risks['cost_overruns'],
                                       key=lambda x: x['overage_amount'],
                                       reverse=True)
    
    return risks
