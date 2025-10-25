"""
Symmetry Detection Algorithms for Kolam Patterns

This module implements various symmetry detection algorithms
for analyzing Kolam patterns and identifying their mathematical properties.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
# import cv2  # Optional dependency
from scipy import ndimage
from scipy.spatial.distance import cdist


@dataclass
class SymmetryAxis:
    """Represents a symmetry axis in a pattern"""
    start_point: Tuple[float, float]
    end_point: Tuple[float, float]
    angle: float
    confidence: float


@dataclass
class SymmetryResult:
    """Results of symmetry analysis"""
    symmetry_type: str
    axes: List[SymmetryAxis]
    confidence_score: float
    symmetry_center: Optional[Tuple[float, float]]
    rotation_angle: Optional[float]


class SymmetryDetector:
    """
    Advanced symmetry detection for Kolam patterns
    
    Implements multiple algorithms for detecting different types
    of symmetry in geometric patterns.
    """
    
    def __init__(self):
        """Initialize the symmetry detector"""
        self.detection_methods = {
            'radial': self._detect_radial_symmetry,
            'bilateral': self._detect_bilateral_symmetry,
            'rotational': self._detect_rotational_symmetry
        }
    
    def detect_all_symmetries(self, pattern: np.ndarray) -> Dict[str, SymmetryResult]:
        """
        Detect all types of symmetry in a pattern
        
        Args:
            pattern: Binary pattern array
            
        Returns:
            Dictionary of symmetry results
        """
        results = {}
        
        for sym_type, method in self.detection_methods.items():
            try:
                result = method(pattern)
                results[sym_type] = result
            except Exception as e:
                print(f"Error detecting {sym_type} symmetry: {e}")
                results[sym_type] = SymmetryResult(
                    symmetry_type=sym_type,
                    axes=[],
                    confidence_score=0.0,
                    symmetry_center=None,
                    rotation_angle=None
                )
        
        return results
    
    def _detect_radial_symmetry(self, pattern: np.ndarray) -> SymmetryResult:
        """
        Detect radial symmetry in a pattern
        
        Args:
            pattern: Binary pattern array
            
        Returns:
            SymmetryResult for radial symmetry
        """
        # Find pattern center
        center = self._find_pattern_center(pattern)
        
        # Calculate radial symmetry score
        symmetry_score = self._calculate_radial_symmetry_score(pattern, center)
        
        # Find radial axes
        axes = self._find_radial_axes(pattern, center)
        
        return SymmetryResult(
            symmetry_type='radial',
            axes=axes,
            confidence_score=symmetry_score,
            symmetry_center=center,
            rotation_angle=None
        )
    
    def _detect_bilateral_symmetry(self, pattern: np.ndarray) -> SymmetryResult:
        """
        Detect bilateral symmetry in a pattern
        
        Args:
            pattern: Binary pattern array
            
        Returns:
            SymmetryResult for bilateral symmetry
        """
        # Find bilateral symmetry axes
        axes = self._find_bilateral_axes(pattern)
        
        # Calculate bilateral symmetry score
        symmetry_score = self._calculate_bilateral_symmetry_score(pattern, axes)
        
        return SymmetryResult(
            symmetry_type='bilateral',
            axes=axes,
            confidence_score=symmetry_score,
            symmetry_center=None,
            rotation_angle=None
        )
    
    def _detect_rotational_symmetry(self, pattern: np.ndarray) -> SymmetryResult:
        """
        Detect rotational symmetry in a pattern
        
        Args:
            pattern: Binary pattern array
            
        Returns:
            SymmetryResult for rotational symmetry
        """
        # Find rotation center
        center = self._find_rotation_center(pattern)
        
        # Calculate rotational symmetry score
        symmetry_score, rotation_angle = self._calculate_rotational_symmetry_score(
            pattern, center)
        
        # Create rotational axes
        axes = self._create_rotational_axes(center, rotation_angle)
        
        return SymmetryResult(
            symmetry_type='rotational',
            axes=axes,
            confidence_score=symmetry_score,
            symmetry_center=center,
            rotation_angle=rotation_angle
        )
    
    def _find_pattern_center(self, pattern: np.ndarray) -> Tuple[float, float]:
        """Find the center of mass of the pattern"""
        points = np.argwhere(pattern)
        if len(points) == 0:
            return (pattern.shape[1] / 2, pattern.shape[0] / 2)
        
        center_y = np.mean(points[:, 0])
        center_x = np.mean(points[:, 1])
        
        return (center_x, center_y)
    
    def _calculate_radial_symmetry_score(self, pattern: np.ndarray, 
                                       center: Tuple[float, float]) -> float:
        """Calculate radial symmetry score"""
        center_x, center_y = center
        rows, cols = pattern.shape
        
        # Create distance and angle maps
        y_coords, x_coords = np.ogrid[:rows, :cols]
        distances = np.sqrt((x_coords - center_x)**2 + (y_coords - center_y)**2)
        angles = np.arctan2(y_coords - center_y, x_coords - center_x)
        
        # Group points by distance
        unique_distances = np.unique(distances[pattern])
        symmetry_scores = []
        
        for dist in unique_distances:
            if dist == 0:  # Skip center point
                continue
                
            # Find points at this distance
            mask = (distances == dist) & pattern
            if np.sum(mask) == 0:
                continue
            
            # Check if points are evenly distributed around circle
            point_angles = angles[mask]
            point_angles = np.sort(point_angles)
            
            # Calculate angle differences
            angle_diffs = np.diff(point_angles)
            angle_diffs = np.append(angle_diffs, 2*np.pi - point_angles[-1] + point_angles[0])
            
            # Check for regular spacing
            if len(angle_diffs) > 1:
                expected_angle = 2 * np.pi / len(point_angles)
                angle_variance = np.var(angle_diffs - expected_angle)
                symmetry_score = 1.0 / (1.0 + angle_variance)
                symmetry_scores.append(symmetry_score)
        
        return np.mean(symmetry_scores) if symmetry_scores else 0.0
    
    def _find_radial_axes(self, pattern: np.ndarray, center: Tuple[float, float]) -> List[SymmetryAxis]:
        """Find radial symmetry axes"""
        center_x, center_y = center
        rows, cols = pattern.shape
        
        # Create angle map
        y_coords, x_coords = np.ogrid[:rows, :cols]
        angles = np.arctan2(y_coords - center_y, x_coords - center_x)
        
        # Find dominant angles
        active_points = np.argwhere(pattern)
        if len(active_points) == 0:
            return []
        
        point_angles = angles[active_points[:, 0], active_points[:, 1]]
        
        # Group angles and find dominant directions
        angle_bins = np.linspace(-np.pi, np.pi, 36)  # 10-degree bins
        angle_counts, _ = np.histogram(point_angles, bins=angle_bins)
        
        # Find peaks in angle distribution
        peak_indices = self._find_peaks(angle_counts)
        axes = []
        
        for peak_idx in peak_indices:
            angle = angle_bins[peak_idx]
            confidence = angle_counts[peak_idx] / np.max(angle_counts)
            
            # Create axis line
            axis_length = min(rows, cols) / 2
            start_x = center_x + axis_length * np.cos(angle)
            start_y = center_y + axis_length * np.sin(angle)
            end_x = center_x - axis_length * np.cos(angle)
            end_y = center_y - axis_length * np.sin(angle)
            
            axes.append(SymmetryAxis(
                start_point=(start_x, start_y),
                end_point=(end_x, end_y),
                angle=angle,
                confidence=confidence
            ))
        
        return axes
    
    def _find_bilateral_axes(self, pattern: np.ndarray) -> List[SymmetryAxis]:
        """Find bilateral symmetry axes"""
        rows, cols = pattern.shape
        axes = []
        
        # Check vertical symmetry
        vertical_score = self._calculate_bilateral_score(pattern, 'vertical')
        if vertical_score > 0.5:
            center_x = cols / 2
            axes.append(SymmetryAxis(
                start_point=(center_x, 0),
                end_point=(center_x, rows),
                angle=np.pi/2,
                confidence=vertical_score
            ))
        
        # Check horizontal symmetry
        horizontal_score = self._calculate_bilateral_score(pattern, 'horizontal')
        if horizontal_score > 0.5:
            center_y = rows / 2
            axes.append(SymmetryAxis(
                start_point=(0, center_y),
                end_point=(cols, center_y),
                angle=0,
                confidence=horizontal_score
            ))
        
        # Check diagonal symmetries
        for angle in [np.pi/4, 3*np.pi/4]:
            diagonal_score = self._calculate_diagonal_symmetry_score(pattern, angle)
            if diagonal_score > 0.5:
                center_x, center_y = cols/2, rows/2
                axis_length = min(rows, cols) / 2
                start_x = center_x + axis_length * np.cos(angle)
                start_y = center_y + axis_length * np.sin(angle)
                end_x = center_x - axis_length * np.cos(angle)
                end_y = center_y - axis_length * np.sin(angle)
                
                axes.append(SymmetryAxis(
                    start_point=(start_x, start_y),
                    end_point=(end_x, end_y),
                    angle=angle,
                    confidence=diagonal_score
                ))
        
        return axes
    
    def _calculate_bilateral_symmetry_score(self, pattern: np.ndarray, 
                                          axes: List[SymmetryAxis]) -> float:
        """Calculate overall bilateral symmetry score"""
        if not axes:
            return 0.0
        
        scores = [axis.confidence for axis in axes]
        return np.mean(scores)
    
    def _calculate_bilateral_score(self, pattern: np.ndarray, direction: str) -> float:
        """Calculate bilateral symmetry score for a specific direction"""
        if direction == 'vertical':
            # Check vertical symmetry
            left_half = pattern[:, :pattern.shape[1]//2]
            right_half = pattern[:, pattern.shape[1]//2:]
            right_half_flipped = np.fliplr(right_half)
            
            # Ensure same size
            min_cols = min(left_half.shape[1], right_half_flipped.shape[1])
            left_half = left_half[:, :min_cols]
            right_half_flipped = right_half_flipped[:, :min_cols]
            
            if left_half.shape != right_half_flipped.shape:
                return 0.0
            
            matches = np.sum(left_half == right_half_flipped)
            total = left_half.size
            return matches / total if total > 0 else 0.0
        
        elif direction == 'horizontal':
            # Check horizontal symmetry
            top_half = pattern[:pattern.shape[0]//2, :]
            bottom_half = pattern[pattern.shape[0]//2:, :]
            bottom_half_flipped = np.flipud(bottom_half)
            
            # Ensure same size
            min_rows = min(top_half.shape[0], bottom_half_flipped.shape[0])
            top_half = top_half[:min_rows, :]
            bottom_half_flipped = bottom_half_flipped[:min_rows, :]
            
            if top_half.shape != bottom_half_flipped.shape:
                return 0.0
            
            matches = np.sum(top_half == bottom_half_flipped)
            total = top_half.size
            return matches / total if total > 0 else 0.0
        
        return 0.0
    
    def _calculate_diagonal_symmetry_score(self, pattern: np.ndarray, angle: float) -> float:
        """Calculate diagonal symmetry score"""
        # This is a simplified implementation
        # In practice, you'd need to rotate the pattern and compare
        return 0.0  # Placeholder
    
    def _find_rotation_center(self, pattern: np.ndarray) -> Tuple[float, float]:
        """Find the center of rotation"""
        return self._find_pattern_center(pattern)
    
    def _calculate_rotational_symmetry_score(self, pattern: np.ndarray, 
                                           center: Tuple[float, float]) -> Tuple[float, float]:
        """Calculate rotational symmetry score and angle"""
        center_x, center_y = center
        
        # Test different rotation angles
        best_score = 0.0
        best_angle = 0.0
        
        for angle in np.linspace(0, 2*np.pi, 8):  # Test 8 angles
            if angle == 0:
                continue
            
            # Rotate pattern around center
            rotated = self._rotate_pattern(pattern, center, angle)
            
            # Calculate overlap score
            overlap = np.sum(pattern & rotated)
            total = np.sum(pattern | rotated)
            score = overlap / total if total > 0 else 0.0
            
            if score > best_score:
                best_score = score
                best_angle = angle
        
        return best_score, best_angle
    
    def _rotate_pattern(self, pattern: np.ndarray, center: Tuple[float, float], 
                       angle: float) -> np.ndarray:
        """Rotate pattern around center by given angle"""
        center_x, center_y = center
        
        # Create rotation matrix
        cos_a, sin_a = np.cos(angle), np.sin(angle)
        
        # Get pattern points
        points = np.argwhere(pattern)
        if len(points) == 0:
            return np.zeros_like(pattern)
        
        # Translate to origin, rotate, translate back
        translated_points = points - np.array([center_y, center_x])
        rotated_points = np.array([
            translated_points[:, 0] * cos_a - translated_points[:, 1] * sin_a,
            translated_points[:, 0] * sin_a + translated_points[:, 1] * cos_a
        ]).T
        
        rotated_points += np.array([center_y, center_x])
        
        # Create new pattern
        rotated_pattern = np.zeros_like(pattern)
        for point in rotated_points:
            y, x = int(round(point[0])), int(round(point[1]))
            if 0 <= y < pattern.shape[0] and 0 <= x < pattern.shape[1]:
                rotated_pattern[y, x] = True
        
        return rotated_pattern
    
    def _create_rotational_axes(self, center: Tuple[float, float], 
                               rotation_angle: float) -> List[SymmetryAxis]:
        """Create rotational symmetry axes"""
        center_x, center_y = center
        axes = []
        
        # Create axes at regular intervals
        num_axes = int(2 * np.pi / rotation_angle) if rotation_angle > 0 else 0
        
        for i in range(num_axes):
            angle = i * rotation_angle
            axis_length = 10.0  # Arbitrary length
            
            start_x = center_x + axis_length * np.cos(angle)
            start_y = center_y + axis_length * np.sin(angle)
            end_x = center_x - axis_length * np.cos(angle)
            end_y = center_y - axis_length * np.sin(angle)
            
            axes.append(SymmetryAxis(
                start_point=(start_x, start_y),
                end_point=(end_x, end_y),
                angle=angle,
                confidence=1.0
            ))
        
        return axes
    
    def _find_peaks(self, data: np.ndarray, threshold: float = 0.5) -> List[int]:
        """Find peaks in data array"""
        peaks = []
        max_val = np.max(data)
        
        for i in range(1, len(data) - 1):
            if (data[i] > data[i-1] and data[i] > data[i+1] and 
                data[i] > threshold * max_val):
                peaks.append(i)
        
        return peaks


def main():
    """Main function to demonstrate symmetry detection"""
    print("🔍 Symmetry Detection Algorithm Demo")
    print("=" * 50)
    
    # Create test patterns
    detector = SymmetryDetector()
    
    # Test radial pattern
    radial_pattern = np.zeros((10, 10), dtype=bool)
    center = (5, 5)
    for angle in np.linspace(0, 2*np.pi, 8):
        x = int(center[0] + 3 * np.cos(angle))
        y = int(center[1] + 3 * np.sin(angle))
        if 0 <= x < 10 and 0 <= y < 10:
            radial_pattern[y, x] = True
    
    print("Testing radial symmetry detection...")
    radial_results = detector.detect_all_symmetries(radial_pattern)
    print(f"Radial symmetry confidence: {radial_results['radial'].confidence_score:.2f}")
    
    # Test bilateral pattern
    bilateral_pattern = np.zeros((10, 10), dtype=bool)
    bilateral_pattern[3:7, 2:4] = True
    bilateral_pattern[3:7, 6:8] = True  # Mirror
    
    print("Testing bilateral symmetry detection...")
    bilateral_results = detector.detect_all_symmetries(bilateral_pattern)
    print(f"Bilateral symmetry confidence: {bilateral_results['bilateral'].confidence_score:.2f}")


if __name__ == "__main__":
    main()
