"""User model for Safe Drive application."""
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(db.Model):
    """User model representing application users."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(80))
    last_name = db.Column(db.String(80))
    phone = db.Column(db.String(20))
    vehicle_model = db.Column(db.String(100))
    vehicle_number = db.Column(db.String(50))
    emergency_contact = db.Column(db.String(120))
    emergency_contact_phone = db.Column(db.String(20))
    
    # Settings
    speed_limit = db.Column(db.Integer, default=120)
    speed_alert_enabled = db.Column(db.Boolean, default=True)
    sos_enabled = db.Column(db.Boolean, default=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_seen = db.Column(db.DateTime)
    
    # Relationships
    trips = db.relationship('Trip', backref='driver', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """Hash and set user password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against hash."""
        return check_password_hash(self.password_hash, password)
    
    def get_driving_score(self):
        """Calculate user's overall driving score."""
        trips = self.trips.all()
        if not trips:
            return 0
        total_score = sum(trip.driving_score or 0 for trip in trips)
        return int(total_score / len(trips))
    
    def get_total_distance(self):
        """Get total distance driven."""
        trips = self.trips.all()
        return sum(trip.distance or 0 for trip in trips)
    
    def get_total_trips(self):
        """Get total number of trips."""
        return self.trips.count()
    
    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'vehicle_model': self.vehicle_model,
            'vehicle_number': self.vehicle_number,
            'driving_score': self.get_driving_score(),
            'total_distance': self.get_total_distance(),
            'total_trips': self.get_total_trips()
        }
