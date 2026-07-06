"""Trip model for Safe Drive application."""
from app import db
from datetime import datetime
import json

class Trip(db.Model):
    """Trip model representing driving sessions."""
    __tablename__ = 'trips'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Trip timing
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    
    # Location information
    start_location = db.Column(db.String(255))
    end_location = db.Column(db.String(255))
    start_lat = db.Column(db.Float)
    start_lon = db.Column(db.Float)
    end_lat = db.Column(db.Float)
    end_lon = db.Column(db.Float)
    
    # Trip statistics
    distance = db.Column(db.Float, default=0)  # in km
    duration = db.Column(db.Integer, default=0)  # in minutes
    avg_speed = db.Column(db.Float, default=0)  # in km/h
    max_speed = db.Column(db.Float, default=0)  # in km/h
    
    # Driving behavior
    speeding_count = db.Column(db.Integer, default=0)
    harsh_acceleration = db.Column(db.Integer, default=0)
    harsh_braking = db.Column(db.Integer, default=0)
    
    # Driving score (0-100)
    driving_score = db.Column(db.Integer, default=0)
    
    # Route data
    route_json = db.Column(db.Text)
    
    # Status
    is_ongoing = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Trip {self.id} - User {self.user_id}>'
    
    def calculate_driving_score(self):
        """Calculate driving score based on behavior."""
        score = 100
        score -= self.speeding_count * 2
        score -= self.harsh_acceleration * 1
        score -= self.harsh_braking * 1
        return max(0, min(100, score))
    
    def end_trip(self):
        """End the trip and calculate statistics."""
        self.end_time = datetime.utcnow()
        self.is_ongoing = False
        
        # Calculate duration
        if self.end_time and self.start_time:
            duration_seconds = (self.end_time - self.start_time).total_seconds()
            self.duration = int(duration_seconds / 60)
        
        # Calculate average speed
        if self.duration > 0 and self.distance > 0:
            self.avg_speed = round((self.distance / self.duration) * 60, 2)
        
        # Calculate driving score
        self.driving_score = self.calculate_driving_score()
    
    def get_route_coordinates(self):
        """Parse route JSON and return coordinates."""
        try:
            if self.route_json:
                return json.loads(self.route_json)
        except json.JSONDecodeError:
            pass
        return []
    
    def set_route_coordinates(self, coordinates):
        """Store route coordinates as JSON."""
        self.route_json = json.dumps(coordinates)
    
    def to_dict(self):
        """Convert trip object to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'start_location': self.start_location,
            'end_location': self.end_location,
            'distance': self.distance,
            'duration': self.duration,
            'avg_speed': self.avg_speed,
            'max_speed': self.max_speed,
            'speeding_count': self.speeding_count,
            'harsh_acceleration': self.harsh_acceleration,
            'harsh_braking': self.harsh_braking,
            'driving_score': self.driving_score,
            'is_ongoing': self.is_ongoing
        }
