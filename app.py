"""Run from the repository root with streamlit run app.py."""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
MODULE_DIR = str(PROJECT_ROOT / "island-hopper")
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)

from analysis import compare_routes
from data_loader import preprocess
from distances import haversine
from graph import build_graph
from plots import plot_route_comparison, plot_routes
from routing import farthest_reachable, fastest_route, shortest_route


DATA_PATH = PROJECT_ROOT / "data" / "airports.csv"


@st.cache_data(show_spinner=False)
def load_airports():
    """Load the eligible airports from the project dataset."""
    return preprocess(DATA_PATH)


@st.cache_resource(max_entries=1, show_spinner="Building the airport network…")
def airport_network(range_km):
    """Share the read-only network between runs with the same aircraft range."""
    return build_graph(load_airports(), range_km)


st.set_page_config(page_title="Island Hopper", page_icon="✈️", layout="wide")
st.title("Island Hopper")
st.write("How far can a small plane fly, and when is an extra stop worth the time?")

airports = load_airports()
names = airports.set_index("ident")["name"].to_dict()
codes = sorted(names)


def airport_label(code):
    return f"{code} · {names[code]}"


with st.sidebar:
    st.header("Flight settings")
    with st.form("scenario", border=False):
        origin = st.selectbox("Departure", codes, index=codes.index("LIMC"), format_func=airport_label)
        destination = st.selectbox("Destination", codes, index=codes.index("YSSY"), format_func=airport_label)
        range_km = st.number_input("Aircraft range (km)", 1, 3000, 1500)
        customs_hours = st.number_input("Customs per international flight (h)", min_value=0.0, value=2.0, step=0.5)
        stop_limit = st.number_input("Stops for the farthest-airport search", min_value=0, value=10)
        st.form_submit_button("Calculate routes", type="primary")
    st.caption("500 km/h in flight · 1 hour to refuel at each intermediate stop")
    st.caption(f"{len(airports):,} medium and large airports · [OurAirports](https://ourairports.com/data/)")

network = airport_network(range_km)
route_tab, reach_tab = st.tabs(["Route comparison", "Farthest airport"])

with route_tab:
    st.subheader(f"{origin} → {destination}")
    shortest = shortest_route(network, origin, destination)
    if origin == destination:
        st.info("Departure and destination are the same. No flight or stop is needed.")
    elif shortest is None:
        st.info(f"No route connects these airports at a range of {range_km:,} km.")
    else:
        fastest = fastest_route(network, origin, destination, customs_hours)
        summary = compare_routes(network, shortest, fastest, customs_hours).set_index("Algorithm")
        bfs = summary.loc["BFS"]
        dijkstra = summary.loc["Dijkstra"]
        first, second, third = st.columns(3)
        first.metric("Minimum stops", int(bfs["Stops"]), border=True)
        second.metric("Minimum travel time", f"{dijkstra['Time (hours)']:.2f} h", border=True)
        third.metric("Time saved vs. BFS route", f"{bfs['Time (hours)'] - dijkstra['Time (hours)']:.2f} h", border=True)

        map_figure = plot_routes(network, shortest, fastest)
        map_figure.update_layout(title_text="", height=470, margin=dict(t=10))
        st.plotly_chart(map_figure, theme=None)
        st.dataframe(summary)
        with st.expander("Compare distances, times and stops"):
            st.plotly_chart(plot_route_comparison(network, shortest, fastest, customs_hours), theme=None)
        with st.expander("Airport sequences"):
            st.write("**Fewest stops (BFS)**", " → ".join(shortest))
            st.write("**Fastest (Dijkstra)**", " → ".join(fastest))

with reach_tab:
    st.subheader(f"Farthest airport from {origin}")
    st.caption(f"Up to {stop_limit} intermediate stops · Airports ranked by great-circle distance from departure")
    farthest = farthest_reachable(network, origin, stop_limit)
    if farthest is None:
        st.info("No other airport is reachable with these settings.")
    else:
        path = shortest_route(network, origin, farthest)
        start, end = network.nodes[origin], network.nodes[farthest]
        distance = haversine(start["latitude"], start["longitude"], end["latitude"], end["longitude"])
        st.markdown(f"### {airport_label(farthest)}")
        left, right = st.columns(2)
        left.metric("Distance from departure", f"{distance:,.0f} km", border=True)
        right.metric("Intermediate stops used", len(path) - 2, border=True)
        st.write(" → ".join(path))
