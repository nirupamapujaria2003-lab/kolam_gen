"""
Kolam Generator Engine - Phase 3

This module implements the core Kolam generation engine with advanced
pattern generation, variation algorithms, and optimization strategies.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import List, Tuple, Dict, Optional, Union
from dataclasses import dataclass
from enum import Enum
import random
import time
import json
import os

# Import Phase 2 components
from kolam_algorithm import KolamAlgorithm, SymmetryType, ComplexityLevel, KolamPattern
from symmetry_detection import SymmetryDetector
from pattern_analysis import PatternAnalyzer
from grid_representation import GridRepresentation, GridType, EncodingFormat


class GenerationMode(Enum):
    """Different modes for pattern generation"""
    BASIC = "basic"
    ADVANCED = "advanced"
    CUSTOM = "custom"
    BATCH = "batch"


class VariationType(Enum):
    """Types of pattern variations"""
    MUTATION = "mutation"
    CROSSOVER = "crossover"
    ROTATION = "rotation"
    SCALING = "scaling"
    SYMMETRY_CHANGE = "symmetry_change"


@dataclass
class GenerationParameters:
    """Parameters for pattern generation"""
    grid_size: Tuple[int, int] = (8, 8)
    symmetry_type: SymmetryType = SymmetryType.RADIAL
    complexity_level: ComplexityLevel = ComplexityLevel.INTERMEDIATE
    density: float = 0.5
    variation_strength: float = 0.3
    seed: Optional[int] = None
    custom_rules: Dict = None
    
    def __post_init__(self):
        if self.custom_rules is None:
            self.custom_rules = {}


@dataclass
class GenerationResult:
    """Result of pattern generation"""
    pattern: KolamPattern
    generation_time: float
    complexity_score: float
    symmetry_score: float
    quality_score: float
    metadata: Dict
    variations: List[KolamPattern] = None
    
    def __post_init__(self):
        if self.variations is None:
            self.variations = []


class KolamGenerator:
    """
    Advanced Kolam generation engine
    
    Provides comprehensive pattern generation with multiple algorithms,
    variation strategies, and optimization techniques.
    """
    
    def __init__(self, grid_type: GridType = GridType.SQUARE):
        """Initialize the Kolam generator"""
        self.algorithm = KolamAlgorithm()
        self.detector = SymmetryDetector()
        self.analyzer = PatternAnalyzer()
        self.grid_system = GridRepresentation(grid_type)
        
        # Generation history
        self.generation_history = []
        self.best_patterns = []
        
        # Performance tracking
        self.performance_stats = {
            'total_generated': 0,
            'average_generation_time': 0.0,
            'best_complexity_score': 0.0,
            'best_symmetry_score': 0.0
        }
    
    def generate_pattern(self, params: GenerationParameters) -> GenerationResult:
        """
        Generate a Kolam pattern with specified parameters
        
        Args:
            params: Generation parameters
            
        Returns:
            GenerationResult with pattern and metadata
        """
        start_time = time.time()
        
        # Set random seed if provided
        if params.seed is not None:
            random.seed(params.seed)
            np.random.seed(params.seed)
        
        # Generate base pattern
        base_pattern = self._generate_base_pattern(params)
        
        # Apply complexity adjustments
        adjusted_pattern = self._adjust_complexity(base_pattern, params)
        
        # Apply density adjustments
        final_pattern = self._adjust_density(adjusted_pattern, params)
        
        # Calculate metrics
        generation_time = time.time() - start_time
        complexity_score = self.algorithm.calculate_complexity(final_pattern.pattern_data)
        symmetry_score = self._calculate_symmetry_score(final_pattern)
        quality_score = self._calculate_quality_score(final_pattern)
        
        # Create result
        result = GenerationResult(
            pattern=final_pattern,
            generation_time=generation_time,
            complexity_score=complexity_score,
            symmetry_score=symmetry_score,
            quality_score=quality_score,
            metadata={
                'generation_mode': 'advanced',
                'parameters': params.__dict__,
                'timestamp': time.time(),
                'generator_version': '1.0'
            }
        )
        
        # Update performance stats
        self._update_performance_stats(result)
        
        # Add to history
        self.generation_history.append(result)
        
        return result
    
    def _generate_base_pattern(self, params: GenerationParameters) -> KolamPattern:
        """Generate base pattern using core algorithm"""
        # Set algorithm grid size
        self.algorithm.grid_size = params.grid_size
        
        # Generate pattern
        pattern = self.algorithm.generate_basic_pattern(params.symmetry_type)
        
        return pattern
    
    def _adjust_complexity(self, pattern: KolamPattern, params: GenerationParameters) -> KolamPattern:
        """Adjust pattern complexity based on parameters"""
        if params.complexity_level == ComplexityLevel.BASIC:
            # Reduce complexity
            pattern = self._reduce_complexity(pattern)
        elif params.complexity_level == ComplexityLevel.ADVANCED:
            # Increase complexity
            pattern = self._increase_complexity(pattern)
        elif params.complexity_level == ComplexityLevel.EXPERT:
            # Maximum complexity
            pattern = self._maximize_complexity(pattern)
        
        return pattern
    
    def _reduce_complexity(self, pattern: KolamPattern) -> KolamPattern:
        """Reduce pattern complexity"""
        # Remove some connections or points
        pattern_data = pattern.pattern_data.copy()
        
        # Randomly remove some points
        active_points = np.argwhere(pattern_data)
        if len(active_points) > 4:  # Keep minimum points
            num_to_remove = len(active_points) // 3
            indices_to_remove = np.random.choice(len(active_points), num_to_remove, replace=False)
            
            for idx in indices_to_remove:
                point = active_points[idx]
                pattern_data[point[0], point[1]] = False
        
        pattern.pattern_data = pattern_data
        return pattern
    
    def _increase_complexity(self, pattern: KolamPattern) -> KolamPattern:
        """Increase pattern complexity"""
        pattern_data = pattern.pattern_data.copy()
        
        # Add more connections or points
        rows, cols = pattern_data.shape
        
        # Add some random points
        num_to_add = min(4, (rows * cols) - np.sum(pattern_data))
        for _ in range(num_to_add):
            x, y = np.random.randint(0, cols), np.random.randint(0, rows)
            if not pattern_data[y, x]:
                pattern_data[y, x] = True
        
        pattern.pattern_data = pattern_data
        return pattern
    
    def _maximize_complexity(self, pattern: KolamPattern) -> KolamPattern:
        """Maximize pattern complexity"""
        pattern_data = pattern.pattern_data.copy()
        
        # Add more points strategically
        rows, cols = pattern_data.shape
        
        # Add points in symmetric positions
        center_x, center_y = cols // 2, rows // 2
        
        for i in range(rows):
            for j in range(cols):
                # Add points based on distance from center
                distance = np.sqrt((j - center_x)**2 + (i - center_y)**2)
                if distance <= min(rows, cols) / 2 and np.random.random() < 0.3:
                    pattern_data[i, j] = True
        
        pattern.pattern_data = pattern_data
        return pattern
    
    def _adjust_density(self, pattern: KolamPattern, params: GenerationParameters) -> KolamPattern:
        """Adjust pattern density based on parameters"""
        target_density = params.density
        current_density = np.sum(pattern.pattern_data) / pattern.pattern_data.size
        
        if current_density < target_density:
            # Add points to increase density
            pattern = self._increase_density(pattern, target_density)
        elif current_density > target_density:
            # Remove points to decrease density
            pattern = self._decrease_density(pattern, target_density)
        
        return pattern
    
    def _increase_density(self, pattern: KolamPattern, target_density: float) -> KolamPattern:
        """Increase pattern density"""
        pattern_data = pattern.pattern_data.copy()
        current_density = np.sum(pattern_data) / pattern_data.size
        
        while current_density < target_density:
            # Add random points
            x, y = np.random.randint(0, pattern_data.shape[1]), np.random.randint(0, pattern_data.shape[0])
            if not pattern_data[y, x]:
                pattern_data[y, x] = True
                current_density = np.sum(pattern_data) / pattern_data.size
        
        pattern.pattern_data = pattern_data
        return pattern
    
    def _decrease_density(self, pattern: KolamPattern, target_density: float) -> KolamPattern:
        """Decrease pattern density"""
        pattern_data = pattern.pattern_data.copy()
        current_density = np.sum(pattern_data) / pattern_data.size
        
        while current_density > target_density and np.sum(pattern_data) > 2:
            # Remove random points
            active_points = np.argwhere(pattern_data)
            if len(active_points) > 0:
                point_to_remove = random.choice(active_points)
                pattern_data[point_to_remove[0], point_to_remove[1]] = False
                current_density = np.sum(pattern_data) / pattern_data.size
        
        pattern.pattern_data = pattern_data
        return pattern
    
    def _calculate_symmetry_score(self, pattern: KolamPattern) -> float:
        """Calculate symmetry score for pattern"""
        results = self.detector.detect_all_symmetries(pattern.pattern_data)
        
        # Get the highest confidence score
        max_confidence = 0.0
        for result in results.values():
            max_confidence = max(max_confidence, result.confidence_score)
        
        return max_confidence
    
    def _calculate_quality_score(self, pattern: KolamPattern) -> float:
        """Calculate overall quality score for pattern"""
        # Analyze pattern
        analysis = self.analyzer.analyze_pattern(pattern.pattern_data)
        
        # Combine different quality metrics
        complexity_score = analysis['complexity_metrics'].overall_complexity
        connectivity_score = analysis['connectivity'].connectivity_score
        symmetry_score = self._calculate_symmetry_score(pattern)
        
        # Weighted combination
        quality_score = (complexity_score * 0.4 + 
                        connectivity_score * 0.3 + 
                        symmetry_score * 0.3)
        
        return min(quality_score, 1.0)
    
    def generate_variations(self, base_pattern: Union[KolamPattern, GenerationResult], 
                          num_variations: int = 5,
                          variation_strength: float = 0.3) -> List[KolamPattern]:
        """
        Generate variations of a base pattern
        
        Args:
            base_pattern: Base pattern to vary
            num_variations: Number of variations to generate
            variation_strength: Strength of variations (0.0 to 1.0)
            
        Returns:
            List of pattern variations
        """
        variations = []
        
        # Extract pattern from result if needed
        if isinstance(base_pattern, GenerationResult):
            pattern = base_pattern.pattern
        else:
            pattern = base_pattern
        
        for i in range(num_variations):
            # Choose variation type
            variation_type = random.choice(list(VariationType))
            
            if variation_type == VariationType.MUTATION:
                variation = self._mutate_pattern(pattern, variation_strength)
            elif variation_type == VariationType.ROTATION:
                variation = self._rotate_pattern(pattern, variation_strength)
            elif variation_type == VariationType.SCALING:
                variation = self._scale_pattern(pattern, variation_strength)
            elif variation_type == VariationType.SYMMETRY_CHANGE:
                variation = self._change_symmetry(pattern, variation_strength)
            else:
                variation = self._mutate_pattern(pattern, variation_strength)
            
            variations.append(variation)
        
        return variations
    
    def _mutate_pattern(self, pattern: KolamPattern, strength: float) -> KolamPattern:
        """Mutate pattern by adding/removing points"""
        pattern_data = pattern.pattern_data.copy()
        
        # Random mutations
        for _ in range(int(strength * 10)):
            x, y = np.random.randint(0, pattern_data.shape[1]), np.random.randint(0, pattern_data.shape[0])
            
            if np.random.random() < 0.5:
                # Add point
                pattern_data[y, x] = True
            else:
                # Remove point
                pattern_data[y, x] = False
        
        # Create new pattern
        new_pattern = KolamPattern(
            grid_size=pattern.grid_size,
            dots=pattern.dots.copy(),
            symmetry_type=pattern.symmetry_type,
            complexity_level=pattern.complexity_level,
            pattern_data=pattern_data,
            metadata=pattern.metadata.copy()
        )
        
        return new_pattern
    
    def _rotate_pattern(self, pattern: KolamPattern, strength: float) -> KolamPattern:
        """Rotate pattern"""
        pattern_data = pattern.pattern_data.copy()
        
        # Rotate by random angle
        angle = np.random.uniform(-np.pi * strength, np.pi * strength)
        
        # Simple rotation implementation
        rows, cols = pattern_data.shape
        center_x, center_y = cols // 2, rows // 2
        
        rotated_data = np.zeros_like(pattern_data)
        
        for i in range(rows):
            for j in range(cols):
                if pattern_data[i, j]:
                    # Rotate point around center
                    dx, dy = j - center_x, i - center_y
                    new_x = int(center_x + dx * np.cos(angle) - dy * np.sin(angle))
                    new_y = int(center_y + dx * np.sin(angle) + dy * np.cos(angle))
                    
                    if 0 <= new_x < cols and 0 <= new_y < rows:
                        rotated_data[new_y, new_x] = True
        
        # Create new pattern
        new_pattern = KolamPattern(
            grid_size=pattern.grid_size,
            dots=pattern.dots.copy(),
            symmetry_type=pattern.symmetry_type,
            complexity_level=pattern.complexity_level,
            pattern_data=rotated_data,
            metadata=pattern.metadata.copy()
        )
        
        return new_pattern
    
    def _scale_pattern(self, pattern: KolamPattern, strength: float) -> KolamPattern:
        """Scale pattern"""
        pattern_data = pattern.pattern_data.copy()
        
        # Scale factor
        scale_factor = 1.0 + np.random.uniform(-strength, strength)
        
        # Simple scaling implementation
        rows, cols = pattern_data.shape
        center_x, center_y = cols // 2, rows // 2
        
        scaled_data = np.zeros_like(pattern_data)
        
        for i in range(rows):
            for j in range(cols):
                if pattern_data[i, j]:
                    # Scale point from center
                    dx, dy = j - center_x, i - center_y
                    new_x = int(center_x + dx * scale_factor)
                    new_y = int(center_y + dy * scale_factor)
                    
                    if 0 <= new_x < cols and 0 <= new_y < rows:
                        scaled_data[new_y, new_x] = True
        
        # Create new pattern
        new_pattern = KolamPattern(
            grid_size=pattern.grid_size,
            dots=pattern.dots.copy(),
            symmetry_type=pattern.symmetry_type,
            complexity_level=pattern.complexity_level,
            pattern_data=scaled_data,
            metadata=pattern.metadata.copy()
        )
        
        return new_pattern
    
    def _change_symmetry(self, pattern: KolamPattern, strength: float) -> KolamPattern:
        """Change pattern symmetry"""
        # Generate new pattern with different symmetry
        new_symmetry = random.choice(list(SymmetryType))
        
        # Create new pattern with different symmetry
        new_pattern = self.algorithm.generate_basic_pattern(new_symmetry)
        
        # Blend with original pattern
        if strength < 0.5:
            # Keep more of original
            blend_ratio = 1.0 - strength * 2
        else:
            # Use more of new pattern
            blend_ratio = strength * 2
        
        # Simple blending
        original_data = pattern.pattern_data
        new_data = new_pattern.pattern_data
        
        blended_data = (original_data * blend_ratio + new_data * (1 - blend_ratio)) > 0.5
        
        # Create blended pattern
        blended_pattern = KolamPattern(
            grid_size=pattern.grid_size,
            dots=pattern.dots.copy(),
            symmetry_type=new_symmetry,
            complexity_level=pattern.complexity_level,
            pattern_data=blended_data,
            metadata=pattern.metadata.copy()
        )
        
        return blended_pattern
    
    def batch_generate(self, param_list: List[GenerationParameters]) -> List[GenerationResult]:
        """
        Generate multiple patterns in batch
        
        Args:
            param_list: List of generation parameters
            
        Returns:
            List of generation results
        """
        results = []
        
        for i, params in enumerate(param_list):
            print(f"Generating pattern {i+1}/{len(param_list)}...")
            result = self.generate_pattern(params)
            results.append(result)
        
        return results
    
    def optimize_pattern(self, pattern: KolamPattern, 
                        target_metrics: Dict[str, float],
                        max_iterations: int = 100) -> KolamPattern:
        """
        Optimize pattern to meet target metrics
        
        Args:
            pattern: Pattern to optimize
            target_metrics: Target metrics (complexity, symmetry, etc.)
            max_iterations: Maximum optimization iterations
            
        Returns:
            Optimized pattern
        """
        best_pattern = pattern
        best_score = self._calculate_optimization_score(pattern, target_metrics)
        
        for iteration in range(max_iterations):
            # Generate variation
            variation = self._mutate_pattern(pattern, 0.1)
            
            # Calculate score
            score = self._calculate_optimization_score(variation, target_metrics)
            
            # Keep if better
            if score > best_score:
                best_pattern = variation
                best_score = score
        
        return best_pattern
    
    def _calculate_optimization_score(self, pattern: KolamPattern, 
                                    target_metrics: Dict[str, float]) -> float:
        """Calculate optimization score for pattern"""
        # Get current metrics
        complexity = self.algorithm.calculate_complexity(pattern.pattern_data)
        symmetry = self._calculate_symmetry_score(pattern)
        quality = self._calculate_quality_score(pattern)
        
        # Calculate score based on targets
        score = 0.0
        
        if 'complexity' in target_metrics:
            complexity_diff = abs(complexity - target_metrics['complexity'])
            score += (1.0 - complexity_diff) * 0.4
        
        if 'symmetry' in target_metrics:
            symmetry_diff = abs(symmetry - target_metrics['symmetry'])
            score += (1.0 - symmetry_diff) * 0.3
        
        if 'quality' in target_metrics:
            quality_diff = abs(quality - target_metrics['quality'])
            score += (1.0 - quality_diff) * 0.3
        
        return score
    
    def _update_performance_stats(self, result: GenerationResult):
        """Update performance statistics"""
        self.performance_stats['total_generated'] += 1
        
        # Update average generation time
        total_time = self.performance_stats['average_generation_time'] * (self.performance_stats['total_generated'] - 1)
        total_time += result.generation_time
        self.performance_stats['average_generation_time'] = total_time / self.performance_stats['total_generated']
        
        # Update best scores
        self.performance_stats['best_complexity_score'] = max(
            self.performance_stats['best_complexity_score'], 
            result.complexity_score
        )
        self.performance_stats['best_symmetry_score'] = max(
            self.performance_stats['best_symmetry_score'], 
            result.symmetry_score
        )
        
        # Keep best patterns
        if len(self.best_patterns) < 10:
            self.best_patterns.append(result)
        else:
            # Replace worst pattern
            worst_idx = min(range(len(self.best_patterns)), 
                          key=lambda i: self.best_patterns[i].quality_score)
            if result.quality_score > self.best_patterns[worst_idx].quality_score:
                self.best_patterns[worst_idx] = result
    
    def get_performance_stats(self) -> Dict:
        """Get performance statistics"""
        return self.performance_stats.copy()
    
    def get_generation_history(self) -> List[GenerationResult]:
        """Get generation history"""
        return self.generation_history.copy()
    
    def get_best_patterns(self) -> List[GenerationResult]:
        """Get best patterns generated"""
        return sorted(self.best_patterns, key=lambda x: x.quality_score, reverse=True)
    
    def save_pattern(self, result: GenerationResult, filename: str) -> bool:
        """Save pattern to file"""
        try:
            # Convert pattern data to serializable format
            pattern_dict = {
                'grid_size': list(result.pattern.grid_size),
                'dots': result.pattern.dots,
                'symmetry_type': result.pattern.symmetry_type.value,
                'complexity_level': result.pattern.complexity_level.value,
                'pattern_data': result.pattern.pattern_data.tolist(),
                'metadata': result.pattern.metadata
            }
            
            # Save pattern data
            pattern_data = {
                'pattern': pattern_dict,
                'generation_time': result.generation_time,
                'complexity_score': result.complexity_score,
                'symmetry_score': result.symmetry_score,
                'quality_score': result.quality_score,
                'metadata': result.metadata
            }
            
            with open(filename, 'w') as f:
                json.dump(pattern_data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Error saving pattern: {e}")
            return False
    
    def load_pattern(self, filename: str) -> Optional[GenerationResult]:
        """Load pattern from file"""
        try:
            with open(filename, 'r') as f:
                pattern_data = json.load(f)
            
            # Reconstruct pattern
            pattern_dict = pattern_data['pattern']
            pattern = KolamPattern(
                grid_size=tuple(pattern_dict['grid_size']),
                dots=pattern_dict['dots'],
                symmetry_type=SymmetryType(pattern_dict['symmetry_type']),
                complexity_level=ComplexityLevel(pattern_dict['complexity_level']),
                pattern_data=np.array(pattern_dict['pattern_data']),
                metadata=pattern_dict['metadata']
            )
            
            # Create result
            result = GenerationResult(
                pattern=pattern,
                generation_time=pattern_data['generation_time'],
                complexity_score=pattern_data['complexity_score'],
                symmetry_score=pattern_data['symmetry_score'],
                quality_score=pattern_data['quality_score'],
                metadata=pattern_data['metadata']
            )
            
            return result
        except Exception as e:
            print(f"Error loading pattern: {e}")
            return None


def main():
    """Main function to demonstrate the Kolam generator"""
    print("Kolam Generator Engine Demo")
    print("=" * 40)
    
    # Initialize generator
    generator = KolamGenerator()
    
    # Test basic generation
    print("Testing basic pattern generation...")
    params = GenerationParameters(
        grid_size=(6, 6),
        symmetry_type=SymmetryType.RADIAL,
        complexity_level=ComplexityLevel.INTERMEDIATE,
        density=0.6
    )
    
    result = generator.generate_pattern(params)
    print(f"Generated pattern with complexity: {result.complexity_score:.3f}")
    print(f"Symmetry score: {result.symmetry_score:.3f}")
    print(f"Quality score: {result.quality_score:.3f}")
    print(f"Generation time: {result.generation_time:.3f} seconds")
    
    # Test variations
    print("\nTesting pattern variations...")
    variations = generator.generate_variations(result.pattern, num_variations=3)
    print(f"Generated {len(variations)} variations")
    
    # Test batch generation
    print("\nTesting batch generation...")
    param_list = [
        GenerationParameters(symmetry_type=SymmetryType.RADIAL),
        GenerationParameters(symmetry_type=SymmetryType.BILATERAL),
        GenerationParameters(symmetry_type=SymmetryType.ROTATIONAL)
    ]
    
    batch_results = generator.batch_generate(param_list)
    print(f"Generated {len(batch_results)} patterns in batch")
    
    # Show performance stats
    print("\nPerformance Statistics:")
    stats = generator.get_performance_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\nKolam Generator Engine Demo completed!")


if __name__ == "__main__":
    main()
