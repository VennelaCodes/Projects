"""
Sales Analytics Module
KPI calculations and statistical analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class SalesAnalytics:
    """Analytical functions for sales data"""

    def __init__(self, df):
        """
        Initialize analytics

        Parameters:
        -----------
        df : pd.DataFrame
            Processed sales data
        """
        self.df = df

    def calculate_kpis(self, start_date=None, end_date=None, region=None, category=None):
        """
        Calculate key performance indicators

        Parameters:
        -----------
        start_date : str, optional
            Filter start date
        end_date : str, optional
            Filter end date
        region : str, optional
            Filter by region
        category : str, optional
            Filter by category

        Returns:
        --------
        dict
            Dictionary of KPIs
        """
        # Apply filters
        df_filtered = self.df.copy()

        if start_date:
            df_filtered = df_filtered[df_filtered['date'] >= pd.to_datetime(start_date)]
        if end_date:
            df_filtered = df_filtered[df_filtered['date'] <= pd.to_datetime(end_date)]
        if region and region != 'All':
            df_filtered = df_filtered[df_filtered['region'] == region]
        if category and category != 'All':
            df_filtered = df_filtered[df_filtered['category'] == category]

        # Calculate KPIs
        kpis = {
            'total_revenue': df_filtered['total_amount'].sum(),
            'total_orders': len(df_filtered),
            'total_profit': df_filtered['profit'].sum(),
            'avg_profit_margin': df_filtered['profit_margin'].mean(),
            'avg_order_value': df_filtered['total_amount'].mean(),
            'total_customers': df_filtered['customer_id'].nunique(),
            'total_units_sold': df_filtered['quantity'].sum(),
            'revenue_per_customer': df_filtered['total_amount'].sum() / df_filtered['customer_id'].nunique() if df_filtered['customer_id'].nunique() > 0 else 0
        }

        return kpis

    def calculate_growth_rate(self, current_period_df, previous_period_df, metric='total_amount'):
        """
        Calculate period-over-period growth rate

        Parameters:
        -----------
        current_period_df : pd.DataFrame
            Current period data
        previous_period_df : pd.DataFrame
            Previous period data
        metric : str
            Metric to calculate growth for

        Returns:
        --------
        float
            Growth rate as percentage
        """
        current_value = current_period_df[metric].sum()
        previous_value = previous_period_df[metric].sum()

        if previous_value == 0:
            return 0.0

        growth_rate = ((current_value - previous_value) / previous_value) * 100
        return round(growth_rate, 2)

    def get_top_products(self, n=10, by='revenue'):
        """
        Get top N products

        Parameters:
        -----------
        n : int
            Number of products to return
        by : str
            Metric to rank by ('revenue', 'profit', 'quantity')

        Returns:
        --------
        pd.DataFrame
            Top N products
        """
        metric_map = {
            'revenue': 'total_amount',
            'profit': 'profit',
            'quantity': 'quantity'
        }

        metric_col = metric_map.get(by, 'total_amount')

        top_products = self.df.groupby(['product_name', 'category']).agg({
            'total_amount': 'sum',
            'profit': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).reset_index()

        top_products.columns = ['product', 'category', 'revenue', 'profit', 'units_sold', 'num_orders']
        top_products = top_products.sort_values(metric_col, ascending=False).head(n)

        return top_products

    def get_customer_segmentation(self):
        """
        Perform RFM (Recency, Frequency, Monetary) analysis

        Returns:
        --------
        pd.DataFrame
            Customer segmentation data
        """
        # Calculate RFM metrics
        max_date = self.df['date'].max()

        rfm = self.df.groupby('customer_id').agg({
            'date': lambda x: (max_date - x.max()).days,  # Recency
            'order_id': 'count',  # Frequency
            'total_amount': 'sum'  # Monetary
        }).reset_index()

        rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']

        # Create quartile-based scores (1-4, 4 being best)
        rfm['recency_score'] = pd.qcut(rfm['recency'], q=4, labels=[4, 3, 2, 1], duplicates='drop')
        rfm['frequency_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')
        rfm['monetary_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')

        # Calculate overall RFM score
        rfm['rfm_score'] = rfm['recency_score'].astype(int) + rfm['frequency_score'].astype(int) + rfm['monetary_score'].astype(int)

        # Segment customers
        def segment_customer(score):
            if score >= 10:
                return 'Champions'
            elif score >= 8:
                return 'Loyal Customers'
            elif score >= 6:
                return 'Potential Loyalists'
            elif score >= 4:
                return 'At Risk'
            else:
                return 'Lost'

        rfm['segment'] = rfm['rfm_score'].apply(segment_customer)

        return rfm

    def detect_anomalies(self, metric='total_amount', threshold=2):
        """
        Detect anomalies in daily sales using z-score method

        Parameters:
        -----------
        metric : str
            Metric to analyze
        threshold : float
            Z-score threshold for anomaly detection

        Returns:
        --------
        pd.DataFrame
            Dates with anomalies
        """
        daily_sales = self.df.groupby('date')[metric].sum().reset_index()

        # Calculate z-scores
        mean = daily_sales[metric].mean()
        std = daily_sales[metric].std()
        daily_sales['z_score'] = (daily_sales[metric] - mean) / std

        # Identify anomalies
        daily_sales['is_anomaly'] = daily_sales['z_score'].abs() > threshold
        anomalies = daily_sales[daily_sales['is_anomaly']]

        return anomalies

    def calculate_trend(self, period='month'):
        """
        Calculate sales trend over time

        Parameters:
        -----------
        period : str
            Time period for trend ('day', 'week', 'month')

        Returns:
        --------
        pd.DataFrame
            Trend data
        """
        if period == 'day':
            trend = self.df.groupby('date').agg({
                'total_amount': 'sum',
                'order_id': 'count',
                'customer_id': 'nunique'
            }).reset_index()
            trend.columns = ['date', 'revenue', 'orders', 'customers']

        elif period == 'month':
            trend = self.df.groupby('year_month').agg({
                'total_amount': 'sum',
                'order_id': 'count',
                'customer_id': 'nunique'
            }).reset_index()
            trend.columns = ['period', 'revenue', 'orders', 'customers']

        elif period == 'week':
            self.df['week'] = self.df['date'].dt.to_period('W').astype(str)
            trend = self.df.groupby('week').agg({
                'total_amount': 'sum',
                'order_id': 'count',
                'customer_id': 'nunique'
            }).reset_index()
            trend.columns = ['period', 'revenue', 'orders', 'customers']

        return trend

    def get_regional_performance(self):
        """
        Analyze performance by region

        Returns:
        --------
        pd.DataFrame
            Regional performance metrics
        """
        regional = self.df.groupby('region').agg({
            'total_amount': 'sum',
            'profit': 'sum',
            'order_id': 'count',
            'customer_id': 'nunique',
            'quantity': 'sum'
        }).reset_index()

        regional.columns = ['region', 'revenue', 'profit', 'orders', 'customers', 'units_sold']
        regional['avg_order_value'] = (regional['revenue'] / regional['orders']).round(2)
        regional['profit_margin'] = ((regional['profit'] / regional['revenue']) * 100).round(2)

        regional = regional.sort_values('revenue', ascending=False)

        return regional

    def get_category_performance(self):
        """
        Analyze performance by category

        Returns:
        --------
        pd.DataFrame
            Category performance metrics
        """
        category = self.df.groupby('category').agg({
            'total_amount': 'sum',
            'profit': 'sum',
            'order_id': 'count',
            'quantity': 'sum'
        }).reset_index()

        category.columns = ['category', 'revenue', 'profit', 'orders', 'units_sold']
        category['avg_order_value'] = (category['revenue'] / category['orders']).round(2)
        category['profit_margin'] = ((category['profit'] / category['revenue']) * 100).round(2)

        category = category.sort_values('revenue', ascending=False)

        return category


if __name__ == "__main__":
    # Example usage
    df = pd.read_csv('data/processed/sales_processed.csv')
    df['date'] = pd.to_datetime(df['date'])

    analytics = SalesAnalytics(df)

    # Calculate overall KPIs
    kpis = analytics.calculate_kpis()
    print("Overall KPIs:")
    for key, value in kpis.items():
        print(f"  {key}: {value:,.2f}")

    # Get top products
    print("\nTop 10 Products by Revenue:")
    print(analytics.get_top_products(n=10, by='revenue'))

    # Regional performance
    print("\nRegional Performance:")
    print(analytics.get_regional_performance())
