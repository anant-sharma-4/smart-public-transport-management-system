from app import create_app, db
from app.models import User, Bus, Route, BusSchedule, LiveLocation

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Bus': Bus, 'Route': Route,
            'BusSchedule': BusSchedule, 'LiveLocation': LiveLocation}

if __name__ == "__main__":
    app.run(debug=True)
