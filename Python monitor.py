import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objs as go
import psutil
import logging
from collections import deque
from datetime import datetime
import sys

# Set up basic logging to debug
logging.basicConfig(level=logging.INFO)

# Initialize the Dash app (must be defined before any reference)
app = dash.Dash(__name__)

# Define fixed-size lists (deque) to store the last 20 data points
history = {
    'ram': deque(maxlen=20),
    'cpu': deque(maxlen=20),
    'disk': deque(maxlen=20),
    'time': deque(maxlen=20)  # Store timestamps for x-axis
}

# Function to get system statistics
def get_system_stats():
    try:
        memory = psutil.virtual_memory()
        ram = memory.percent
        cpu = psutil.cpu_percent(interval=1)
        disk = psutil.disk_usage('/').percent
        return {
            'RAM Usage (%)': ram,
            'CPU Usage (%)': cpu,
            'Disk Usage (%)': disk
        }
    except Exception as e:
        logging.error(f"Error fetching system stats: {e}")
        return {}

# Decide which mode based on command line argument
mode = sys.argv[1] if len(sys.argv) > 1 else 'multiple'

if mode == 'one':
    app.layout = html.Div([
        html.H1('System Monitoring Dashboard (Combined Graph)'),
        dcc.Graph(id='combined-graph'),
        dcc.Interval(
            id='interval-component',
            interval=5*1000,  # 5 seconds
            n_intervals=0
        )
    ])

    @app.callback(
        Output('combined-graph', 'figure'),
        Input('interval-component', 'n_intervals')
    )
    def update_combined_graph(n):
        data = get_system_stats()
        if not data:
            logging.info("No data fetched")
            return {}
        current_time = datetime.now().strftime('%H:%M:%S')
        history['ram'].append(data['RAM Usage (%)'])
        history['cpu'].append(data['CPU Usage (%)'])
        history['disk'].append(data['Disk Usage (%)'])
        history['time'].append(current_time)

        return {
            'data': [
                go.Scatter(
                    x=list(history['time']),
                    y=list(history['ram']),
                    mode='lines+markers',
                    name='RAM Usage (%)'
                ),
                go.Scatter(
                    x=list(history['time']),
                    y=list(history['cpu']),
                    mode='lines+markers',
                    name='CPU Usage (%)'
                ),
                go.Scatter(
                    x=list(history['time']),
                    y=list(history['disk']),
                    mode='lines+markers',
                    name='Disk Usage (%)'
                )
            ],
            'layout': go.Layout(
                title='RAM, CPU, and Disk Usage Over Time',
                xaxis=dict(title='Time', tickformat='%H:%M:%S'),
                yaxis=dict(title='Percentage'),
            )
        }

else:
    # Layout for multiple graphs
    app.layout = html.Div([
        html.H1('System Monitoring Dashboard (Separate Graphs)'),
        dcc.Graph(id='ram-usage-graph'),
        dcc.Graph(id='cpu-usage-graph'),
        dcc.Graph(id='disk-usage-graph'),
        dcc.Interval(
            id='interval-component',
            interval=5*1000,
            n_intervals=0
        )
    ])

    @app.callback(
        [Output('ram-usage-graph', 'figure'),
         Output('cpu-usage-graph', 'figure'),
         Output('disk-usage-graph', 'figure')],
        Input('interval-component', 'n_intervals')
    )
    def update_separate_graphs(n):
        data = get_system_stats()
        if not data:
            logging.info("No data fetched")
            return {}, {}, {}
        current_time = datetime.now().strftime('%H:%M:%S')
        history['ram'].append(data['RAM Usage (%)'])
        history['cpu'].append(data['CPU Usage (%)'])
        history['disk'].append(data['Disk Usage (%)'])
        history['time'].append(current_time)

        ram_figure = {
            'data': [go.Scatter(
                x=list(history['time']),
                y=list(history['ram']),
                mode='lines+markers',
                name='RAM Usage (%)'
            )],
            'layout': go.Layout(
                title='RAM Usage Over Time',
                xaxis=dict(title='Time', tickformat='%H:%M:%S'),
                yaxis=dict(title='Percentage'),
            )
        }
        cpu_figure = {
            'data': [go.Scatter(
                x=list(history['time']),
                y=list(history['cpu']),
                mode='lines+markers',
                name='CPU Usage (%)'
            )],
            'layout': go.Layout(
                title='CPU Usage Over Time',
                xaxis=dict(title='Time', tickformat='%H:%M:%S'),
                yaxis=dict(title='Percentage'),
            )
        }
        disk_figure = {
            'data': [go.Scatter(
                x=list(history['time']),
                y=list(history['disk']),
                mode='lines+markers',
                name='Disk Usage (%)'
            )],
            'layout': go.Layout(
                title='Disk Usage Over Time',
                xaxis=dict(title='Time', tickformat='%H:%M:%S'),
                yaxis=dict(title='Percentage'),
            )
        }
        return ram_figure, cpu_figure, disk_figure

# if __name__ == '__main__':
#     app.run_server(debug=True)
if __name__ == '__main__':
    app.run(debug=True)
