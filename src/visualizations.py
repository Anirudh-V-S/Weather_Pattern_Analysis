import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Premium Theme Colors
COLOR_PALETTE = {
    "primary": "#3B82F6",       # Cobalt Blue
    "secondary": "#10B981",     # Emerald Green
    "accent": "#F59E0B",        # Amber Orange
    "danger": "#EF4444",        # Rose Red
    "dark": "#1F2937",          # Dark Slate
    "light": "#F9FAFB",         # Cool Off-White
    "muted": "#9CA3AF",         # Muted Gray
    "gradient": ["#3B82F6", "#60A5FA", "#10B981", "#34D399", "#F59E0B", "#FBBF24", "#EF4444", "#F87171"]
}

def apply_premium_layout(fig, title, height=400):
    """
    Applies a clean, modern, premium UI aesthetic to a Plotly figure.
    Includes customized grid lines, transparent backgrounds, margins, and sleek fonts.
    """
    fig.update_layout(
        title={
            "text": f"<b>{title}</b>",
            "y": 0.95,
            "x": 0.05,
            "xanchor": "left",
            "yanchor": "top",
            "font": {"family": "Inter, Roboto, sans-serif", "size": 18, "color": "#1E293B"}
        },
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",  # Transparent background
        plot_bgcolor="rgba(0,0,0,0)",   # Transparent plot area
        margin=dict(l=50, r=30, t=65, b=50),
        font=dict(family="Inter, Roboto, sans-serif", size=12, color="#475569"),
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="Inter, Roboto, sans-serif"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255, 255, 255, 0.6)",
            bordercolor="rgba(226, 232, 240, 0.8)",
            borderwidth=1
        )
    )
    
    # Update axes styling
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(226, 232, 240, 0.7)",
        linecolor="rgba(148, 163, 184, 0.3)",
        linewidth=1,
        title_font={"size": 11, "color": "#64748B"}
    )
    
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(226, 232, 240, 0.7)",
        linecolor="rgba(148, 163, 184, 0.3)",
        linewidth=1,
        title_font={"size": 11, "color": "#64748B"}
    )
    
    return fig

def plot_line_trend(df, x_col="Date", y_col="Temperature_C", group_col="City", title="Temperature Trend Over Time"):
    """
    Creates an interactive line chart showing trends over time.
    """
    if df is None or df.empty:
        return go.Figure()
        
    # If daily data is too dense, aggregate to weekly/monthly averages for line charts
    agg_df = df.copy()
    if x_col == "Date":
        # Group by week to smooth out noisy daily data
        agg_df["Week_Date"] = pd.to_datetime(agg_df["Date"]).dt.to_period("W").dt.to_timestamp()
        x_col_used = "Week_Date"
    else:
        x_col_used = x_col
        
    if group_col in agg_df.columns:
        # Group by time and city
        chart_data = agg_df.groupby([x_col_used, group_col])[y_col].mean().reset_index()
        fig = px.line(
            chart_data,
            x=x_col_used,
            y=y_col,
            color=group_col,
            color_discrete_sequence=COLOR_PALETTE["gradient"],
            labels={x_col_used: "Timeline", y_col: y_col.replace("_", " ")}
        )
    else:
        # Simple trend
        chart_data = agg_df.groupby(x_col_used)[y_col].mean().reset_index()
        fig = px.line(
            chart_data,
            x=x_col_used,
            y=y_col,
            color_discrete_sequence=[COLOR_PALETTE["primary"]],
            labels={x_col_used: "Timeline", y_col: y_col.replace("_", " ")}
        )
        
    fig.update_traces(line=dict(width=2.5))
    return apply_premium_layout(fig, title)

def plot_bar_chart(df, x_col="City", y_col="Precipitation_mm", agg_func="sum", title="Total Precipitation by Location"):
    """
    Creates an interactive bar chart.
    """
    if df is None or df.empty:
        return go.Figure()
        
    chart_data = df.groupby(x_col)[y_col].agg(agg_func).reset_index()
    chart_data = chart_data.sort_values(by=y_col, ascending=False)
    
    fig = px.bar(
        chart_data,
        x=x_col,
        y=y_col,
        color=y_col,
        color_continuous_scale="Viridis",
        color_discrete_sequence=[COLOR_PALETTE["primary"]],
        labels={x_col: x_col.replace("_", " "), y_col: f"{agg_func.capitalize()} of {y_col.replace('_', ' ')}"}
    )
    
    fig.update_traces(
        marker_line_color="rgba(0,0,0,0)",
        marker_line_width=0,
        opacity=0.9
    )
    
    fig.update_layout(coloraxis_showscale=False)
    return apply_premium_layout(fig, title)

def plot_pie_chart(df, category_col="Weather_Condition", value_col=None, title="Weather Condition Distribution"):
    """
    Creates an interactive donut-style pie chart.
    """
    if df is None or df.empty:
        return go.Figure()
        
    if value_col is None:
        # Plot counts
        chart_data = df[category_col].value_counts().reset_index()
        chart_data.columns = [category_col, "Days"]
        value_col_used = "Days"
    else:
        chart_data = df.groupby(category_col)[value_col].sum().reset_index()
        value_col_used = value_col
        
    fig = px.pie(
        chart_data,
        names=category_col,
        values=value_col_used,
        hole=0.45,
        color_discrete_sequence=COLOR_PALETTE["gradient"],
        labels={category_col: category_col.replace("_", " "), value_col_used: value_col_used.replace("_", " ")}
    )
    
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#FFFFFF", width=2))
    )
    
    return apply_premium_layout(fig, title)

def plot_histogram(df, numerical_col="Temperature_C", color_col=None, title="Frequency Distribution"):
    """
    Creates an interactive histogram chart.
    """
    if df is None or df.empty:
        return go.Figure()
        
    fig = px.histogram(
        df,
        x=numerical_col,
        color=color_col,
        color_discrete_sequence=COLOR_PALETTE["gradient"],
        marginal="rug",  # Add a rug plot at the bottom
        opacity=0.75,
        barmode="overlay",
        labels={numerical_col: numerical_col.replace("_", " ")}
    )
    
    return apply_premium_layout(fig, title)

def plot_box_plot(df, x_col="Season", y_col="Temperature_C", color_col=None, title="Statistical Distribution & Variance"):
    """
    Creates an interactive box plot.
    """
    if df is None or df.empty:
        return go.Figure()
        
    fig = px.box(
        df,
        x=x_col,
        y=y_col,
        color=color_col if color_col else x_col,
        color_discrete_sequence=COLOR_PALETTE["gradient"],
        points="outliers",  # Show outliers only for a cleaner look
        labels={x_col: x_col.replace("_", " "), y_col: y_col.replace("_", " ")}
    )
    
    fig.update_traces(marker_size=4)
    return apply_premium_layout(fig, title)

def plot_heatmap(df, title="Correlation Matrix"):
    """
    Creates an interactive correlation heatmap.
    """
    if df is None or df.empty:
        return go.Figure()
        
    # Get the correlation matrix
    from .analytics import get_correlation_matrix
    corr = get_correlation_matrix(df)
    
    if corr.empty:
        return go.Figure()
        
    # Standardize column headers for visual appeal
    clean_cols = [c.replace("_", " ").replace(" C", " (°C)").replace(" Percent", " (%)").replace(" kmh", " (km/h)").replace(" hPa", " (hPa)").replace(" mm", " (mm)") for c in corr.columns]
    
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=clean_cols,
        y=clean_cols,
        colorscale="RdBu",  # Red-Blue scale is great for correlation (-1 to +1)
        zmin=-1,
        zmax=1,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        textfont={"family": "Inter, Roboto, sans-serif", "size": 11},
        hoverongaps=False
    ))
    
    fig.update_layout(
        xaxis=dict(tickangle=-30),
        margin=dict(l=70, r=40, t=65, b=70)
    )
    
    return apply_premium_layout(fig, title, height=450)

def plot_scatter(df, x_col="Temperature_C", y_col="Pressure_hPa", color_col="Weather_Condition", title="Bivariate Physical Analysis"):
    """
    Creates an interactive scatter plot showing the relationship between two variables.
    """
    if df is None or df.empty:
        return go.Figure()
        
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        color_discrete_sequence=COLOR_PALETTE["gradient"],
        opacity=0.6,
        labels={x_col: x_col.replace("_", " "), y_col: y_col.replace("_", " ")},
        trendline=None  # Can be optionally configured if statsmodels exists
    )
    
    fig.update_traces(marker=dict(size=6, line=dict(width=0.5, color="white")))
    return apply_premium_layout(fig, title)
