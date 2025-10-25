"""
Grid-Based Kolam Representation System

This module implements the grid-based data structures and operations
for representing, encoding, and manipulating Kolam patterns.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import json
import pickle
import zlib
from typing import List, Tuple, Dict, Optional, Union
from dataclasses import dataclass, asdict
from enum import Enum
import base64


class GridType(Enum):
    """Types of grid layouts for Kolam patterns"""
    SQUARE = "square"
    RECTANGULAR = "rectangular"
    CIRCULAR = "circular"
    HEXAGONAL = "hexagonal"
    TRIANGULAR = "triangular"


class EncodingFormat(Enum):
    """Supported encoding formats for pattern storage"""
    BINARY = "binary"
    COORDINATE = "coordinate"
    MATRIX = "matrix"
    GRAPH = "graph"
    COMPRESSED = "compressed"


@dataclass
class GridPoint:
    """Represents a single point in the Kolam grid"""
    x: int
    y: int
    is_dot: bool = True
    is_connected: bool = False
    connection_count: int = 0
    weight: float = 1.0
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class GridConnection:
    """Represents a connection between two grid points"""
    point1: Tuple[int, int]
    point2: Tuple[int, int]
    weight: float = 1.0
    connection_type: str = "line"
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class KolamGrid:
    """Main grid structure for Kolam patterns"""
    grid_type: GridType
    size: Tuple[int, int]
    spacing: float
    points: List[GridPoint]
    connections: List[GridConnection]
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class GridRepresentation:
    """
    Grid-based representation system for Kolam patterns
    
    Provides comprehensive grid operations, encoding/decoding,
    and pattern manipulation capabilities.
    """
    
    def __init__(self, grid_type: GridType = GridType.SQUARE):
        """Initialize the grid representation system"""
        self.grid_type = grid_type
        self.grids = {}  # Store multiple grids
        self.current_grid = None
    
    def create_grid(self, size: Tuple[int, int], spacing: float = 1.0, 
                   grid_id: str = "default") -> KolamGrid:
        """
        Create a new grid for Kolam patterns
        
        Args:
            size: Grid dimensions (rows, cols)
            spacing: Distance between grid points
            grid_id: Unique identifier for the grid
            
        Returns:
            Created KolamGrid object
        """
        rows, cols = size
        points = []
        
        if self.grid_type == GridType.SQUARE:
            points = self._create_square_grid(rows, cols, spacing)
        elif self.grid_type == GridType.CIRCULAR:
            points = self._create_circular_grid(rows, cols, spacing)
        elif self.grid_type == GridType.HEXAGONAL:
            points = self._create_hexagonal_grid(rows, cols, spacing)
        elif self.grid_type == GridType.TRIANGULAR:
            points = self._create_triangular_grid(rows, cols, spacing)
        else:
            points = self._create_rectangular_grid(rows, cols, spacing)
        
        grid = KolamGrid(
            grid_type=self.grid_type,
            size=size,
            spacing=spacing,
            points=points,
            connections=[],
            metadata={
                'created_at': self._get_timestamp(),
                'grid_id': grid_id,
                'version': '1.0'
            }
        )
        
        self.grids[grid_id] = grid
        self.current_grid = grid
        
        return grid
    
    def _create_square_grid(self, rows: int, cols: int, spacing: float) -> List[GridPoint]:
        """Create a square grid of points"""
        points = []
        
        for i in range(rows):
            for j in range(cols):
                x = j * spacing
                y = i * spacing
                points.append(GridPoint(x=x, y=y, is_dot=True))
        
        return points
    
    def _create_circular_grid(self, rows: int, cols: int, spacing: float) -> List[GridPoint]:
        """Create a circular grid of points"""
        points = []
        center_x = (cols - 1) * spacing / 2
        center_y = (rows - 1) * spacing / 2
        max_radius = min(center_x, center_y)
        
        for i in range(rows):
            for j in range(cols):
                x = j * spacing
                y = i * spacing
                
                # Calculate distance from center
                distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                
                # Only include points within circle
                if distance <= max_radius:
                    points.append(GridPoint(x=x, y=y, is_dot=True))
        
        return points
    
    def _create_hexagonal_grid(self, rows: int, cols: int, spacing: float) -> List[GridPoint]:
        """Create a hexagonal grid of points"""
        points = []
        
        for i in range(rows):
            for j in range(cols):
                x = j * spacing + (i % 2) * spacing / 2
                y = i * spacing * np.sqrt(3) / 2
                points.append(GridPoint(x=x, y=y, is_dot=True))
        
        return points
    
    def _create_triangular_grid(self, rows: int, cols: int, spacing: float) -> List[GridPoint]:
        """Create a triangular grid of points"""
        points = []
        
        for i in range(rows):
            for j in range(cols - i):
                x = j * spacing + i * spacing / 2
                y = i * spacing * np.sqrt(3) / 2
                points.append(GridPoint(x=x, y=y, is_dot=True))
        
        return points
    
    def _create_rectangular_grid(self, rows: int, cols: int, spacing: float) -> List[GridPoint]:
        """Create a rectangular grid of points"""
        return self._create_square_grid(rows, cols, spacing)
    
    def add_connection(self, point1: Tuple[int, int], point2: Tuple[int, int], 
                      grid_id: str = "default", **kwargs) -> bool:
        """
        Add a connection between two grid points
        
        Args:
            point1: First point coordinates
            point2: Second point coordinates
            grid_id: Grid identifier
            **kwargs: Additional connection parameters
            
        Returns:
            True if connection was added successfully
        """
        if grid_id not in self.grids:
            return False
        
        grid = self.grids[grid_id]
        
        # Validate points exist in grid
        if not self._validate_points(grid, [point1, point2]):
            return False
        
        # Create connection
        connection = GridConnection(
            point1=point1,
            point2=point2,
            **kwargs
        )
        
        grid.connections.append(connection)
        
        # Update point connection counts
        self._update_point_connections(grid, point1, point2)
        
        return True
    
    def _validate_points(self, grid: KolamGrid, points: List[Tuple[int, int]]) -> bool:
        """Validate that points exist in the grid"""
        grid_coords = [(p.x, p.y) for p in grid.points]
        
        for point in points:
            if point not in grid_coords:
                return False
        
        return True
    
    def _update_point_connections(self, grid: KolamGrid, point1: Tuple[int, int], 
                               point2: Tuple[int, int]):
        """Update connection counts for points"""
        for point in grid.points:
            if (point.x, point.y) == point1 or (point.x, point.y) == point2:
                point.connection_count += 1
                point.is_connected = True
    
    def remove_connection(self, point1: Tuple[int, int], point2: Tuple[int, int], 
                        grid_id: str = "default") -> bool:
        """Remove a connection between two points"""
        if grid_id not in self.grids:
            return False
        
        grid = self.grids[grid_id]
        
        # Find and remove connection
        for i, connection in enumerate(grid.connections):
            if ((connection.point1 == point1 and connection.point2 == point2) or
                (connection.point1 == point2 and connection.point2 == point1)):
                del grid.connections[i]
                
                # Update point connection counts
                self._update_point_connections_remove(grid, point1, point2)
                return True
        
        return False
    
    def _update_point_connections_remove(self, grid: KolamGrid, point1: Tuple[int, int], 
                                     point2: Tuple[int, int]):
        """Update connection counts when removing connections"""
        for point in grid.points:
            if (point.x, point.y) == point1 or (point.x, point.y) == point2:
                point.connection_count = max(0, point.connection_count - 1)
                point.is_connected = point.connection_count > 0
    
    def encode_pattern(self, grid_id: str = "default", 
                      format_type: EncodingFormat = EncodingFormat.BINARY) -> str:
        """
        Encode a grid pattern to string format
        
        Args:
            grid_id: Grid identifier
            format_type: Encoding format to use
            
        Returns:
            Encoded pattern string
        """
        if grid_id not in self.grids:
            return ""
        
        grid = self.grids[grid_id]
        
        if format_type == EncodingFormat.BINARY:
            return self._encode_binary(grid)
        elif format_type == EncodingFormat.COORDINATE:
            return self._encode_coordinate(grid)
        elif format_type == EncodingFormat.MATRIX:
            return self._encode_matrix(grid)
        elif format_type == EncodingFormat.GRAPH:
            return self._encode_graph(grid)
        elif format_type == EncodingFormat.COMPRESSED:
            return self._encode_compressed(grid)
        else:
            return self._encode_binary(grid)
    
    def _encode_binary(self, grid: KolamGrid) -> str:
        """Encode pattern as binary string"""
        # Create binary matrix
        rows, cols = grid.size
        matrix = np.zeros((rows, cols), dtype=bool)
        
        for point in grid.points:
            if point.is_dot:
                # Find grid position
                grid_x = int(point.x / grid.spacing)
                grid_y = int(point.y / grid.spacing)
                if 0 <= grid_x < cols and 0 <= grid_y < rows:
                    matrix[grid_y, grid_x] = True
        
        # Convert to binary string
        binary_str = ''.join(['1' if cell else '0' for row in matrix for cell in row])
        
        return binary_str
    
    def _encode_coordinate(self, grid: KolamGrid) -> str:
        """Encode pattern as coordinate list"""
        coordinates = []
        
        for point in grid.points:
            if point.is_dot:
                coordinates.append({
                    'x': point.x,
                    'y': point.y,
                    'connected': point.is_connected,
                    'weight': point.weight
                })
        
        return json.dumps(coordinates, indent=2)
    
    def _encode_matrix(self, grid: KolamGrid) -> str:
        """Encode pattern as matrix representation"""
        rows, cols = grid.size
        matrix = np.zeros((rows, cols), dtype=int)
        
        for point in grid.points:
            if point.is_dot:
                grid_x = int(point.x / grid.spacing)
                grid_y = int(point.y / grid.spacing)
                if 0 <= grid_x < cols and 0 <= grid_y < rows:
                    matrix[grid_y, grid_x] = 1
        
        # Add connection information
        for connection in grid.connections:
            p1_x = int(connection.point1[0] / grid.spacing)
            p1_y = int(connection.point1[1] / grid.spacing)
            p2_x = int(connection.point2[0] / grid.spacing)
            p2_y = int(connection.point2[1] / grid.spacing)
            
            if (0 <= p1_x < cols and 0 <= p1_y < rows and
                0 <= p2_x < cols and 0 <= p2_y < rows):
                matrix[p1_y, p1_x] = 2  # Connected point
                matrix[p2_y, p2_x] = 2  # Connected point
        
        return json.dumps(matrix.tolist(), indent=2)
    
    def _encode_graph(self, grid: KolamGrid) -> str:
        """Encode pattern as graph representation"""
        graph_data = {
            'nodes': [],
            'edges': [],
            'metadata': grid.metadata
        }
        
        # Add nodes
        for i, point in enumerate(grid.points):
            if point.is_dot:
                graph_data['nodes'].append({
                    'id': i,
                    'x': point.x,
                    'y': point.y,
                    'connected': point.is_connected,
                    'weight': point.weight
                })
        
        # Add edges
        for connection in grid.connections:
            # Find node indices
            node1_idx = self._find_node_index(grid, connection.point1)
            node2_idx = self._find_node_index(grid, connection.point2)
            
            if node1_idx is not None and node2_idx is not None:
                graph_data['edges'].append({
                    'source': node1_idx,
                    'target': node2_idx,
                    'weight': connection.weight,
                    'type': connection.connection_type
                })
        
        return json.dumps(graph_data, indent=2)
    
    def _find_node_index(self, grid: KolamGrid, point: Tuple[int, int]) -> Optional[int]:
        """Find node index for a given point"""
        for i, grid_point in enumerate(grid.points):
            if (grid_point.x, grid_point.y) == point:
                return i
        return None
    
    def _encode_compressed(self, grid: KolamGrid) -> str:
        """Encode pattern with compression"""
        # Create comprehensive data structure with proper type conversion
        def convert_numpy_types(obj):
            """Convert numpy types to Python native types"""
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            else:
                return obj
        
        data = {
            'grid_type': grid.grid_type.value,
            'size': [int(x) for x in grid.size],
            'spacing': float(grid.spacing),
            'points': [convert_numpy_types(asdict(p)) for p in grid.points],
            'connections': [convert_numpy_types(asdict(c)) for c in grid.connections],
            'metadata': convert_numpy_types(grid.metadata)
        }
        
        # Serialize and compress
        json_str = json.dumps(data)
        compressed = zlib.compress(json_str.encode('utf-8'))
        encoded = base64.b64encode(compressed).decode('utf-8')
        
        return encoded
    
    def decode_pattern(self, encoded_data: str, 
                      format_type: EncodingFormat = EncodingFormat.BINARY,
                      grid_id: str = "decoded") -> Optional[KolamGrid]:
        """
        Decode a pattern from string format
        
        Args:
            encoded_data: Encoded pattern string
            format_type: Encoding format used
            grid_id: Grid identifier for decoded pattern
            
        Returns:
            Decoded KolamGrid object or None if decoding fails
        """
        try:
            if format_type == EncodingFormat.BINARY:
                return self._decode_binary(encoded_data, grid_id)
            elif format_type == EncodingFormat.COORDINATE:
                return self._decode_coordinate(encoded_data, grid_id)
            elif format_type == EncodingFormat.MATRIX:
                return self._decode_matrix(encoded_data, grid_id)
            elif format_type == EncodingFormat.GRAPH:
                return self._decode_graph(encoded_data, grid_id)
            elif format_type == EncodingFormat.COMPRESSED:
                return self._decode_compressed(encoded_data, grid_id)
            else:
                return self._decode_binary(encoded_data, grid_id)
        except Exception as e:
            print(f"Error decoding pattern: {e}")
            return None
    
    def _decode_binary(self, encoded_data: str, grid_id: str) -> KolamGrid:
        """Decode binary pattern"""
        # Determine grid size from binary string length
        length = len(encoded_data)
        # Assume square grid for simplicity
        size = int(np.sqrt(length))
        
        # Create grid
        grid = self.create_grid((size, size), grid_id=grid_id)
        
        # Decode binary data
        for i, char in enumerate(encoded_data):
            if char == '1':
                row = i // size
                col = i % size
                # Find corresponding point and mark as active
                for point in grid.points:
                    if (int(point.x) == col and int(point.y) == row):
                        point.is_dot = True
                        break
        
        return grid
    
    def _decode_coordinate(self, encoded_data: str, grid_id: str) -> KolamGrid:
        """Decode coordinate pattern"""
        coordinates = json.loads(encoded_data)
        
        # Determine grid size
        max_x = max(coord['x'] for coord in coordinates)
        max_y = max(coord['y'] for coord in coordinates)
        size = (max_y + 1, max_x + 1)
        
        # Create grid
        grid = self.create_grid(size, grid_id=grid_id)
        
        # Set active points
        for coord in coordinates:
            for point in grid.points:
                if point.x == coord['x'] and point.y == coord['y']:
                    point.is_dot = True
                    point.is_connected = coord.get('connected', False)
                    point.weight = coord.get('weight', 1.0)
                    break
        
        return grid
    
    def _decode_matrix(self, encoded_data: str, grid_id: str) -> KolamGrid:
        """Decode matrix pattern"""
        matrix = np.array(json.loads(encoded_data))
        size = matrix.shape
        
        # Create grid
        grid = self.create_grid(size, grid_id=grid_id)
        
        # Set active points
        for i in range(size[0]):
            for j in range(size[1]):
                if matrix[i, j] > 0:
                    for point in grid.points:
                        if (int(point.x) == j and int(point.y) == i):
                            point.is_dot = True
                            point.is_connected = matrix[i, j] == 2
                            break
        
        return grid
    
    def _decode_graph(self, encoded_data: str, grid_id: str) -> KolamGrid:
        """Decode graph pattern"""
        graph_data = json.loads(encoded_data)
        
        # Determine grid size from nodes
        max_x = max(node['x'] for node in graph_data['nodes'])
        max_y = max(node['y'] for node in graph_data['nodes'])
        size = (max_y + 1, max_x + 1)
        
        # Create grid
        grid = self.create_grid(size, grid_id=grid_id)
        
        # Set active points
        for node in graph_data['nodes']:
            for point in grid.points:
                if point.x == node['x'] and point.y == node['y']:
                    point.is_dot = True
                    point.is_connected = node.get('connected', False)
                    point.weight = node.get('weight', 1.0)
                    break
        
        # Add connections
        for edge in graph_data['edges']:
            source_node = graph_data['nodes'][edge['source']]
            target_node = graph_data['nodes'][edge['target']]
            
            point1 = (source_node['x'], source_node['y'])
            point2 = (target_node['x'], target_node['y'])
            
            self.add_connection(point1, point2, grid_id, 
                              weight=edge.get('weight', 1.0),
                              connection_type=edge.get('type', 'line'))
        
        return grid
    
    def _decode_compressed(self, encoded_data: str, grid_id: str) -> KolamGrid:
        """Decode compressed pattern"""
        # Decode base64 and decompress
        compressed = base64.b64decode(encoded_data.encode('utf-8'))
        json_str = zlib.decompress(compressed).decode('utf-8')
        data = json.loads(json_str)
        
        # Create grid from data
        grid = KolamGrid(
            grid_type=GridType(data['grid_type']),
            size=tuple(data['size']),
            spacing=data['spacing'],
            points=[GridPoint(**p) for p in data['points']],
            connections=[GridConnection(**c) for c in data['connections']],
            metadata=data['metadata']
        )
        
        self.grids[grid_id] = grid
        return grid
    
    def save_grid(self, grid_id: str, filename: str) -> bool:
        """Save grid to file"""
        if grid_id not in self.grids:
            return False
        
        try:
            grid = self.grids[grid_id]
            encoded_data = self.encode_pattern(grid_id, EncodingFormat.COMPRESSED)
            
            with open(filename, 'w') as f:
                f.write(encoded_data)
            
            return True
        except Exception as e:
            print(f"Error saving grid: {e}")
            return False
    
    def load_grid(self, filename: str, grid_id: str = "loaded") -> bool:
        """Load grid from file"""
        try:
            with open(filename, 'r') as f:
                encoded_data = f.read()
            
            grid = self.decode_pattern(encoded_data, EncodingFormat.COMPRESSED, grid_id)
            return grid is not None
        except Exception as e:
            print(f"Error loading grid: {e}")
            return False
    
    def get_grid_statistics(self, grid_id: str = "default") -> Dict:
        """Get statistics for a grid"""
        if grid_id not in self.grids:
            return {}
        
        grid = self.grids[grid_id]
        
        active_points = sum(1 for p in grid.points if p.is_dot)
        connected_points = sum(1 for p in grid.points if p.is_connected)
        
        return {
            'total_points': len(grid.points),
            'active_points': active_points,
            'connected_points': connected_points,
            'total_connections': len(grid.connections),
            'grid_type': grid.grid_type.value,
            'size': grid.size,
            'spacing': grid.spacing,
            'density': active_points / len(grid.points) if grid.points else 0,
            'connectivity': connected_points / active_points if active_points > 0 else 0
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()


def main():
    """Main function to demonstrate grid representation"""
    print("🗂️ Grid Representation System Demo")
    print("=" * 50)
    
    # Create grid representation system
    grid_system = GridRepresentation(GridType.SQUARE)
    
    # Create a grid
    grid = grid_system.create_grid((5, 5), spacing=1.0, grid_id="demo")
    print(f"Created grid with {len(grid.points)} points")
    
    # Add some connections
    grid_system.add_connection((0, 0), (1, 0), grid_id="demo")
    grid_system.add_connection((1, 0), (2, 0), grid_id="demo")
    grid_system.add_connection((0, 1), (1, 1), grid_id="demo")
    
    print(f"Added {len(grid.connections)} connections")
    
    # Encode pattern
    binary_encoded = grid_system.encode_pattern("demo", EncodingFormat.BINARY)
    print(f"Binary encoding length: {len(binary_encoded)}")
    
    # Get statistics
    stats = grid_system.get_grid_statistics("demo")
    print("Grid Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
