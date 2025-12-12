# app/routes.py
from flask import Blueprint, request, jsonify, render_template, current_app
from . import db
from .models import Route, RouteStop, Stop, LiveLocation, Bus

from datetime import datetime

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/search")
def search():
    q_source = request.args.get("source", "").strip()
    q_dest = request.args.get("destination", "").strip()

    if not q_source and not q_dest:
        return render_template("search.html")

    q = Route.query
    if q_source:
        q = q.filter(Route.source.ilike(f"%{q_source}%"))
    if q_dest:
        q = q.filter(Route.destination.ilike(f"%{q_dest}%"))

    routes = q.all()
    return render_template("search_results.html", routes=routes)

@bp.route("/api/route/<int:route_id>", methods=["GET"])
def api_route(route_id):
    rs = RouteStop.query.filter_by(route_id=route_id).order_by(RouteStop.stop_order).all()
    if not rs:
        return jsonify({"error": "route not found or no stops"}), 404

    stops = []
    for r in rs:
        s = r.stop
        stops.append({
            "id": s.id,
            "name": s.name,
            "lat": float(s.latitude),
            "lng": float(s.longitude),
            "order": r.stop_order
        })

    route = Route.query.get(route_id)
    return jsonify({
        "route_id": route_id,
        "route_name": route.name if route else None,
        "stops": stops
    })

@bp.route("/plot_route")
def plot_route_page():
    route_id = request.args.get("route_id", "")
    return render_template("plot_route.html", route_id=route_id)


@bp.route("/api/eta/<int:route_id>")
def api_eta(route_id):
    route = Route.query.get(route_id)
    if not route or not route.distance_km:
        return jsonify({"error": "no distance available for route"}), 400

    avg_speed_kmph = 25  
    est_hours = route.distance_km / avg_speed_kmph
    est_minutes = int(est_hours * 60)

    return jsonify({"route_id": route_id, "eta_minutes": est_minutes})


@bp.route("/api/push_location", methods=["POST"])
def api_push_location():
    """
    Admin or simulator posts location using form-data or JSON:
    - bus_id (int)
    - lat (float)
    - lng (float)
    """
    data = request.get_json(silent=True) or request.form
    bus_id = data.get("bus_id")
    lat = data.get("lat")
    lng = data.get("lng")

    try:
        bus_id = int(bus_id)
        lat = float(lat)
        lng = float(lng)
    except Exception:
        return jsonify({"error": "invalid parameters"}), 400

    loc = LiveLocation(bus_id=bus_id, latitude=lat, longitude=lng)
    db.session.add(loc)
    db.session.commit()
    return jsonify({"ok": True, "bus_id": bus_id, "lat": lat, "lng": lng})

@bp.route("/api/live")
def api_live():
    
    subq = db.session.query(
        LiveLocation.bus_id,
        db.func.max(LiveLocation.timestamp).label("ts")
    ).group_by(LiveLocation.bus_id).subquery()

    latest_q = db.session.query(LiveLocation).join(
        subq,
        (LiveLocation.bus_id == subq.c.bus_id) & (LiveLocation.timestamp == subq.c.ts)
    )

    latest = latest_q.all()
    out = []
    for l in latest:
        out.append({
            "bus_id": l.bus_id,
            "lat": float(l.latitude),
            "lng": float(l.longitude),
            "ts": l.timestamp.isoformat()
        })
    return jsonify(out)

@bp.route("/api/eta_ml/<int:route_id>")
def eta_ml(route_id):
    import pickle
    import numpy as np

    route = Route.query.get(route_id)
    if not route:
        return jsonify({"error": "Invalid route"}), 404

    if not route.distance_km:
        return jsonify({"error": "Route does not have distance set"}), 400

    distance = float(route.distance_km)
    avg_speed = 25   
    traffic = 2      

    with open("eta_model.pkl", "rb") as f:
        model = pickle.load(f)

    pred = model.predict([[distance, avg_speed, traffic]])
    eta = round(pred[0], 2)

    return jsonify({
        "route_id": route_id,
        "eta_minutes_ml": eta,
        "inputs_used": {
            "distance_km": distance,
            "avg_speed": avg_speed,
            "traffic_level": traffic
        }
    })
