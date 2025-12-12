from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from . import db
from .models import Bus, Route, Stop, RouteStop

admin_bp = Blueprint("admin", __name__, template_folder="templates")

def admin_only():
    return current_user.is_authenticated and getattr(current_user, "role", "") == "admin"

@admin_bp.route("/buses")
@login_required
def list_buses():
    if not admin_only():
        flash("Admin access required", "danger")
        return redirect(url_for("main.index"))
    buses = Bus.query.order_by(Bus.created_at.desc()).all()
    return render_template("admin_list_buses.html", buses=buses)

@admin_bp.route("/buses/new", methods=["GET", "POST"])
@login_required
def add_bus():
    if not admin_only():
        flash("Admin access required", "danger")
        return redirect(url_for("main.index"))

    if request.method == "POST":
        bus_number = request.form.get("bus_number")
        driver_name = request.form.get("driver_name")
        capacity = request.form.get("capacity")

        if not bus_number:
            flash("Bus number is required", "warning")
            return redirect(url_for("admin.add_bus"))

        if Bus.query.filter_by(bus_number=bus_number).first():
            flash("Bus number already exists", "warning")
            return redirect(url_for("admin.add_bus"))

        bus = Bus(
            bus_number=bus_number,
            driver_name=driver_name,
            capacity=int(capacity) if capacity else None
        )
        db.session.add(bus)
        db.session.commit()
        flash("Bus added successfully", "success")
        return redirect(url_for("admin.list_buses"))

    return render_template("admin_add_bus.html")

@admin_bp.route("/routes")
@login_required
def list_routes():
    if not admin_only():
        flash("Admin access required", "danger")
        return redirect(url_for("main.index"))

    routes = Route.query.order_by(Route.created_at.desc()).all()
    return render_template("admin_list_routes.html", routes=routes)


@admin_bp.route("/routes/new", methods=["GET","POST"])
@login_required
def add_route():
    if not admin_only():
        flash("Admin access required","danger")
        return redirect(url_for("main.index"))
    if request.method=="POST":
        name = request.form.get("name")
        source = request.form.get("source")
        destination = request.form.get("destination")
        distance_km = request.form.get("distance_km") or None
        stops_raw = request.form.get("stops") 

        if not name or not source or not destination:
            flash("Name, source and destination are required", "warning")
            return redirect(url_for("admin.add_route"))

        route = Route(
            name=name,
            source=source,
            destination=destination,
            distance_km=float(distance_km) if distance_km else None
        )
        db.session.add(route)
        db.session.flush()  

        if stops_raw:
            for order, token in enumerate(stops_raw.split(";"), start=1):
                token = token.strip()
                if not token:
                    continue
                try:
                    s_name, coords = token.split(":")
                    lat, lng = coords.split(",")
                    stop = Stop(name=s_name.strip(), latitude=float(lat), longitude=float(lng))
                    db.session.add(stop)
                    db.session.flush()
                    rs = RouteStop(route_id=route.id, stop_id=stop.id, stop_order=order)
                    db.session.add(rs)
                except Exception as e:
                    flash(f"Skipped malformed stop entry: {token}", "warning")
                    continue

        db.session.commit()
        flash("Route added","success")
        return redirect(url_for("admin.list_routes"))
    return render_template("admin_add_route.html")
