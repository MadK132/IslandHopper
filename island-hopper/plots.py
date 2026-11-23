
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_routes(G, shortest, fastest):
    """Visualize BFS and Dijkstra routes on an interactive world map."""
    fig = go.Figure()

    routes = [
        ("BFS (Minimum Stops)", shortest, "royalblue"),
        ("Dijkstra (Minimum Time)", fastest, "red")
    ]

    for label, route, color in routes:
        if not route:
            continue

        # Draw each flight separately to avoid unwanted connections
        for i in range(len(route) - 1):
            start = G.nodes[route[i]]
            end = G.nodes[route[i + 1]]

            fig.add_trace(go.Scattergeo(
                lon=[start["longitude"], end["longitude"]],
                lat=[start["latitude"], end["latitude"]],
                mode="lines",
                line=dict(width=2, color=color),
                opacity=0.7,
                name=label,
                legendgroup=label,
                showlegend=(i == 0),
                hoverinfo="skip"
            ))

        # Add airport markers
        lats = [G.nodes[a]["latitude"] for a in route]
        lons = [G.nodes[a]["longitude"] for a in route]

        names = [
            f"{a}: {G.nodes[a]['name']}"
            for a in route
        ]

        fig.add_trace(go.Scattergeo(
            lat=lats,
            lon=lons,
            mode="markers",
            marker=dict(size=7, color=color),
            text=names,
            hovertemplate="%{text}<extra></extra>",
            name=f"{label} Airports",
            legendgroup=label,
            showlegend=False
        ))

    fig.update_geos(
        projection_type="natural earth",
        showland=True,
        landcolor="rgb(235, 235, 235)",
        showocean=True,
        oceancolor="rgb(210, 230, 250)",
        showcountries=True,
        countrycolor="gray",
        coastlinecolor="gray"
    )

    route = shortest or fastest
    title = "Island Hopper Routes"
    if route:
        title = f"Island Hopper: {route[0]} to {route[-1]}"

    fig.update_layout(
        title=title,
        geo=dict(showframe=False),
        height=650,
        legend=dict(
            orientation="h",
            y=-0.1,
            x=0.5,
            xanchor="center"
        ),
        margin=dict(l=0, r=0, t=60, b=40)
    )

    return fig


def plot_route_comparison(G, shortest, fastest, customs_hours=2):
    """Compare distance, time and stops for BFS and Dijkstra."""
    from routing import route_statistics

    routes = [
        ("BFS", shortest, "royalblue"),
        ("Dijkstra", fastest, "red")
    ]

    labels = []
    colors = []
    distances = []
    times = []
    stops = []

    for name, route, color in routes:
        if route is None:
            continue

        stats = route_statistics(
            G, route, customs_hours=customs_hours
        )

        labels.append(name)
        colors.append(color)
        distances.append(stats["distance_km"])
        times.append(stats["time_hours"])
        stops.append(stats["stops"])

    if not labels:
        return go.Figure()

    fig = make_subplots(
        rows=1,
        cols=3,
        subplot_titles=(
            "Distance (km)",
            "Travel Time (hours)",
            "Intermediate Stops"
        )
    )

    fig.add_trace(
        go.Bar(
            x=labels,
            y=distances,
            marker_color=colors,
            name="Distance"
        ),
        row=1, col=1
    )

    fig.add_trace(
        go.Bar(
            x=labels,
            y=times,
            marker_color=colors,
            name="Time"
        ),
        row=1, col=2
    )

    fig.add_trace(
        go.Bar(
            x=labels,
            y=stops,
            marker_color=colors,
            name="Stops"
        ),
        row=1, col=3
    )

    fig.update_layout(
        title="BFS vs Dijkstra Comparison",
        height=450,
        showlegend=False,
        template="plotly_white",
        margin=dict(l=40, r=40, t=80, b=40)
    )

    return fig


def plot_airport_statistics(df, top_n=10):
    """Show countries with the largest number of airports."""
    country_counts = (
        df["iso_country"]
        .value_counts()
        .head(top_n)
        .sort_values()
    )

    fig = go.Figure(go.Bar(
        x=country_counts.values,
        y=country_counts.index,
        orientation="h",
        marker_color="steelblue"
    ))

    fig.update_layout(
        title=f"Top {top_n} Countries by Number of Airports",
        xaxis_title="Number of Airports",
        yaxis_title="Country Code",
        template="plotly_white",
        height=500
    )

    return fig
