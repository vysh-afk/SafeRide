import requests
import dash
from dash import dcc, html
from dash.dependencies import Output, Input
import plotly.graph_objs as go
from datetime import datetime
import pandas as pd

#  Your Phyphox server address
BASE_URL = "http://192.168.4.205/get"

# Buffers
accel_data, gyro_data, gps_data = [], [], []

# Fetch data from Phyphox
def fetch_data():
    try:
        resp = requests.get(
            BASE_URL + "?accX&accY&accZ&gyroX&gyroY&gyroZ&lat&lon",
            timeout=2
        )
        if resp.status_code == 200:
            j = resp.json()
            ts = datetime.now().strftime("%H:%M:%S")

            # Accelerometer
            x = j["buffer"]["accX"]["buffer"][-1] if "accX" in j["buffer"] else None
            y = j["buffer"]["accY"]["buffer"][-1] if "accY" in j["buffer"] else None
            z = j["buffer"]["accZ"]["buffer"][-1] if "accZ" in j["buffer"] else None
            accel_data.append({"time": ts, "x": x, "y": y, "z": z})

            # Gyroscope
            gx = j["buffer"]["gyroX"]["buffer"][-1] if "gyroX" in j["buffer"] else None
            gy = j["buffer"]["gyroY"]["buffer"][-1] if "gyroY" in j["buffer"] else None
            gz = j["buffer"]["gyroZ"]["buffer"][-1] if "gyroZ" in j["buffer"] else None
            gyro_data.append({"time": ts, "x": gx, "y": gy, "z": gz})

            # GPS
            lat = j["buffer"]["lat"]["buffer"][-1] if "lat" in j["buffer"] else None
            lon = j["buffer"]["lon"]["buffer"][-1] if "lon" in j["buffer"] else None
            gps_data.append({"time": ts, "lat": lat, "lon": lon})

    except Exception as e:
        print("Error fetching data:", e)


# Dash app
app = dash.Dash(__name__)
app.layout = html.Div([
    html.H1("📱 SafeRide - Multi Sensor Dashboard", style={"textAlign": "center"}),

    dcc.Tabs(id="tabs", value="accel", children=[
        dcc.Tab(label="Accelerometer", value="accel"),
        dcc.Tab(label="Gyroscope", value="gyro"),
        dcc.Tab(label="Location", value="gps"),
    ]),

    dcc.Graph(id="live-graph"),
    dcc.Interval(id="interval", interval=1000, n_intervals=0)
])


@app.callback(
    Output("live-graph", "figure"),
    Input("interval", "n_intervals"),
    Input("tabs", "value")
)
def update_graph(n, tab):
    fetch_data()

    if tab == "accel" and accel_data:
        df = pd.DataFrame(accel_data[-100:])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["time"], y=df["x"], mode="lines", name="X", line=dict(color="red")))
        fig.add_trace(go.Scatter(x=df["time"], y=df["y"], mode="lines", name="Y", line=dict(color="green")))
        fig.add_trace(go.Scatter(x=df["time"], y=df["z"], mode="lines", name="Z", line=dict(color="blue")))
        fig.update_layout(title="Accelerometer Data", xaxis_title="Time", yaxis_title="Acceleration (m/s²)")
        return fig

    elif tab == "gyro" and gyro_data:
        df = pd.DataFrame(gyro_data[-100:])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["time"], y=df["x"], mode="lines", name="X", line=dict(color="orange")))
        fig.add_trace(go.Scatter(x=df["time"], y=df["y"], mode="lines", name="Y", line=dict(color="purple")))
        fig.add_trace(go.Scatter(x=df["time"], y=df["z"], mode="lines", name="Z", line=dict(color="brown")))
        fig.update_layout(title="Gyroscope Data", xaxis_title="Time", yaxis_title="Rotation (rad/s)")
        return fig

    elif tab == "gps" and gps_data:
        df = pd.DataFrame(gps_data[-1:])
        fig = go.Figure(go.Scattergeo(
            lon=df["lon"], lat=df["lat"], text=df["time"], mode="markers+text",
            marker=dict(size=10, color="red")
        ))
        fig.update_layout(
            geo=dict(showland=True, showcountries=True),
            title="GPS Location"
        )
        return fig

    return go.Figure()


if __name__ == "__main__":
    app.run(debug=True)
