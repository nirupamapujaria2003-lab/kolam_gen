"""
Kolam Design Generation - Core Algorithm Module

This module contains the core algorithm architecture and data structures
for generating Kolam patterns based on mathematical principles and symmetry.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple, Dict, Optional
from enum import Enum
from dataclasses import dataclass
import json


class SymmetryType(Enum):
    """Enumeration of symmetry types in Kolam patterns"""
    RADIAL = "radial"
    BILATERAL = "bilateral"
    ROTATIONAL = "rotational"
    NONE = "none"


class ComplexityLevel(Enum):
    """Enumeration of pattern complexity levels"""
    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class GridPoint:
    """Represents a single point in the Kolam grid"""
    x: int
    y: int
    is_dot: bool = True
    is_connected: bool = False
    connection_count: int = 0


@dataclass
class KolamPattern:
    """Main data structure for a Kolam pattern"""
    grid_size: Tuple[int, int]
    dots: List[GridPoint]
    symmetry_type: SymmetryType
    complexity_level: ComplexityLevel
    pattern_data: np.ndarray
    metadata: Dict


class KolamAlgorithm:
    """
    Core algorithm class for Kolam pattern generation
    
    This class implements the mathematical foundation for generating
    Kolam patterns based on traditional design principles.
    """
    
    def __init__(self, grid_size: Tuple[int, int] = (5, 5)):
        """
        Initialize the Kolam algorithm
        
        Args:
            grid_size: Size of the dot grid (rows, cols)
        """
        self.grid_size = grid_size
        self.grid = np.zeros(grid_size, dtype=bool)
        self.pattern = None
        self.symmetry_axes = []
        
    def create_dot_grid(self, spacing: float = 1.0) -> np.ndarray:
        """
        Create a dot grid for Kolam pattern generation
        
        Args:
            spacing: Distance between dots
            
        Returns:
            Array of dot positions
        """
        rows, cols = self.grid_size
        dots = []
        
        for i in range(rows):
            for j in range(cols):
                x = j * spacing
                y = i * spacing
                dots.append([x, y])
                
        return np.array(dots)
    
    def generate_basic_pattern(self, symmetry_type: SymmetryType = SymmetryType.RADIAL) -> KolamPattern:
        """
        Generate a basic Kolam pattern
        
        Args:
            symmetry_type: Type of symmetry to apply
            
        Returns:
            Generated Kolam pattern
        """
        dots = self.create_dot_grid()
        
        # Create pattern based on symmetry type
        if symmetry_type == SymmetryType.RADIAL:
            pattern_data = self._generate_radial_pattern(dots)
        elif symmetry_type == SymmetryType.BILATERAL:
            pattern_data = self._generate_bilateral_pattern(dots)
        elif symmetry_type == SymmetryType.ROTATIONAL:
            pattern_data = self._generate_rotational_pattern(dots)
        else:
            pattern_data = self._generate_random_pattern(dots)
        
        # Create Kolam pattern object
        kolam_pattern = KolamPattern(
            grid_size=self.grid_size,
            dots=[GridPoint(x=d[0], y=d[1]) for d in dots],
            symmetry_type=symmetry_type,
            complexity_level=ComplexityLevel.BASIC,
            pattern_data=pattern_data,
            metadata={
                'generation_time': 0.0,
                'symmetry_score': 0.0,
                'complexity_score': 0.0
            }
        )
        
        return kolam_pattern
    
    def _generate_radial_pattern(self, dots: np.ndarray) -> np.ndarray:
        """Generate a radial symmetry pattern"""
        pattern = np.zeros(self.grid_size, dtype=bool)
        center_x, center_y = self.grid_size[1] // 2, self.grid_size[0] // 2
        
        for i, dot in enumerate(dots):
            x, y = int(dot[0]), int(dot[1])
            # Create radial connections from center
            if abs(x - center_x) + abs(y - center_y) <= 2:
                pattern[y, x] = True
                
        return pattern
    
    def _generate_bilateral_pattern(self, dots: np.ndarray) -> np.ndarray:
        """Generate a bilateral symmetry pattern"""
        pattern = np.zeros(self.grid_size, dtype=bool)
        center_x = self.grid_size[1] // 2
        
        for i, dot in enumerate(dots):
            x, y = int(dot[0]), int(dot[1])
            # Create bilateral symmetry
            if x <= center_x:
                pattern[y, x] = True
                # Mirror on the other side
                mirror_x = self.grid_size[1] - 1 - x
                if mirror_x < self.grid_size[1]:
                    pattern[y, mirror_x] = True
                    
        return pattern
    
    def _generate_rotational_pattern(self, dots: np.ndarray) -> np.ndarray:
        """Generate a rotational symmetry pattern"""
        pattern = np.zeros(self.grid_size, dtype=bool)
        center_x, center_y = self.grid_size[1] // 2, self.grid_size[0] // 2
        
        for i, dot in enumerate(dots):
            x, y = int(dot[0]), int(dot[1])
            # Create 4-fold rotational symmetry
            if abs(x - center_x) <= 1 and abs(y - center_y) <= 1:
                pattern[y, x] = True
                # Rotate 90 degrees
                for _ in range(3):
                    new_x = center_x - (y - center_y)
                    new_y = center_y + (x - center_x)
                    if 0 <= new_x < self.grid_size[1] and 0 <= new_y < self.grid_size[0]:
                        pattern[new_y, new_x] = True
                    x, y = new_x, new_y
                    
        return pattern
    
    def _generate_random_pattern(self, dots: np.ndarray) -> np.ndarray:
        """Generate a random pattern"""
        pattern = np.random.choice([True, False], size=self.grid_size, p=[0.3, 0.7])
        return pattern
    
    def detect_symmetry(self, pattern: np.ndarray) -> SymmetryType:
        """
        Detect the type of symmetry in a pattern
        
        Args:
            pattern: Pattern array to analyze
            
        Returns:
            Detected symmetry type
        """
        # Check for radial symmetry
        if self._is_radial_symmetric(pattern):
            return SymmetryType.RADIAL
        
        # Check for bilateral symmetry
        if self._is_bilateral_symmetric(pattern):
            return SymmetryType.BILATERAL
        
        # Check for rotational symmetry
        if self._is_rotational_symmetric(pattern):
            return SymmetryType.ROTATIONAL
        
        return SymmetryType.NONE
    
    def _is_radial_symmetric(self, pattern: np.ndarray) -> bool:
        """Check if pattern has radial symmetry"""
        center_x, center_y = self.grid_size[1] // 2, self.grid_size[0] // 2
        
        for i in range(self.grid_size[0]):
            for j in range(self.grid_size[1]):
                if pattern[i, j]:
                    # Check if symmetric points exist
                    dx, dy = j - center_x, i - center_y
                    if dx != 0 or dy != 0:
                        # Check opposite point
                        opp_x, opp_y = center_x - dx, center_y - dy
                        if (0 <= opp_x < self.grid_size[1] and 
                            0 <= opp_y < self.grid_size[0] and 
                            not pattern[opp_y, opp_x]):
                            return False
        return True
    
    def _is_bilateral_symmetric(self, pattern: np.ndarray) -> bool:
        """Check if pattern has bilateral symmetry"""
        center_x = self.grid_size[1] // 2
        
        for i in range(self.grid_size[0]):
            for j in range(center_x + 1):
                if pattern[i, j] != pattern[i, self.grid_size[1] - 1 - j]:
                    return False
        return True
    
    def _is_rotational_symmetric(self, pattern: np.ndarray) -> bool:
        """Check if pattern has 4-fold rotational symmetry"""
        # Rotate pattern 90 degrees and check if it matches
        rotated = np.rot90(pattern, k=1)
        return np.array_equal(pattern, rotated)
    
    def calculate_complexity(self, pattern: np.ndarray) -> float:
        """
        Calculate the complexity score of a pattern
        
        Args:
            pattern: Pattern array to analyze
            
        Returns:
            Complexity score (0.0 to 1.0)
        """
        # Count connected components
        connected_components = self._count_connected_components(pattern)
        
        # Calculate density
        density = np.sum(pattern) / pattern.size
        
        # Calculate symmetry score
        symmetry_score = self._calculate_symmetry_score(pattern)
        
        # Combine metrics
        complexity = (connected_components * 0.4 + 
                     density * 0.3 + 
                     symmetry_score * 0.3)
        
        return min(complexity, 1.0)
    
    def _count_connected_components(self, pattern: np.ndarray) -> int:
        """Count the number of connected components in the pattern"""
        # Simple connected component counting
        visited = np.zeros_like(pattern, dtype=bool)
        components = 0
        
        for i in range(pattern.shape[0]):
            for j in range(pattern.shape[1]):
                if pattern[i, j] and not visited[i, j]:
                    self._dfs_connected(pattern, visited, i, j)
                    components += 1
        
        return components
    
    def _dfs_connected(self, pattern: np.ndarray, visited: np.ndarray, 
                      row: int, col: int):
        """Depth-first search for connected components"""
        if (row < 0 or row >= pattern.shape[0] or 
            col < 0 or col >= pattern.shape[1] or 
            visited[row, col] or not pattern[row, col]):
            return
        
        visited[row, col] = True
        
        # Check 4-connected neighbors
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        for dr, dc in directions:
            self._dfs_connected(pattern, visited, row + dr, col + dc)
    
    def _calculate_symmetry_score(self, pattern: np.ndarray) -> float:
        """Calculate symmetry score of the pattern"""
        symmetry_type = self.detect_symmetry(pattern)
        
        if symmetry_type == SymmetryType.RADIAL:
            return 0.9
        elif symmetry_type == SymmetryType.ROTATIONAL:
            return 0.8
        elif symmetry_type == SymmetryType.BILATERAL:
            return 0.7
        else:
            return 0.3
    
    def save_pattern(self, pattern: KolamPattern, filename: str):
        """Save pattern to file"""
        pattern_dict = {
            'grid_size': pattern.grid_size,
            'symmetry_type': pattern.symmetry_type.value,
            'complexity_level': pattern.complexity_level.value,
            'pattern_data': pattern.pattern_data.tolist(),
            'metadata': pattern.metadata
        }
        
        with open(filename, 'w') as f:
            json.dump(pattern_dict, f, indent=2)
    
    def load_pattern(self, filename: str) -> KolamPattern:
        """Load pattern from file"""
        with open(filename, 'r') as f:
            pattern_dict = json.load(f)
        
        pattern = KolamPattern(
            grid_size=tuple(pattern_dict['grid_size']),
            dots=[],  # Will be reconstructed from pattern_data
            symmetry_type=SymmetryType(pattern_dict['symmetry_type']),
            complexity_level=ComplexityLevel(pattern_dict['complexity_level']),
            pattern_data=np.array(pattern_dict['pattern_data']),
            metadata=pattern_dict['metadata']
        )
        
        return pattern


def main():
    """Main function to demonstrate the algorithm"""
    print("🌀 Kolam Design Generation - Algorithm Demo")
    print("=" * 50)
    
    # Initialize algorithm
    algorithm = KolamAlgorithm(grid_size=(5, 5))
    
    # Generate different types of patterns
    symmetry_types = [SymmetryType.RADIAL, SymmetryType.BILATERAL, 
                      SymmetryType.ROTATIONAL, SymmetryType.NONE]
    
    for sym_type in symmetry_types:
        print(f"\n🎨 Generating {sym_type.value} pattern...")
        pattern = algorithm.generate_basic_pattern(sym_type)
        
        # Calculate metrics
        complexity = algorithm.calculate_complexity(pattern.pattern_data)
        detected_symmetry = algorithm.detect_symmetry(pattern.pattern_data)
        
        print(f"   Complexity Score: {complexity:.2f}")
        print(f"   Detected Symmetry: {detected_symmetry.value}")
        print(f"   Pattern Shape: {pattern.pattern_data.shape}")
        print(f"   Active Points: {np.sum(pattern.pattern_data)}")


if __name__ == "__main__":
    main()


