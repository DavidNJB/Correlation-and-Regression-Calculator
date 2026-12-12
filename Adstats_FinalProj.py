
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import webbrowser
import dash
from fractions import Fraction
from dash import Dash, html, dcc, Input, Output, State, dash_table
from dash import dcc

def rank_list(values):
    sorted_vals = sorted(enumerate(values), key=lambda v: v[1])
    ranks = [0] * len(values)
    i = 0
    while i < len(sorted_vals):
        same_val_indices = [sorted_vals[i][0]]
        j = i + 1
        while j < len(sorted_vals) and sorted_vals[j][1] == sorted_vals[i][1]:
            same_val_indices.append(sorted_vals[j][0])
            j += 1
        avg_rank = sum(range(i + 1, j + 1)) / len(same_val_indices)
        for idx in same_val_indices:
            ranks[idx] = avg_rank
        i = j
    return ranks

import math

def correlation_strength(r):
    abs_r = abs(r)
    if math.isclose(abs_r, 1):
        return "Perfect"
    elif abs_r >= 0.91:
        return "Very High"
    elif abs_r >= 0.71:
        return "High"
    elif abs_r >= 0.51:
        return "Moderate"
    elif abs_r >= 0.31:
        return "Low"
    elif abs_r >= 0.01:
        return "Negligible"
    else:
        return "No Correlation"

def correlation_sign(r):
    return "Negative" if r < 0 else "Positive"

def convert_fraction_list(s): #pwedeng mag input fractions pero mixed fractions ay di pwede
    out = []
    for v in s.replace(",", " ").split():
        try:
            out.append(float(Fraction(v)))
        except:
            out.append(float(v))
    return out

def is_ranked(values):
    try:
        vals = list(values)
        unique_sorted = sorted(set(vals))
        return all(v == i + 1 for i, v in enumerate(unique_sorted))
    except:
        return False

app = Dash(__name__, suppress_callback_exceptions=True)
app.title = "ADSTATS FINAL"

app.layout = html.Div([

    html.H1("Pearson, Rank Correlation and Linear Regression", style={"textAlign": "center"}),

    html.Div([
        html.Label("Enter Y values:"),
        dcc.Input(id="input-y", type="text", placeholder="e.g., 1, 2, 3", style={"width": "100%"}),

        html.Br(),
        html.Label("Enter X values:"),
        dcc.Input(id="input-x", type="text", placeholder="e.g., 1, 2, 3", style={"width": "100%"}),

        html.Br(), html.Br(),

        html.Label("Select Method:"),
        dcc.Dropdown(
            id="method-select",
            options=[
                {"label": "Pearson + Linear Regression", "value": "pearson"},
                {"label": "Rank Correlation", "value": "rank"},
            ],
            placeholder="Choose method...",
            style={"width": "100%"}
        ),

        html.Br(),
        html.Button("Compute", id="compute-btn", n_clicks=0,
                    style={
                        "width": "100%", "padding": "10px",
                        "backgroundColor": "#000", "color": "white",
                        "fontWeight": "bold"
                    })
    ], style={"maxWidth": "600px", "margin": "auto"}),

    html.Hr(),

    html.Div(id="output-section"),

    html.Div([

    dash_table.DataTable(
        id="pearson-table",
        style_table={"display": "none"},
        style_cell={"display": "none"}
    ),

    dash_table.DataTable(
        id="linear-table",
        style_table={"display": "none"},
        style_cell={"display": "none"}
    ),

    dash_table.DataTable(
        id="rank-table",
        style_table={"display": "none"},
        style_cell={"display": "none"}
    ),

    #may callbacks errors s mga download button
    html.Button("Download Pearson Table", id="download-pearson-btn", style={"display": "none"}),
    html.Button("Download Linear Table", id="download-linear-btn", style={"display": "none"}),
    html.Button("Download Rank Table", id="download-rank-btn", style={"display": "none"}),

    dcc.Download(id="download-table"),

], style={"maxWidth": "200px", "margin": "auto"}),


], style={"fontFamily": "Arial", "margin": "40px"})

@app.callback(
    Output("output-section", "children"),
    Input("compute-btn", "n_clicks"),
    State("input-x", "value"),
    State("input-y", "value"),
    State("method-select", "value")
)
def compute_values(n_clicks, x_str, y_str, method):
    if n_clicks == 0:
        return html.P()

    if not x_str or not y_str:
        return html.P("Please enter both X and Y values.", style={"color": "red"})

    try:
        x = np.array(convert_fraction_list(x_str))
        y = np.array(convert_fraction_list(y_str))
    except:
        return html.P("Invalid number format. Use commas, spaces, or fractions (e.g. 1/2).",
                      style={"color": "red"})

    if len(x) != len(y):
        return html.P("X and Y must have the same number of elements.", style={"color": "red"})

    if method is None:
        return html.P("Please select a method.", style={"color": "red"})

    n = len(x)
    x_mean = np.mean(x)
    y_mean = np.mean(y)

    #Pearson Correlation
    if method == "pearson":
        num = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
        den_x = sum((xi - x_mean) ** 2 for xi in x)
        den_y = sum((yi - y_mean) ** 2 for yi in y)
        pearson_r = num / ((den_x * den_y) ** 0.5)

        df_pearson = pd.DataFrame({
            'X': x,
            'Y': y,
            'X - X̄': x - x_mean,
            'Y - Ȳ': y - y_mean,
            '(X - X̄)(Y - Ȳ)': (x - x_mean) * (y - y_mean),
            '(X - X̄)²': (x - x_mean) ** 2,
            '(Y - Ȳ)²': (y - y_mean) ** 2
        })

        #Slope Correlation
        slope = num / den_x
        intercept = y_mean - slope * x_mean
        y_pred = intercept + slope * x

        slope_sign = "+" if slope >= 0 else "-"
        slope_abs = abs(slope)

        df_linear = pd.DataFrame({
            'X': x,
            'Y': y,
            'X * Y': x * y,
            'X²': x ** 2
        })

        #Code for the plot of simple linear regression
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=y, mode='markers',
                                 name='Data Points',
                                 marker=dict(size=10, color='purple')))
        fig.add_trace(go.Scatter(x=x, y=y_pred, mode='lines',
                                 name='Regression Line',
                                 line=dict(color='magenta', width=3)))
        fig.update_layout(
            xaxis_title='X Values',
            yaxis_title='Y Values',
            title='Linear Regression Plot',
            template='plotly_white'
        )

        #Table for the Pearson Correlation
        return html.Div([
            html.H3("Pearson Correlation"),

            dash_table.DataTable(
                id="pearson-table",
                data=df_pearson.round(2).to_dict('records'),
                columns=[{"name": i, "id": i} for i in df_pearson.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'center'}
            ),

            html.Button("Download Pearson Table", id="download-pearson-btn",
                    style={
                        "width": "100%", "padding": "5px",
                        "backgroundColor": "#000", "color": "white",
                        "fontWeight": "bold",
                        "maxWidth": "200px", "margin": "auto"
                    }),

            dcc.Download(id="download-table"),
            
            html.P(f"Formula: r = Σ((xi - x̄)(yi - ȳ)) / √(Σ(xi - x̄)² * Σ(yi - ȳ)²)"),
            html.P(f"r = {pearson_r:.4f} "
                   f"({correlation_strength(pearson_r)} "
                   f"{correlation_sign(pearson_r)} Correlation)"),

            html.Hr(),

            #Table of the Computaion Table of Simple Linear Regression
            html.H3("Simple Linear Regression"),
            dash_table.DataTable(
                id="linear-table",
                data=df_linear.round(2).to_dict('records'),
                columns=[{"name": i, "id": i} for i in df_linear.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'center'}
            ),

            html.Button("Download Linear Table", id="download-linear-btn",
                    style={
                        "width": "100%", "padding": "5px",
                        "backgroundColor": "#000", "color": "white",
                        "fontWeight": "bold",
                        "maxWidth": "200px", "margin": "auto"
                    }),
            html.P(f"Slope Formula: (nΣxy - ΣxΣy) / (nΣx² - (Σx)2)"),
            html.P(f"Intercept Formula: ȳ-b(x̄)"),
            html.P(f"Equation: Y = {intercept:.2f} {slope_sign} {slope_abs:.2f}x"),

            #FORECASTING
            html.Br(),
            html.Label("Enter X value for Forecast:"),
            dcc.Input(id="forecast-x", type="number",
                      placeholder="Enter X...", style={"width": "200px"}),

            html.Button("Forecast Y", id="forecast-btn", n_clicks=0, style={
                        "width": "100%", "padding": "3px",
                        "backgroundColor": "#000", "color": "white",
                        "fontWeight": "bold",
                        "maxWidth": "150px", "margin": "auto"
                    }),
            html.Div(id="forecast-output", style={"marginTop": "10px"}),

            dcc.Graph(figure=fig)
        ])
    
    #RANK CORRELATION
    if method == "rank":
        rank_x = rank_list(x)
        rank_y = rank_list(y)
        d = np.array(rank_x) - np.array(rank_y)
        d2 = d ** 2

        spearman_r = 1 - (6 * sum(d2)) / (n * (n ** 2 - 1))

        df_rank = pd.DataFrame({
            'X': x,
            'Y': y,
            'Rank X': rank_x,
            'Rank Y': rank_y,
            'd': d,
            'd²': d2
        })

        return html.Div([
            html.H3("Rank Correlation (Spearman)"),

            dash_table.DataTable(

                id="rank-table",
                data=df_rank.round(2).to_dict('records'),
                columns=[{"name": i, "id": i} for i in df_rank.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'center'}
            ),
            
            html.Button("Download Rank Table", id="download-rank-btn",
                    style={
                        "width": "100%", "padding": "5px",
                        "backgroundColor": "#000", "color": "white",
                        "fontWeight": "bold",
                        "maxWidth": "200px", "margin": "auto"
                    }),
            
            html.P(f"Formula: rs = 1 - (6Σd²) / (n(n² - 1))"),
            html.P(f"rs = {spearman_r:.4f} "
                   f"({correlation_strength(spearman_r)} "
                   f"{correlation_sign(spearman_r)} Correlation)")
        ])

@app.callback(
    Output("download-table", "data"),
    Input("download-pearson-btn", "n_clicks"),
    Input("download-linear-btn", "n_clicks"),
    Input("download-rank-btn", "n_clicks"),
    State("pearson-table", "data"),
    State("linear-table", "data"),
    State("rank-table", "data"),
    prevent_initial_call=True
)
def download_tables(p_click, l_click, r_click, pearson_data, linear_data, rank_data):
    ctx = dash.callback_context
    if not ctx.triggered:
        return
    
    button = ctx.triggered[0]['prop_id'].split('.')[0]

    if button == "download-pearson-btn":
        return dcc.send_data_frame(pd.DataFrame(pearson_data).to_csv, "pearson_table.csv")

    if button == "download-linear-btn":
        return dcc.send_data_frame(pd.DataFrame(linear_data).to_csv, "linear_regression_table.csv")

    if button == "download-rank-btn":
        return dcc.send_data_frame(pd.DataFrame(rank_data).to_csv, "rank_table.csv")


@app.callback(
    Output("forecast-output", "children"),
    Input("forecast-btn", "n_clicks"),
    State("forecast-x", "value"),
    State("input-x", "value"),
    State("input-y", "value"),
    prevent_initial_call=True
)
def forecast_value(n_clicks, forecast_x, x_str, y_str):
    if not forecast_x:
        return html.P("Please enter an X value.", style={"color": "red"})

    try:
        fx = float(Fraction(forecast_x))
    except:
        return html.P("Invalid X value.", style={"color": "red"})

    try:
        x = np.array(convert_fraction_list(x_str))
        y = np.array(convert_fraction_list(y_str))
    except:
        return "Invalid dataset."

    x_mean = np.mean(x)
    y_mean = np.mean(y)

    num = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    den_x = sum((xi - x_mean) ** 2 for xi in x)
    slope = num / den_x
    intercept = y_mean - slope * x_mean

    y_forecast = intercept + slope * fx

    return html.P(
        f"If X = {fx}, Y is {y_forecast:.4f}",
        style={"fontWeight": "bold", "marginTop": "10px"}
    )

if __name__ == "__main__":
    url = "http://127.0.0.1:8050"
    webbrowser.open(url)
    app.run(debug=True)
