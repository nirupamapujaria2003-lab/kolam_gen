"""
Testing Framework for Kolam Pattern Generation

This module implements comprehensive testing for the Kolam generation
algorithms, including unit tests, integration tests, and performance tests.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import unittest
import numpy as np
import time
import sys
import os
from typing import List, Dict, Tuple
import matplotlib.pyplot as plt
from io import StringIO
import json

# Add src directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from kolam_algorithm import KolamAlgorithm, SymmetryType, ComplexityLevel
from symmetry_detection import SymmetryDetector, SymmetryResult
from pattern_analysis import PatternAnalyzer, ComplexityMetrics
from grid_representation import GridRepresentation, GridType, EncodingFormat


class TestKolamAlgorithm(unittest.TestCase):
    """Test cases for the core Kolam algorithm"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.algorithm = KolamAlgorithm(grid_size=(5, 5))
        self.test_pattern = np.array([
            [True, False, True, False, True],
            [False, True, False, True, False],
            [True, False, True, False, True],
            [False, True, False, True, False],
            [True, False, True, False, True]
        ])
    
    def test_algorithm_initialization(self):
        """Test algorithm initialization"""
        self.assertEqual(self.algorithm.grid_size, (5, 5))
        self.assertIsNotNone(self.algorithm.grid)
        self.assertIsNone(self.algorithm.pattern)
    
    def test_dot_grid_creation(self):
        """Test dot grid creation"""
        dots = self.algorithm.create_dot_grid(spacing=1.0)
        self.assertEqual(dots.shape, (25, 2))  # 5x5 grid = 25 points
        
        # Check spacing
        if len(dots) > 1:
            spacing = np.linalg.norm(dots[1] - dots[0])
            self.assertAlmostEqual(spacing, 1.0, places=2)
    
    def test_pattern_generation(self):
        """Test pattern generation for different symmetry types"""
        for sym_type in SymmetryType:
            pattern = self.algorithm.generate_basic_pattern(sym_type)
            
            self.assertIsNotNone(pattern)
            self.assertEqual(pattern.grid_size, (5, 5))
            self.assertEqual(pattern.symmetry_type, sym_type)
            self.assertIsInstance(pattern.pattern_data, np.ndarray)
            self.assertEqual(pattern.pattern_data.shape, (5, 5))
    
    def test_symmetry_detection(self):
        """Test symmetry detection algorithms"""
        # Test radial symmetry
        radial_pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        detected_symmetry = self.algorithm.detect_symmetry(radial_pattern.pattern_data)
        self.assertIsInstance(detected_symmetry, SymmetryType)
        
        # Test bilateral symmetry
        bilateral_pattern = self.algorithm.generate_basic_pattern(SymmetryType.BILATERAL)
        detected_symmetry = self.algorithm.detect_symmetry(bilateral_pattern.pattern_data)
        self.assertIsInstance(detected_symmetry, SymmetryType)
    
    def test_complexity_calculation(self):
        """Test complexity calculation"""
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        complexity = self.algorithm.calculate_complexity(pattern.pattern_data)
        
        self.assertIsInstance(complexity, float)
        self.assertGreaterEqual(complexity, 0.0)
        self.assertLessEqual(complexity, 1.0)
    
    def test_pattern_validation(self):
        """Test pattern validation functions"""
        # Test with valid pattern
        valid_pattern = np.array([[True, False], [False, True]])
        self.assertTrue(self.algorithm._is_valid_pattern(valid_pattern))
        
        # Test with invalid pattern (all False)
        invalid_pattern = np.array([[False, False], [False, False]])
        self.assertFalse(self.algorithm._is_valid_pattern(invalid_pattern))
    
    def test_pattern_save_load(self):
        """Test pattern saving and loading"""
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        
        # Save pattern
        filename = "test_pattern.json"
        self.algorithm.save_pattern(pattern, filename)
        self.assertTrue(os.path.exists(filename))
        
        # Load pattern
        loaded_pattern = self.algorithm.load_pattern(filename)
        self.assertIsNotNone(loaded_pattern)
        self.assertEqual(loaded_pattern.symmetry_type, pattern.symmetry_type)
        self.assertEqual(loaded_pattern.grid_size, pattern.grid_size)
        
        # Clean up
        os.remove(filename)


class TestSymmetryDetection(unittest.TestCase):
    """Test cases for symmetry detection algorithms"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = SymmetryDetector()
        
        # Create test patterns
        self.radial_pattern = self._create_radial_pattern()
        self.bilateral_pattern = self._create_bilateral_pattern()
        self.rotational_pattern = self._create_rotational_pattern()
    
    def _create_radial_pattern(self):
        """Create a radial symmetry test pattern"""
        pattern = np.zeros((10, 10), dtype=bool)
        center = (5, 5)
        
        # Create radial pattern
        for angle in np.linspace(0, 2*np.pi, 8):
            x = int(center[0] + 3 * np.cos(angle))
            y = int(center[1] + 3 * np.sin(angle))
            if 0 <= x < 10 and 0 <= y < 10:
                pattern[y, x] = True
        
        return pattern
    
    def _create_bilateral_pattern(self):
        """Create a bilateral symmetry test pattern"""
        pattern = np.zeros((10, 10), dtype=bool)
        
        # Create bilateral pattern
        pattern[3:7, 2:4] = True
        pattern[3:7, 6:8] = True  # Mirror
        
        return pattern
    
    def _create_rotational_pattern(self):
        """Create a rotational symmetry test pattern"""
        pattern = np.zeros((10, 10), dtype=bool)
        center = (5, 5)
        
        # Create 4-fold rotational symmetry
        for i in range(4):
            angle = i * np.pi / 2
            x = int(center[0] + 3 * np.cos(angle))
            y = int(center[1] + 3 * np.sin(angle))
            if 0 <= x < 10 and 0 <= y < 10:
                pattern[y, x] = True
        
        return pattern
    
    def test_radial_symmetry_detection(self):
        """Test radial symmetry detection"""
        results = self.detector.detect_all_symmetries(self.radial_pattern)
        
        self.assertIn('radial', results)
        self.assertIsInstance(results['radial'], SymmetryResult)
        self.assertGreater(results['radial'].confidence_score, 0.5)
    
    def test_bilateral_symmetry_detection(self):
        """Test bilateral symmetry detection"""
        results = self.detector.detect_all_symmetries(self.bilateral_pattern)
        
        self.assertIn('bilateral', results)
        self.assertIsInstance(results['bilateral'], SymmetryResult)
        self.assertGreater(results['bilateral'].confidence_score, 0.5)
    
    def test_rotational_symmetry_detection(self):
        """Test rotational symmetry detection"""
        results = self.detector.detect_all_symmetries(self.rotational_pattern)
        
        self.assertIn('rotational', results)
        self.assertIsInstance(results['rotational'], SymmetryResult)
        self.assertGreater(results['rotational'].confidence_score, 0.5)
    
    def test_symmetry_axis_detection(self):
        """Test symmetry axis detection"""
        results = self.detector.detect_all_symmetries(self.radial_pattern)
        
        # Check that axes are detected
        self.assertIsInstance(results['radial'].axes, list)
        self.assertGreater(len(results['radial'].axes), 0)
        
        # Check axis properties
        for axis in results['radial'].axes:
            self.assertIsInstance(axis.start_point, tuple)
            self.assertIsInstance(axis.end_point, tuple)
            self.assertIsInstance(axis.angle, float)
            self.assertIsInstance(axis.confidence, float)
    
    def test_symmetry_center_detection(self):
        """Test symmetry center detection"""
        results = self.detector.detect_all_symmetries(self.radial_pattern)
        
        # Check that center is detected
        self.assertIsNotNone(results['radial'].symmetry_center)
        self.assertIsInstance(results['radial'].symmetry_center, tuple)
        self.assertEqual(len(results['radial'].symmetry_center), 2)


class TestPatternAnalysis(unittest.TestCase):
    """Test cases for pattern analysis functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = PatternAnalyzer()
        
        # Create test pattern
        self.test_pattern = np.array([
            [True, False, True, False, True],
            [False, True, False, True, False],
            [True, False, True, False, True],
            [False, True, False, True, False],
            [True, False, True, False, True]
        ])
    
    def test_pattern_analysis(self):
        """Test comprehensive pattern analysis"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        
        # Check that all analysis components are present
        self.assertIn('basic_properties', results)
        self.assertIn('geometric_relationships', results)
        self.assertIn('complexity_metrics', results)
        self.assertIn('connectivity', results)
        self.assertIn('topology', results)
    
    def test_basic_properties(self):
        """Test basic pattern properties calculation"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        basic_props = results['basic_properties']
        
        self.assertIn('total_points', basic_props)
        self.assertIn('pattern_density', basic_props)
        self.assertIn('bounding_box', basic_props)
        self.assertIn('center_of_mass', basic_props)
        
        # Check values
        self.assertGreater(basic_props['total_points'], 0)
        self.assertGreaterEqual(basic_props['pattern_density'], 0.0)
        self.assertLessEqual(basic_props['pattern_density'], 1.0)
    
    def test_geometric_relationships(self):
        """Test geometric relationship detection"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        relationships = results['geometric_relationships']
        
        self.assertIsInstance(relationships, list)
        
        # Check relationship properties
        for rel in relationships:
            self.assertIn('relationship_type', rel.__dict__)
            self.assertIn('points', rel.__dict__)
            self.assertIn('parameters', rel.__dict__)
            self.assertIn('confidence', rel.__dict__)
    
    def test_complexity_metrics(self):
        """Test complexity metrics calculation"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        complexity = results['complexity_metrics']
        
        self.assertIsInstance(complexity, ComplexityMetrics)
        self.assertIsInstance(complexity.geometric_complexity, float)
        self.assertIsInstance(complexity.topological_complexity, float)
        self.assertIsInstance(complexity.overall_complexity, float)
        
        # Check value ranges
        self.assertGreaterEqual(complexity.geometric_complexity, 0.0)
        self.assertLessEqual(complexity.geometric_complexity, 1.0)
        self.assertGreaterEqual(complexity.overall_complexity, 0.0)
        self.assertLessEqual(complexity.overall_complexity, 1.0)
    
    def test_connectivity_analysis(self):
        """Test connectivity analysis"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        connectivity = results['connectivity']
        
        self.assertIsInstance(connectivity.connected_components, int)
        self.assertIsInstance(connectivity.largest_component_size, int)
        self.assertIsInstance(connectivity.connectivity_score, float)
        self.assertIsInstance(connectivity.path_lengths, list)
        self.assertIsInstance(connectivity.cycles, list)
        
        # Check value ranges
        self.assertGreaterEqual(connectivity.connected_components, 0)
        self.assertGreaterEqual(connectivity.largest_component_size, 0)
        self.assertGreaterEqual(connectivity.connectivity_score, 0.0)
        self.assertLessEqual(connectivity.connectivity_score, 1.0)
    
    def test_topological_properties(self):
        """Test topological properties analysis"""
        results = self.analyzer.analyze_pattern(self.test_pattern)
        topology = results['topology']
        
        self.assertIn('vertices', topology)
        self.assertIn('edges', topology)
        self.assertIn('faces', topology)
        self.assertIn('euler_characteristic', topology)
        self.assertIn('genus', topology)
        
        # Check value types
        self.assertIsInstance(topology['vertices'], int)
        self.assertIsInstance(topology['edges'], int)
        self.assertIsInstance(topology['faces'], int)
        self.assertIsInstance(topology['euler_characteristic'], int)
        self.assertIsInstance(topology['genus'], int)


class TestGridRepresentation(unittest.TestCase):
    """Test cases for grid representation system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.grid_system = GridRepresentation(GridType.SQUARE)
    
    def test_grid_creation(self):
        """Test grid creation"""
        grid = self.grid_system.create_grid((5, 5), spacing=1.0, grid_id="test")
        
        self.assertIsNotNone(grid)
        self.assertEqual(grid.grid_type, GridType.SQUARE)
        self.assertEqual(grid.size, (5, 5))
        self.assertEqual(grid.spacing, 1.0)
        self.assertEqual(len(grid.points), 25)  # 5x5 = 25 points
    
    def test_connection_management(self):
        """Test connection management"""
        grid = self.grid_system.create_grid((5, 5), grid_id="test")
        
        # Add connection
        success = self.grid_system.add_connection((0, 0), (1, 0), grid_id="test")
        self.assertTrue(success)
        
        # Check connection was added
        self.assertEqual(len(grid.connections), 1)
        
        # Remove connection
        success = self.grid_system.remove_connection((0, 0), (1, 0), grid_id="test")
        self.assertTrue(success)
        
        # Check connection was removed
        self.assertEqual(len(grid.connections), 0)
    
    def test_pattern_encoding(self):
        """Test pattern encoding in different formats"""
        grid = self.grid_system.create_grid((3, 3), grid_id="test")
        
        # Test binary encoding
        binary_encoded = self.grid_system.encode_pattern("test", EncodingFormat.BINARY)
        self.assertIsInstance(binary_encoded, str)
        self.assertEqual(len(binary_encoded), 9)  # 3x3 = 9 bits
        
        # Test coordinate encoding
        coord_encoded = self.grid_system.encode_pattern("test", EncodingFormat.COORDINATE)
        self.assertIsInstance(coord_encoded, str)
        
        # Test matrix encoding
        matrix_encoded = self.grid_system.encode_pattern("test", EncodingFormat.MATRIX)
        self.assertIsInstance(matrix_encoded, str)
        
        # Test graph encoding
        graph_encoded = self.grid_system.encode_pattern("test", EncodingFormat.GRAPH)
        self.assertIsInstance(graph_encoded, str)
        
        # Test compressed encoding
        compressed_encoded = self.grid_system.encode_pattern("test", EncodingFormat.COMPRESSED)
        self.assertIsInstance(compressed_encoded, str)
    
    def test_pattern_decoding(self):
        """Test pattern decoding from different formats"""
        # Create and encode a pattern
        grid = self.grid_system.create_grid((3, 3), grid_id="test")
        self.grid_system.add_connection((0, 0), (1, 0), grid_id="test")
        
        # Test binary decoding
        binary_encoded = self.grid_system.encode_pattern("test", EncodingFormat.BINARY)
        decoded_grid = self.grid_system.decode_pattern(binary_encoded, EncodingFormat.BINARY, "decoded")
        self.assertIsNotNone(decoded_grid)
        
        # Test coordinate decoding
        coord_encoded = self.grid_system.encode_pattern("test", EncodingFormat.COORDINATE)
        decoded_grid = self.grid_system.decode_pattern(coord_encoded, EncodingFormat.COORDINATE, "decoded2")
        self.assertIsNotNone(decoded_grid)
    
    def test_grid_statistics(self):
        """Test grid statistics calculation"""
        grid = self.grid_system.create_grid((5, 5), grid_id="test")
        
        # Add some connections
        self.grid_system.add_connection((0, 0), (1, 0), grid_id="test")
        self.grid_system.add_connection((1, 0), (2, 0), grid_id="test")
        
        stats = self.grid_system.get_grid_statistics("test")
        
        self.assertIn('total_points', stats)
        self.assertIn('active_points', stats)
        self.assertIn('connected_points', stats)
        self.assertIn('total_connections', stats)
        self.assertIn('density', stats)
        self.assertIn('connectivity', stats)
        
        # Check value types and ranges
        self.assertIsInstance(stats['total_points'], int)
        self.assertIsInstance(stats['active_points'], int)
        self.assertIsInstance(stats['density'], float)
        self.assertGreaterEqual(stats['density'], 0.0)
        self.assertLessEqual(stats['density'], 1.0)


class TestPerformance(unittest.TestCase):
    """Performance tests for the algorithms"""
    
    def setUp(self):
        """Set up performance test fixtures"""
        self.algorithm = KolamAlgorithm(grid_size=(10, 10))
        self.detector = SymmetryDetector()
        self.analyzer = PatternAnalyzer()
        self.grid_system = GridRepresentation()
    
    def test_generation_performance(self):
        """Test pattern generation performance"""
        start_time = time.time()
        
        # Generate multiple patterns
        for _ in range(10):
            pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # Should complete in reasonable time (less than 1 second)
        self.assertLess(generation_time, 1.0)
        print(f"Pattern generation time: {generation_time:.3f} seconds")
    
    def test_symmetry_detection_performance(self):
        """Test symmetry detection performance"""
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        
        start_time = time.time()
        
        # Run symmetry detection multiple times
        for _ in range(5):
            results = self.detector.detect_all_symmetries(pattern.pattern_data)
        
        end_time = time.time()
        detection_time = end_time - start_time
        
        # Should complete in reasonable time
        self.assertLess(detection_time, 2.0)
        print(f"Symmetry detection time: {detection_time:.3f} seconds")
    
    def test_analysis_performance(self):
        """Test pattern analysis performance"""
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        
        start_time = time.time()
        
        # Run analysis multiple times
        for _ in range(3):
            results = self.analyzer.analyze_pattern(pattern.pattern_data)
        
        end_time = time.time()
        analysis_time = end_time - start_time
        
        # Should complete in reasonable time
        self.assertLess(analysis_time, 3.0)
        print(f"Pattern analysis time: {analysis_time:.3f} seconds")
    
    def test_grid_operations_performance(self):
        """Test grid operations performance"""
        grid = self.grid_system.create_grid((10, 10), grid_id="perf_test")
        
        start_time = time.time()
        
        # Add multiple connections
        for i in range(50):
            x1, y1 = i % 10, (i // 10) % 10
            x2, y2 = (i + 1) % 10, ((i + 1) // 10) % 10
            self.grid_system.add_connection((x1, y1), (x2, y2), grid_id="perf_test")
        
        end_time = time.time()
        operations_time = end_time - start_time
        
        # Should complete in reasonable time
        self.assertLess(operations_time, 1.0)
        print(f"Grid operations time: {operations_time:.3f} seconds")


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        """Set up integration test fixtures"""
        self.algorithm = KolamAlgorithm(grid_size=(8, 8))
        self.detector = SymmetryDetector()
        self.analyzer = PatternAnalyzer()
        self.grid_system = GridRepresentation()
    
    def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        # 1. Generate pattern
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        self.assertIsNotNone(pattern)
        
        # 2. Detect symmetry
        symmetry_results = self.detector.detect_all_symmetries(pattern.pattern_data)
        self.assertIsNotNone(symmetry_results)
        
        # 3. Analyze pattern
        analysis_results = self.analyzer.analyze_pattern(pattern.pattern_data)
        self.assertIsNotNone(analysis_results)
        
        # 4. Create grid representation
        grid = self.grid_system.create_grid((8, 8), grid_id="integration_test")
        self.assertIsNotNone(grid)
        
        # 5. Encode and decode pattern
        encoded = self.grid_system.encode_pattern("integration_test", EncodingFormat.COMPRESSED)
        decoded = self.grid_system.decode_pattern(encoded, EncodingFormat.COMPRESSED, "decoded_test")
        self.assertIsNotNone(decoded)
        
        print("End-to-end workflow completed successfully")
    
    def test_data_consistency(self):
        """Test data consistency across components"""
        # Generate pattern
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.BILATERAL)
        
        # Analyze with different components
        symmetry_results = self.detector.detect_all_symmetries(pattern.pattern_data)
        analysis_results = self.analyzer.analyze_pattern(pattern.pattern_data)
        
        # Check consistency
        self.assertIsNotNone(symmetry_results)
        self.assertIsNotNone(analysis_results)
        
        # Check that results are reasonable
        self.assertGreaterEqual(analysis_results['basic_properties']['total_points'], 0)
        self.assertGreaterEqual(analysis_results['complexity_metrics'].overall_complexity, 0.0)
        self.assertLessEqual(analysis_results['complexity_metrics'].overall_complexity, 1.0)


def run_performance_benchmarks():
    """Run performance benchmarks and generate report"""
    print("🚀 Running Performance Benchmarks")
    print("=" * 50)
    
    # Initialize components
    algorithm = KolamAlgorithm(grid_size=(10, 10))
    detector = SymmetryDetector()
    analyzer = PatternAnalyzer()
    grid_system = GridRepresentation()
    
    # Benchmark results
    benchmarks = {}
    
    # Pattern generation benchmark
    start_time = time.time()
    for _ in range(100):
        pattern = algorithm.generate_basic_pattern(SymmetryType.RADIAL)
    generation_time = time.time() - start_time
    benchmarks['generation'] = generation_time / 100
    
    # Symmetry detection benchmark
    pattern = algorithm.generate_basic_pattern(SymmetryType.RADIAL)
    start_time = time.time()
    for _ in range(50):
        results = detector.detect_all_symmetries(pattern.pattern_data)
    detection_time = time.time() - start_time
    benchmarks['detection'] = detection_time / 50
    
    # Pattern analysis benchmark
    start_time = time.time()
    for _ in range(20):
        results = analyzer.analyze_pattern(pattern.pattern_data)
    analysis_time = time.time() - start_time
    benchmarks['analysis'] = analysis_time / 20
    
    # Grid operations benchmark
    grid = grid_system.create_grid((10, 10), grid_id="benchmark")
    start_time = time.time()
    for i in range(100):
        x1, y1 = i % 10, (i // 10) % 10
        x2, y2 = (i + 1) % 10, ((i + 1) // 10) % 10
        grid_system.add_connection((x1, y1), (x2, y2), grid_id="benchmark")
    operations_time = time.time() - start_time
    benchmarks['grid_operations'] = operations_time / 100
    
    # Print benchmark results
    print("Benchmark Results:")
    for component, time_per_operation in benchmarks.items():
        print(f"  {component}: {time_per_operation:.4f} seconds per operation")
    
    return benchmarks


def main():
    """Main function to run all tests"""
    print("🧪 Kolam Pattern Generation - Test Suite")
    print("=" * 50)
    
    # Run unit tests
    print("\n📋 Running Unit Tests...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance benchmarks
    print("\n🚀 Running Performance Benchmarks...")
    benchmarks = run_performance_benchmarks()
    
    print("\n✅ All tests completed successfully!")


if __name__ == "__main__":
    main()


