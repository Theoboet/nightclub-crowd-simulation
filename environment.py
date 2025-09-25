"""Environment module for nightclub simulation.

This module defines the nightclub layout including zones and connections.
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.validation import make_valid
import config


@dataclass
class Zone:
    """Represents a zone in the nightclub.

    Attributes:
        id: Unique identifier for the zone
        role: Type of zone (dance, bar, lounge, etc.)
        polygon: Shapely polygon defining the zone boundaries
    """
    id: str
    role: str
    polygon: Polygon

    def contains_point(self, x: float, y: float) -> bool:
        """Check if a point is inside this zone."""
        return self.polygon.contains(Point(x, y))

    def get_center(self) -> Tuple[float, float]:
        """Get the center point of the zone."""
        centroid = self.polygon.centroid
        return (centroid.x, centroid.y)

    def get_area(self) -> float:
        """Get the area of the zone."""
        return self.polygon.area


@dataclass
class Connection:
    """Represents a connection between zones.

    Attributes:
        from_zone: ID of the source zone
        to_zone: ID of the destination zone
        type: Type of connection (corridor, direct, restricted)
        width: Width of the connection in meters
    """
    from_zone: str
    to_zone: str
    type: str
    width: float


class Environment:
    """Main environment class for the nightclub simulation."""

    def __init__(self, width: float = 30.0, height: float = 20.0):
        """Initialize the environment with given dimensions."""
        self.width = width
        self.height = height
        self.zones: Dict[str, Zone] = {}
        self.connections: List[Connection] = []

        # Initialize with default layout
        self._create_default_layout()

    def _create_default_layout(self) -> None:
        """Create a default nightclub layout."""
        # Define zones as polygons
        zones_data = [
            # Main dance floor (center)
            {
                'id': 'dance_main',
                'role': 'dance',
                'coords': [(10, 8), (20, 8), (20, 16), (10, 16)]
            },
            # DJ booth (in front of dance floor)
            {
                'id': 'dj_booth',
                'role': 'dj',
                'coords': [(12, 5), (18, 5), (18, 8), (12, 8)]
            },
            # Main bar (behind dance floor)
            {
                'id': 'bar_main',
                'role': 'bar',
                'coords': [(8, 16), (22, 16), (22, 19), (8, 19)]
            },
            # Smoking area (left of dance floor)
            {
                'id': 'smoking_area',
                'role': 'smoking',
                'coords': [(5, 8), (10, 8), (10, 16), (5, 16)]
            },
            # Bathrooms (right of dance floor)
            {
                'id': 'bathroom',
                'role': 'bathroom',
                'coords': [(20, 8), (25, 8), (25, 16), (20, 16)]
            }
        ]

        # Create zone objects
        for zone_data in zones_data:
            polygon = Polygon(zone_data['coords'])
            polygon = make_valid(polygon)  # Ensure polygon is valid

            zone = Zone(
                id=zone_data['id'],
                role=zone_data['role'],
                polygon=polygon
            )
            self.zones[zone.id] = zone

        # Define connections between zones
        connections_data = [
            # Dance floor connections to all adjacent areas
            ('dance_main', 'dj_booth', 'direct', 3.0),
            ('dance_main', 'bar_main', 'direct', 4.0),
            ('dance_main', 'smoking_area', 'direct', 2.0),
            ('dance_main', 'bathroom', 'direct', 2.0),

            # DJ booth connection
            ('dj_booth', 'dance_main', 'direct', 3.0),

            # Bar connections
            ('bar_main', 'smoking_area', 'direct', 1.5),
            ('bar_main', 'bathroom', 'direct', 1.5),

            # Smoking area connections
            ('smoking_area', 'bathroom', 'direct', 1.0),
        ]

        # Create connection objects
        for from_zone, to_zone, conn_type, width in connections_data:
            connection = Connection(from_zone, to_zone, conn_type, width)
            self.connections.append(connection)

            # Add reverse connection (bidirectional)
            reverse_connection = Connection(to_zone, from_zone, conn_type, width)
            self.connections.append(reverse_connection)

    def validate(self) -> List[str]:
        """Validate the environment setup.

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []

        # Check zone validity
        for zone_id, zone in self.zones.items():
            # Check if zone is within bounds
            bounds = zone.polygon.bounds
            if (bounds[0] < 0 or bounds[1] < 0 or
                bounds[2] > self.width or bounds[3] > self.height):
                errors.append(f"Zone {zone_id} extends outside environment bounds")

            # Check if zone role is valid
            if zone.role not in config.ZONE_TYPES:
                errors.append(f"Zone {zone_id} has invalid role: {zone.role}")

            # Check if polygon is valid
            if not zone.polygon.is_valid:
                errors.append(f"Zone {zone_id} has invalid polygon geometry")

        # Check for zone overlaps
        zone_list = list(self.zones.values())
        for i, zone1 in enumerate(zone_list):
            for zone2 in zone_list[i+1:]:
                if zone1.polygon.intersects(zone2.polygon):
                    intersection = zone1.polygon.intersection(zone2.polygon)
                    if intersection.area > 0.01:  # Allow small overlaps due to floating point
                        errors.append(f"Zones {zone1.id} and {zone2.id} overlap significantly")

        # Check connection validity
        for connection in self.connections:
            # Check if zones exist
            if connection.from_zone not in self.zones:
                errors.append(f"Connection references non-existent zone: {connection.from_zone}")
            if connection.to_zone not in self.zones:
                errors.append(f"Connection references non-existent zone: {connection.to_zone}")

            # Check connection type
            if connection.type not in config.CONNECTION_TYPES:
                errors.append(f"Connection has invalid type: {connection.type}")

            # Check width
            if connection.width <= 0:
                errors.append(f"Connection width must be positive: {connection.width}")

        return errors

    def get_zone_by_point(self, x: float, y: float) -> Optional[Zone]:
        """Get the zone containing a given point."""
        point = Point(x, y)
        for zone in self.zones.values():
            if zone.polygon.contains(point):
                return zone
        return None

    def get_connected_zones(self, zone_id: str) -> List[str]:
        """Get all zones connected to the given zone."""
        connected = []
        for connection in self.connections:
            if connection.from_zone == zone_id:
                connected.append(connection.to_zone)
        return connected

    def get_random_position_in_zone(self, zone_id: str) -> Tuple[float, float]:
        """Get a random valid position within the specified zone."""
        if zone_id not in self.zones:
            raise ValueError(f"Zone {zone_id} does not exist")

        zone = self.zones[zone_id]
        bounds = zone.polygon.bounds

        # Try to find a valid point within the zone
        max_attempts = 100
        for _ in range(max_attempts):
            x = np.random.uniform(bounds[0], bounds[2])
            y = np.random.uniform(bounds[1], bounds[3])
            if zone.contains_point(x, y):
                return (x, y)

        # Fallback to centroid if random sampling fails
        return zone.get_center()