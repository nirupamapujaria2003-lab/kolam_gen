"""
Pattern Analysis Functions for Kolam Patterns

This module implements comprehensive pattern analysis functions
for understanding geometric relationships, complexity, and connectivity
in Kolam patterns.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
from typing import List, Tuple, Dict, Optional, Set
from dataclasses import dataclass
from scipy import ndimage
from scipy.spatial.distance import pdist, squareform
# import networkx as nx  # Optional dependency
# from sklearn.cluster import DBSCAN  # Optional dependency
# from sklearn.metrics import silhouette_score  # Optional dependency


@dataclass
class GeometricRelationship:
    """Represents a geometric relationship in a pattern"""
    relationship_type: str
    points: List[Tuple[int, int]]
    parameters: Dict
    confidence: float


@dataclass
class ConnectivityAnalysis:
    """Results of connectivity analysis"""
    connected_components: int
    largest_component_size: int
    connectivity_score: float
    path_lengths: List[int]
    cycles: List[List[Tuple[int, int]]]


@dataclass
class ComplexityMetrics:
    """Comprehensive complexity metrics for a pattern"""
    geometric_complexity: float
    topological_complexity: float
    symmetry_complexity: float
    overall_complexity: float
    fractal_dimension: float
    entropy: float


class PatternAnalyzer:
    """
    Advanced pattern analysis for Kolam patterns
    
    Implements comprehensive analysis of geometric relationships,
    complexity measurement, and connectivity analysis.
    """
    
    def __init__(self):
        """Initialize the pattern analyzer"""
        self.analysis_methods = {
            'geometric': self._analyze_geometric_relationships,
            'topological': self._analyze_topological_properties,
            'connectivity': self._analyze_connectivity
        }
    
    def analyze_pattern(self, pattern: np.ndarray) -> Dict:
        """
        Perform comprehensive pattern analysis
        
        Args:
            pattern: Binary pattern array
            
        Returns:
            Dictionary containing all analysis results
        """
        results = {}
        
        # Basic pattern properties
        results['basic_properties'] = self._get_basic_properties(pattern)
        
        # Geometric relationships
        results['geometric_relationships'] = self._analyze_geometric_relationships(pattern)
        
        # Complexity metrics
        results['complexity_metrics'] = self._calculate_complexity_metrics(pattern)
        
        # Connectivity analysis
        results['connectivity'] = self._analyze_connectivity(pattern)
        
        # Topological properties
        results['topology'] = self._analyze_topological_properties(pattern)
        
        return results
    
    def _get_basic_properties(self, pattern: np.ndarray) -> Dict:
        """Get basic properties of the pattern"""
        active_points = np.argwhere(pattern)
        
        return {
            'total_points': len(active_points),
            'pattern_density': np.sum(pattern) / pattern.size,
            'bounding_box': self._get_bounding_box(active_points),
            'center_of_mass': self._calculate_center_of_mass(active_points),
            'area': np.sum(pattern),
            'perimeter': self._calculate_perimeter(pattern)
        }
    
    def _get_bounding_box(self, points: np.ndarray) -> Tuple[int, int, int, int]:
        """Get bounding box of active points"""
        if len(points) == 0:
            return (0, 0, 0, 0)
        
        min_y, min_x = np.min(points, axis=0)
        max_y, max_x = np.max(points, axis=0)
        
        return (min_x, min_y, max_x, max_y)
    
    def _calculate_center_of_mass(self, points: np.ndarray) -> Tuple[float, float]:
        """Calculate center of mass of active points"""
        if len(points) == 0:
            return (0.0, 0.0)
        
        center_y = np.mean(points[:, 0])
        center_x = np.mean(points[:, 1])
        
        return (center_x, center_y)
    
    def _calculate_perimeter(self, pattern: np.ndarray) -> int:
        """Calculate perimeter of the pattern"""
        # Use morphological operations to find perimeter
        from scipy.ndimage import binary_erosion
        
        eroded = binary_erosion(pattern)
        perimeter = np.sum(pattern & ~eroded)
        
        return perimeter
    
    def _analyze_geometric_relationships(self, pattern: np.ndarray) -> List[GeometricRelationship]:
        """Analyze geometric relationships in the pattern"""
        relationships = []
        active_points = np.argwhere(pattern)
        
        if len(active_points) < 2:
            return relationships
        
        # Find linear relationships
        linear_relationships = self._find_linear_relationships(active_points)
        relationships.extend(linear_relationships)
        
        # Find circular relationships
        circular_relationships = self._find_circular_relationships(active_points)
        relationships.extend(circular_relationships)
        
        # Find triangular relationships
        triangular_relationships = self._find_triangular_relationships(active_points)
        relationships.extend(triangular_relationships)
        
        return relationships
    
    def _find_linear_relationships(self, points: np.ndarray) -> List[GeometricRelationship]:
        """Find linear relationships between points"""
        relationships = []
        
        if len(points) < 2:
            return relationships
        
        # Group points by approximate lines
        lines = self._group_points_by_lines(points)
        
        for line_points in lines:
            if len(line_points) >= 2:
                # Calculate line parameters
                line_params = self._calculate_line_parameters(line_points)
                confidence = self._calculate_line_confidence(line_points, line_params)
                
                relationships.append(GeometricRelationship(
                    relationship_type='linear',
                    points=line_points.tolist(),
                    parameters=line_params,
                    confidence=confidence
                ))
        
        return relationships
    
    def _group_points_by_lines(self, points: np.ndarray) -> List[np.ndarray]:
        """Group points that lie on the same line"""
        if len(points) < 2:
            return []
        
        lines = []
        used_points = set()
        
        for i in range(len(points)):
            if i in used_points:
                continue
            
            line_points = [points[i]]
            used_points.add(i)
            
            for j in range(i + 1, len(points)):
                if j in used_points:
                    continue
                
                # Check if point j is collinear with current line
                if self._is_collinear(line_points, points[j]):
                    line_points.append(points[j])
                    used_points.add(j)
            
            if len(line_points) >= 2:
                lines.append(np.array(line_points))
        
        return lines
    
    def _is_collinear(self, line_points: List, new_point: np.ndarray, 
                     tolerance: float = 0.1) -> bool:
        """Check if a point is collinear with existing line points"""
        if len(line_points) < 2:
            return True
        
        # Calculate line equation from first two points
        p1, p2 = line_points[0], line_points[1]
        
        if p1[0] == p2[0]:  # Vertical line
            return abs(new_point[0] - p1[0]) < tolerance
        elif p1[1] == p2[1]:  # Horizontal line
            return abs(new_point[1] - p1[1]) < tolerance
        else:
            # General line: y = mx + b
            m = (p2[1] - p1[1]) / (p2[0] - p1[0])
            b = p1[1] - m * p1[0]
            
            expected_y = m * new_point[0] + b
            return abs(new_point[1] - expected_y) < tolerance
    
    def _calculate_line_parameters(self, points: np.ndarray) -> Dict:
        """Calculate line parameters (slope, intercept, etc.)"""
        if len(points) < 2:
            return {}
        
        x_coords = points[:, 1]  # x coordinates
        y_coords = points[:, 0]  # y coordinates
        
        if len(set(x_coords)) == 1:  # Vertical line
            return {
                'type': 'vertical',
                'x': float(x_coords[0]),
                'slope': float('inf'),
                'intercept': None
            }
        else:
            # Calculate slope and intercept
            slope = np.polyfit(x_coords, y_coords, 1)[0]
            intercept = np.polyfit(x_coords, y_coords, 1)[1]
            
            return {
                'type': 'linear',
                'slope': float(slope),
                'intercept': float(intercept),
                'r_squared': self._calculate_r_squared(x_coords, y_coords, slope, intercept)
            }
    
    def _calculate_r_squared(self, x: np.ndarray, y: np.ndarray, 
                           slope: float, intercept: float) -> float:
        """Calculate R-squared for line fit"""
        y_pred = slope * x + intercept
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        
        return 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
    
    def _calculate_line_confidence(self, points: np.ndarray, 
                                  line_params: Dict) -> float:
        """Calculate confidence score for line relationship"""
        if line_params.get('type') == 'vertical':
            return 1.0  # Perfect vertical line
        
        r_squared = line_params.get('r_squared', 0.0)
        return max(0.0, min(1.0, r_squared))
    
    def _find_circular_relationships(self, points: np.ndarray) -> List[GeometricRelationship]:
        """Find circular relationships between points"""
        relationships = []
        
        if len(points) < 3:
            return relationships
        
        # Try to fit circles to groups of points
        circles = self._fit_circles_to_points(points)
        
        for circle in circles:
            relationships.append(GeometricRelationship(
                relationship_type='circular',
                points=circle['points'].tolist(),
                parameters=circle['parameters'],
                confidence=circle['confidence']
            ))
        
        return relationships
    
    def _fit_circles_to_points(self, points: np.ndarray) -> List[Dict]:
        """Fit circles to groups of points"""
        circles = []
        
        # Use clustering to group points
        if len(points) < 3:
            return circles
        
        # Simple clustering based on distance
        clusters = self._cluster_points_by_distance(points)
        
        for cluster in clusters:
            if len(cluster) >= 3:
                circle_params = self._fit_circle_to_cluster(cluster)
                if circle_params:
                    circles.append({
                        'points': cluster,
                        'parameters': circle_params,
                        'confidence': circle_params['confidence']
                    })
        
        return circles
    
    def _cluster_points_by_distance(self, points: np.ndarray, 
                                   max_distance: float = 5.0) -> List[np.ndarray]:
        """Cluster points by distance"""
        if len(points) < 2:
            return [points]
        
        # Simple distance-based clustering (fallback when DBSCAN not available)
        clusters = []
        used_points = set()
        
        for i, point in enumerate(points):
            if i in used_points:
                continue
            
            cluster = [point]
            used_points.add(i)
            
            for j, other_point in enumerate(points):
                if j in used_points:
                    continue
                
                distance = np.linalg.norm(point - other_point)
                if distance <= max_distance:
                    cluster.append(other_point)
                    used_points.add(j)
            
            clusters.append(np.array(cluster))
        
        return clusters
    
    def _fit_circle_to_cluster(self, points: np.ndarray) -> Optional[Dict]:
        """Fit a circle to a cluster of points"""
        if len(points) < 3:
            return None
        
        # Use least squares to fit circle
        x_coords = points[:, 1]
        y_coords = points[:, 0]
        
        # Circle equation: (x - cx)² + (y - cy)² = r²
        # Linear form: x² + y² = 2cx*x + 2cy*y + (r² - cx² - cy²)
        
        A = np.column_stack([2*x_coords, 2*y_coords, np.ones(len(points))])
        b = x_coords**2 + y_coords**2
        
        try:
            solution = np.linalg.lstsq(A, b, rcond=None)[0]
            cx, cy = solution[0], solution[1]
            r_squared = solution[2] + cx**2 + cy**2
            
            if r_squared < 0:
                return None
            
            radius = np.sqrt(r_squared)
            
            # Calculate confidence based on how well points fit the circle
            distances = np.sqrt((x_coords - cx)**2 + (y_coords - cy)**2)
            mean_error = np.mean(np.abs(distances - radius))
            confidence = max(0.0, 1.0 - mean_error / radius) if radius > 0 else 0.0
            
            return {
                'center': (float(cx), float(cy)),
                'radius': float(radius),
                'confidence': confidence
            }
        except:
            return None
    
    def _find_triangular_relationships(self, points: np.ndarray) -> List[GeometricRelationship]:
        """Find triangular relationships between points"""
        relationships = []
        
        if len(points) < 3:
            return relationships
        
        # Find triangles in the pattern
        triangles = self._find_triangles(points)
        
        for triangle in triangles:
            relationships.append(GeometricRelationship(
                relationship_type='triangular',
                points=triangle['points'].tolist(),
                parameters=triangle['parameters'],
                confidence=triangle['confidence']
            ))
        
        return relationships
    
    def _find_triangles(self, points: np.ndarray) -> List[Dict]:
        """Find triangular relationships in points"""
        triangles = []
        
        # Check all combinations of 3 points
        for i in range(len(points)):
            for j in range(i + 1, len(points)):
                for k in range(j + 1, len(points)):
                    triangle_points = np.array([points[i], points[j], points[k]])
                    
                    # Check if points form a valid triangle
                    if self._is_valid_triangle(triangle_points):
                        triangle_params = self._calculate_triangle_parameters(triangle_points)
                        triangles.append({
                            'points': triangle_points,
                            'parameters': triangle_params,
                            'confidence': triangle_params['confidence']
                        })
        
        return triangles
    
    def _is_valid_triangle(self, points: np.ndarray) -> bool:
        """Check if three points form a valid triangle"""
        if len(points) != 3:
            return False
        
        # Check if points are not collinear
        p1, p2, p3 = points
        area = 0.5 * abs((p2[0] - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (p2[1] - p1[1]))
        return area > 0.1  # Minimum area threshold
    
    def _calculate_triangle_parameters(self, points: np.ndarray) -> Dict:
        """Calculate triangle parameters"""
        p1, p2, p3 = points
        
        # Calculate side lengths
        side1 = np.linalg.norm(p2 - p1)
        side2 = np.linalg.norm(p3 - p2)
        side3 = np.linalg.norm(p1 - p3)
        
        # Calculate angles using law of cosines
        angle1 = np.arccos((side2**2 + side3**2 - side1**2) / (2 * side2 * side3))
        angle2 = np.arccos((side1**2 + side3**2 - side2**2) / (2 * side1 * side3))
        angle3 = np.arccos((side1**2 + side2**2 - side3**2) / (2 * side1 * side2))
        
        # Calculate area
        area = 0.5 * side1 * side2 * np.sin(angle3)
        
        # Determine triangle type
        triangle_type = self._classify_triangle(side1, side2, side3)
        
        return {
            'side_lengths': [float(side1), float(side2), float(side3)],
            'angles': [float(angle1), float(angle2), float(angle3)],
            'area': float(area),
            'type': triangle_type,
            'confidence': 1.0  # Valid triangles have high confidence
        }
    
    def _classify_triangle(self, side1: float, side2: float, side3: float) -> str:
        """Classify triangle type"""
        sides = sorted([side1, side2, side3])
        
        if abs(sides[0] - sides[1]) < 0.1 and abs(sides[1] - sides[2]) < 0.1:
            return 'equilateral'
        elif abs(sides[0] - sides[1]) < 0.1 or abs(sides[1] - sides[2]) < 0.1:
            return 'isosceles'
        else:
            return 'scalene'
    
    def _calculate_complexity_metrics(self, pattern: np.ndarray) -> ComplexityMetrics:
        """Calculate comprehensive complexity metrics"""
        # Geometric complexity
        geometric_complexity = self._calculate_geometric_complexity(pattern)
        
        # Topological complexity
        topological_complexity = self._calculate_topological_complexity(pattern)
        
        # Symmetry complexity
        symmetry_complexity = self._calculate_symmetry_complexity(pattern)
        
        # Fractal dimension
        fractal_dimension = self._calculate_fractal_dimension(pattern)
        
        # Entropy
        entropy = self._calculate_entropy(pattern)
        
        # Overall complexity
        overall_complexity = (geometric_complexity * 0.3 + 
                            topological_complexity * 0.3 + 
                            symmetry_complexity * 0.2 + 
                            fractal_dimension * 0.2)
        
        return ComplexityMetrics(
            geometric_complexity=geometric_complexity,
            topological_complexity=topological_complexity,
            symmetry_complexity=symmetry_complexity,
            overall_complexity=overall_complexity,
            fractal_dimension=fractal_dimension,
            entropy=entropy
        )
    
    def _calculate_geometric_complexity(self, pattern: np.ndarray) -> float:
        """Calculate geometric complexity"""
        # Based on number of geometric relationships
        relationships = self._analyze_geometric_relationships(pattern)
        
        # Normalize by pattern size
        max_relationships = pattern.size // 4  # Rough estimate
        complexity = min(1.0, len(relationships) / max_relationships)
        
        return complexity
    
    def _calculate_topological_complexity(self, pattern: np.ndarray) -> float:
        """Calculate topological complexity"""
        # Based on connectivity and topology
        connectivity = self._analyze_connectivity(pattern)
        
        # Use number of connected components and cycles
        num_components = connectivity.connected_components
        num_cycles = len(connectivity.cycles)
        
        # Normalize complexity
        max_components = pattern.size // 10
        complexity = min(1.0, (num_components + num_cycles) / max_components)
        
        return complexity
    
    def _calculate_symmetry_complexity(self, pattern: np.ndarray) -> float:
        """Calculate symmetry complexity"""
        # This would integrate with symmetry detection
        # For now, return a placeholder
        return 0.5
    
    def _calculate_fractal_dimension(self, pattern: np.ndarray) -> float:
        """Calculate fractal dimension using box-counting"""
        # Simplified box-counting method
        sizes = [2, 4, 8, 16]
        counts = []
        
        for size in sizes:
            if size >= min(pattern.shape):
                continue
            
            # Count boxes of given size that contain pattern points
            count = 0
            for i in range(0, pattern.shape[0] - size + 1, size):
                for j in range(0, pattern.shape[1] - size + 1, size):
                    box = pattern[i:i+size, j:j+size]
                    if np.any(box):
                        count += 1
            
            counts.append(count)
        
        if len(counts) < 2:
            return 1.0
        
        # Calculate fractal dimension
        log_sizes = np.log(sizes[:len(counts)])
        log_counts = np.log(counts)
        
        if len(log_sizes) > 1:
            slope = np.polyfit(log_sizes, log_counts, 1)[0]
            return abs(slope)
        
        return 1.0
    
    def _calculate_entropy(self, pattern: np.ndarray) -> float:
        """Calculate entropy of the pattern"""
        # Calculate local entropy
        from scipy.ndimage import uniform_filter
        
        # Convert to float for entropy calculation
        pattern_float = pattern.astype(float)
        
        # Calculate local entropy
        local_entropy = uniform_filter(pattern_float, size=3)
        
        # Calculate global entropy
        unique, counts = np.unique(pattern, return_counts=True)
        probabilities = counts / len(pattern.flat)
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        return entropy
    
    def _analyze_connectivity(self, pattern: np.ndarray) -> ConnectivityAnalysis:
        """Analyze connectivity of the pattern"""
        # Find connected components
        labeled, num_components = ndimage.label(pattern)
        
        # Find largest component
        component_sizes = [np.sum(labeled == i) for i in range(1, num_components + 1)]
        largest_size = max(component_sizes) if component_sizes else 0
        
        # Calculate connectivity score
        total_points = np.sum(pattern)
        connectivity_score = largest_size / total_points if total_points > 0 else 0.0
        
        # Find cycles (simplified)
        cycles = self._find_cycles(pattern)
        
        # Calculate path lengths
        path_lengths = self._calculate_path_lengths(pattern)
        
        return ConnectivityAnalysis(
            connected_components=num_components,
            largest_component_size=largest_size,
            connectivity_score=connectivity_score,
            path_lengths=path_lengths,
            cycles=cycles
        )
    
    def _find_cycles(self, pattern: np.ndarray) -> List[List[Tuple[int, int]]]:
        """Find cycles in the pattern (simplified implementation)"""
        # This is a placeholder - in practice, you'd use graph algorithms
        # to find actual cycles in the pattern
        cycles = []
        
        # For now, return empty list
        # In a full implementation, you'd:
        # 1. Convert pattern to graph
        # 2. Use cycle detection algorithms
        # 3. Return actual cycles found
        
        return cycles
    
    def _calculate_path_lengths(self, pattern: np.ndarray) -> List[int]:
        """Calculate path lengths in the pattern"""
        # Simplified implementation
        # In practice, you'd use graph algorithms to find actual paths
        
        active_points = np.argwhere(pattern)
        if len(active_points) < 2:
            return []
        
        # Calculate distances between all pairs
        distances = pdist(active_points)
        
        # Return some representative path lengths
        return [int(d) for d in distances[:10]]  # Return first 10 distances
    
    def _analyze_topological_properties(self, pattern: np.ndarray) -> Dict:
        """Analyze topological properties of the pattern"""
        # Calculate Euler characteristic
        vertices = np.sum(pattern)
        edges = self._count_edges(pattern)
        faces = self._count_faces(pattern)
        
        euler_characteristic = vertices - edges + faces
        
        # Calculate genus (simplified)
        genus = (2 - euler_characteristic) // 2
        
        return {
            'vertices': vertices,
            'edges': edges,
            'faces': faces,
            'euler_characteristic': euler_characteristic,
            'genus': genus
        }
    
    def _count_edges(self, pattern: np.ndarray) -> int:
        """Count edges in the pattern"""
        # Count horizontal and vertical connections
        horizontal_edges = np.sum(pattern[:, :-1] & pattern[:, 1:])
        vertical_edges = np.sum(pattern[:-1, :] & pattern[1:, :])
        
        return horizontal_edges + vertical_edges
    
    def _count_faces(self, pattern: np.ndarray) -> int:
        """Count faces in the pattern"""
        # Count 2x2 squares
        faces = 0
        for i in range(pattern.shape[0] - 1):
            for j in range(pattern.shape[1] - 1):
                if (pattern[i, j] and pattern[i, j+1] and 
                    pattern[i+1, j] and pattern[i+1, j+1]):
                    faces += 1
        
        return faces


def main():
    """Main function to demonstrate pattern analysis"""
    print("🔍 Pattern Analysis Algorithm Demo")
    print("=" * 50)
    
    # Create test pattern
    pattern = np.zeros((10, 10), dtype=bool)
    
    # Create a simple pattern with some geometric relationships
    pattern[3:7, 3:7] = True  # Square
    pattern[1, 1] = True
    pattern[1, 8] = True
    pattern[8, 1] = True
    pattern[8, 8] = True  # Corners
    
    # Analyze pattern
    analyzer = PatternAnalyzer()
    results = analyzer.analyze_pattern(pattern)
    
    print("Pattern Analysis Results:")
    print(f"Total points: {results['basic_properties']['total_points']}")
    print(f"Pattern density: {results['basic_properties']['pattern_density']:.2f}")
    print(f"Geometric relationships: {len(results['geometric_relationships'])}")
    print(f"Overall complexity: {results['complexity_metrics'].overall_complexity:.2f}")
    print(f"Connected components: {results['connectivity'].connected_components}")


if __name__ == "__main__":
    main()
