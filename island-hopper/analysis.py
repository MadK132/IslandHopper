import pandas as pd
from routing import route_statistics


def validate_route(G, route, max_range_km):
    """Check whether every flight stays within the aircraft range."""
    if route is None or len(route) == 0:
        return False

    for airport1, airport2 in zip(route, route[1:]):
        if not G.has_edge(airport1, airport2):
            return False

        distance = G[airport1][airport2]["distance"]

        if distance > max_range_km:
            return False

    return True

def route_details(G, route, customs_hours=2):
    """Return detailed information about each flight."""
    if route is None:
        return []

    details = []

    for airport1, airport2 in zip(route, route[1:]):
        distance = G[airport1][airport2]["distance"]

        country1 = G.nodes[airport1]["country"]
        country2 = G.nodes[airport2]["country"]

        border_crossing = country1 != country2

        flight_time = distance / 500
        customs_time = customs_hours if border_crossing else 0

        details.append({
            "from": airport1,
            "to": airport2,
            "distance_km": round(distance, 2),
            "flight_hours": round(flight_time, 2),
            "border_crossing": border_crossing,
            "customs_hours": customs_time
        })

    return details


def compare_routes(G, shortest, fastest, customs_hours=2):
    """Compare BFS and Dijkstra route statistics."""
    results = []

    for algorithm, route in [
        ("BFS", shortest),
        ("Dijkstra", fastest)
    ]:
        if route is None:
            continue

        stats = route_statistics(G, route, customs_hours=customs_hours)

        results.append({
            "Algorithm": algorithm,
            "Flights": stats["flights"],
            "Stops": stats["stops"],
            "Distance (km)": round(stats["distance_km"], 2),
            "Time (hours)": round(stats["time_hours"], 2),
            "Border crossings": sum(
                G.nodes[a]["country"] != G.nodes[b]["country"]
                for a, b in zip(route, route[1:])
            )
        })

    return pd.DataFrame(results)
