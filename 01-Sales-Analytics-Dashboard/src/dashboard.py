"""
Interactive Sales Dashboard
Built with Plotly Dash
"""

import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from analytics import SalesAnalytics

# Load processed data
print("Loading data...")
df = pd.read_csv('data/processed/sales_processed.csv', parse_dates=['date'])
analytics = SalesAnalytics(df)

# Initialize Dash app with Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Sales Analytics Dashboard"

# Color scheme
COLORS = {
    'primary': '#667eea',
    'secondary': '#764ba2',
    'success': '#28a745',
    'warning': '#ffc107',
    'danger': '#dc3545',
    'info': '#17a2b8',
    'background': '#f8f9fa'
}

# Get filter options
regions = ['All'] + sorted(df['region'].unique().tolist())
categories = ['All'] + sorted(df['category'].unique().tolist())
date_range = [df['date'].min().strftime('%Y-%m-%d'), df['date'].max().strftime('%Y-%m-%d')]

# Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("Sales Analytics Dashboard", className="text-center mt-4 mb-2",
                   style={'color': COLORS['primary'], 'font-weight': 'bold'}),
            html.P("Real-time insights into sales performance and trends",
                  className="text-center text-muted mb-4")
        ])
    ]),

    # Filters
    dbc.Row([
        dbc.Col([
            html.Label("Date Range", style={'font-weight': 'bold'}),
            dcc.DatePickerRange(
                id='date-range',
                start_date=date_range[0],
                end_date=date_range[1],
                display_format='YYYY-MM-DD',
                style={'width': '100%'}
            )
        ], md=4),
        dbc.Col([
            html.Label("Region", style={'font-weight': 'bold'}),
            dcc.Dropdown(
                id='region-filter',
                options=[{'label': r, 'value': r} for r in regions],
                value='All',
                clearable=False
            )
        ], md=4),
        dbc.Col([
            html.Label("Category", style={'font-weight': 'bold'}),
            dcc.Dropdown(
                id='category-filter',
                options=[{'label': c, 'value': c} for c in categories],
                value='All',
                clearable=False
            )
        ], md=4)
    ], className="mb-4"),

    # KPI Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Total Revenue", className="text-muted mb-2"),
                    html.H3(id='kpi-revenue', className="text-primary font-weight-bold"),
                    html.P(id='kpi-revenue-change', className="mb-0")
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Total Orders", className="text-muted mb-2"),
                    html.H3(id='kpi-orders', className="text-success font-weight-bold"),
                    html.P(id='kpi-orders-count', className="mb-0")
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Avg Order Value", className="text-muted mb-2"),
                    html.H3(id='kpi-aov', className="text-info font-weight-bold"),
                    html.P(id='kpi-aov-value', className="mb-0")
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Profit Margin", className="text-muted mb-2"),
                    html.H3(id='kpi-margin', className="text-warning font-weight-bold"),
                    html.P(id='kpi-margin-value', className="mb-0")
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=3)
    ], className="mb-4"),

    # Charts Row 1
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Revenue Trend", className="mb-0")),
                dbc.CardBody([
                    dcc.Graph(id='revenue-trend-chart')
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=8),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Revenue by Category", className="mb-0")),
                dbc.CardBody([
                    dcc.Graph(id='category-pie-chart')
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=4)
    ], className="mb-4"),

    # Charts Row 2
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Regional Performance", className="mb-0")),
                dbc.CardBody([
                    dcc.Graph(id='regional-bar-chart')
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("Top 10 Products", className="mb-0")),
                dbc.CardBody([
                    dcc.Graph(id='top-products-chart')
                ])
            ], style={'box-shadow': '0 2px 4px rgba(0,0,0,0.1)'})
        ], md=6)
    ], className="mb-4"),

    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P("Built by Vennela Singireddy | Data Analytics Portfolio Project",
                  className="text-center text-muted mb-4")
        ])
    ])

], fluid=True, style={'backgroundColor': COLORS['background']})


# Callbacks
@app.callback(
    [
        Output('kpi-revenue', 'children'),
        Output('kpi-revenue-change', 'children'),
        Output('kpi-orders', 'children'),
        Output('kpi-orders-count', 'children'),
        Output('kpi-aov', 'children'),
        Output('kpi-aov-value', 'children'),
        Output('kpi-margin', 'children'),
        Output('kpi-margin-value', 'children'),
        Output('revenue-trend-chart', 'figure'),
        Output('category-pie-chart', 'figure'),
        Output('regional-bar-chart', 'figure'),
        Output('top-products-chart', 'figure')
    ],
    [
        Input('date-range', 'start_date'),
        Input('date-range', 'end_date'),
        Input('region-filter', 'value'),
        Input('category-filter', 'value')
    ]
)
def update_dashboard(start_date, end_date, region, category):
    # Filter data
    df_filtered = df.copy()
    if start_date:
        df_filtered = df_filtered[df_filtered['date'] >= pd.to_datetime(start_date)]
    if end_date:
        df_filtered = df_filtered[df_filtered['date'] <= pd.to_datetime(end_date)]
    if region != 'All':
        df_filtered = df_filtered[df_filtered['region'] == region]
    if category != 'All':
        df_filtered = df_filtered[df_filtered['category'] == category]

    # Calculate KPIs
    filtered_analytics = SalesAnalytics(df_filtered)
    kpis = filtered_analytics.calculate_kpis()

    # KPI values
    kpi_revenue = f"${kpis['total_revenue']:,.0f}"
    kpi_revenue_change = f"{kpis['total_orders']:,} transactions"
    kpi_orders = f"{kpis['total_orders']:,}"
    kpi_orders_count = f"{kpis['total_customers']:,} unique customers"
    kpi_aov = f"${kpis['avg_order_value']:,.2f}"
    kpi_aov_value = f"${kpis['revenue_per_customer']:,.2f} per customer"
    kpi_margin = f"{kpis['avg_profit_margin']:.1f}%"
    kpi_margin_value = f"${kpis['total_profit']:,.0f} total profit"

    # Revenue Trend Chart
    daily_trend = df_filtered.groupby('date')['total_amount'].sum().reset_index()
    fig_trend = px.line(
        daily_trend, x='date', y='total_amount',
        labels={'date': 'Date', 'total_amount': 'Revenue'},
        title=''
    )
    fig_trend.update_traces(line_color=COLORS['primary'], line_width=2)
    fig_trend.update_layout(
        plot_bgcolor='white',
        hovermode='x unified',
        showlegend=False
    )

    # Category Pie Chart
    category_data = df_filtered.groupby('category')['total_amount'].sum().reset_index()
    fig_category = px.pie(
        category_data, values='total_amount', names='category',
        title='',
        hole=0.4
    )
    fig_category.update_traces(textposition='inside', textinfo='percent+label')

    # Regional Bar Chart
    regional_data = df_filtered.groupby('region').agg({
        'total_amount': 'sum',
        'profit': 'sum'
    }).reset_index()
    regional_data = regional_data.sort_values('total_amount', ascending=True)

    fig_regional = go.Figure()
    fig_regional.add_trace(go.Bar(
        y=regional_data['region'],
        x=regional_data['total_amount'],
        name='Revenue',
        orientation='h',
        marker_color=COLORS['primary']
    ))
    fig_regional.update_layout(
        plot_bgcolor='white',
        xaxis_title='Revenue ($)',
        yaxis_title='Region',
        showlegend=False
    )

    # Top Products Chart
    top_products = df_filtered.groupby('product_name')['total_amount'].sum().nlargest(10).reset_index()
    top_products = top_products.sort_values('total_amount', ascending=True)

    fig_products = go.Figure()
    fig_products.add_trace(go.Bar(
        y=top_products['product_name'],
        x=top_products['total_amount'],
        orientation='h',
        marker_color=COLORS['secondary']
    ))
    fig_products.update_layout(
        plot_bgcolor='white',
        xaxis_title='Revenue ($)',
        yaxis_title='Product',
        showlegend=False
    )

    return (
        kpi_revenue, kpi_revenue_change,
        kpi_orders, kpi_orders_count,
        kpi_aov, kpi_aov_value,
        kpi_margin, kpi_margin_value,
        fig_trend, fig_category, fig_regional, fig_products
    )


if __name__ == '__main__':
    import os

    print("\n" + "=" * 60)
    print("Sales Analytics Dashboard")
    print("=" * 60)
    print("\nStarting server...")

    port = int(os.environ.get('PORT', 8050))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'

    print(f"Dashboard will be available at: http://0.0.0.0:{port}")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60 + "\n")

    app.run_server(debug=debug, host='0.0.0.0', port=port)
