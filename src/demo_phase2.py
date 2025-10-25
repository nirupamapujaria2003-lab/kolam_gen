"""
Phase 2 Demo - Algorithm Design + Pattern Logic

This script demonstrates the core algorithms and pattern logic
developed in Phase 2 of the Kolam Design Generation project.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import matplotlib.pyplot as plt
import sys
import os
from typing import List, Dict
import time

# Add src directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from kolam_algorithm import KolamAlgorithm, SymmetryType, ComplexityLevel
from symmetry_detection import SymmetryDetector
from pattern_analysis import PatternAnalyzer
from grid_representation import GridRepresentation, GridType, EncodingFormat


class Phase2Demo:
    """
    Demonstration of Phase 2 algorithms and pattern logic
    
    Shows the core functionality of:
    - Pattern generation algorithms
    - Symmetry detection
    - Pattern analysis
    - Grid representation
    - Testing framework
    """
    
    def __init__(self):
        """Initialize the Phase 2 demo"""
        self.algorithm = KolamAlgorithm(grid_size=(8, 8))
        self.detector = SymmetryDetector()
        self.analyzer = PatternAnalyzer()
        self.grid_system = GridRepresentation(GridType.SQUARE)
        
        # Demo results storage
        self.demo_results = {}
    
    def run_complete_demo(self):
        """Run the complete Phase 2 demonstration"""
        print("Phase 2: Algorithm Design + Pattern Logic Demo")
        print("=" * 60)
        
        # 1. Core Algorithm Design
        self.demo_core_algorithm()
        
        # 2. Symmetry Detection
        self.demo_symmetry_detection()
        
        # 3. Pattern Analysis
        self.demo_pattern_analysis()
        
        # 4. Grid Representation
        self.demo_grid_representation()
        
        # 5. Testing Framework
        self.demo_testing_framework()
        
        # 6. Performance Analysis
        self.demo_performance_analysis()
        
        # 7. Integration Demo
        self.demo_integration()
        
        print("\nPhase 2 Demo completed successfully!")
        self.print_summary()
    
    def demo_core_algorithm(self):
        """Demonstrate core algorithm design"""
        print("\nCore Algorithm Design Demo")
        print("-" * 40)
        
        # Generate patterns with different symmetry types
        symmetry_types = [SymmetryType.RADIAL, SymmetryType.BILATERAL, 
                         SymmetryType.ROTATIONAL, SymmetryType.NONE]
        
        patterns = {}
        for sym_type in symmetry_types:
            print(f"Generating {sym_type.value} pattern...")
            pattern = self.algorithm.generate_basic_pattern(sym_type)
            patterns[sym_type.value] = pattern
            
            # Calculate complexity
            complexity = self.algorithm.calculate_complexity(pattern.pattern_data)
            print(f"  Complexity: {complexity:.3f}")
            print(f"  Active points: {np.sum(pattern.pattern_data)}")
            print(f"  Pattern shape: {pattern.pattern_data.shape}")
        
        self.demo_results['patterns'] = patterns
        print("✅ Core algorithm demonstration completed")
    
    def demo_symmetry_detection(self):
        """Demonstrate symmetry detection algorithms"""
        print("\n🔄 Symmetry Detection Demo")
        print("-" * 40)
        
        # Test symmetry detection on generated patterns
        symmetry_results = {}
        
        for pattern_name, pattern in self.demo_results['patterns'].items():
            print(f"Analyzing {pattern_name} pattern symmetry...")
            
            start_time = time.time()
            results = self.detector.detect_all_symmetries(pattern.pattern_data)
            detection_time = time.time() - start_time
            
            print(f"  Detection time: {detection_time:.3f} seconds")
            
            # Print symmetry results
            for sym_type, result in results.items():
                confidence = result.confidence_score
                axes_count = len(result.axes)
                print(f"  {sym_type} symmetry: {confidence:.3f} (axes: {axes_count})")
            
            symmetry_results[pattern_name] = results
        
        self.demo_results['symmetry_results'] = symmetry_results
        print("✅ Symmetry detection demonstration completed")
    
    def demo_pattern_analysis(self):
        """Demonstrate pattern analysis functions"""
        print("\n🔍 Pattern Analysis Demo")
        print("-" * 40)
        
        analysis_results = {}
        
        for pattern_name, pattern in self.demo_results['patterns'].items():
            print(f"Analyzing {pattern_name} pattern...")
            
            start_time = time.time()
            results = self.analyzer.analyze_pattern(pattern.pattern_data)
            analysis_time = time.time() - start_time
            
            print(f"  Analysis time: {analysis_time:.3f} seconds")
            
            # Print key metrics
            basic_props = results['basic_properties']
            complexity = results['complexity_metrics']
            connectivity = results['connectivity']
            
            print(f"  Total points: {basic_props['total_points']}")
            print(f"  Pattern density: {basic_props['pattern_density']:.3f}")
            print(f"  Overall complexity: {complexity.overall_complexity:.3f}")
            print(f"  Connected components: {connectivity.connected_components}")
            print(f"  Connectivity score: {connectivity.connectivity_score:.3f}")
            print(f"  Geometric relationships: {len(results['geometric_relationships'])}")
            
            analysis_results[pattern_name] = results
        
        self.demo_results['analysis_results'] = analysis_results
        print("✅ Pattern analysis demonstration completed")
    
    def demo_grid_representation(self):
        """Demonstrate grid representation system"""
        print("\n🗂️ Grid Representation Demo")
        print("-" * 40)
        
        # Create different types of grids
        grid_types = [GridType.SQUARE, GridType.CIRCULAR, GridType.HEXAGONAL]
        grids = {}
        
        for grid_type in grid_types:
            print(f"Creating {grid_type.value} grid...")
            
            grid_system = GridRepresentation(grid_type)
            grid = grid_system.create_grid((6, 6), spacing=1.0, grid_id=f"{grid_type.value}_demo")
            
            # Add some connections
            connections_added = 0
            for i in range(10):
                x1, y1 = i % 6, (i // 6) % 6
                x2, y2 = (i + 1) % 6, ((i + 1) // 6) % 6
                if grid_system.add_connection((x1, y1), (x2, y2), grid_id=f"{grid_type.value}_demo"):
                    connections_added += 1
            
            print(f"  Points: {len(grid.points)}")
            print(f"  Connections: {connections_added}")
            
            # Test encoding/decoding
            encoded = grid_system.encode_pattern(f"{grid_type.value}_demo", EncodingFormat.COMPRESSED)
            decoded = grid_system.decode_pattern(encoded, EncodingFormat.COMPRESSED, f"{grid_type.value}_decoded")
            
            print(f"  Encoding successful: {len(encoded) > 0}")
            print(f"  Decoding successful: {decoded is not None}")
            
            grids[grid_type.value] = {
                'grid': grid,
                'system': grid_system,
                'encoded': encoded,
                'decoded': decoded
            }
        
        self.demo_results['grids'] = grids
        print("✅ Grid representation demonstration completed")
    
    def demo_testing_framework(self):
        """Demonstrate testing framework"""
        print("\n🧪 Testing Framework Demo")
        print("-" * 40)
        
        # Run basic tests
        test_results = {}
        
        # Test pattern generation
        print("Testing pattern generation...")
        start_time = time.time()
        test_pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        generation_time = time.time() - start_time
        
        test_results['generation_time'] = generation_time
        test_results['generation_success'] = test_pattern is not None
        
        # Test symmetry detection
        print("Testing symmetry detection...")
        start_time = time.time()
        symmetry_results = self.detector.detect_all_symmetries(test_pattern.pattern_data)
        detection_time = time.time() - start_time
        
        test_results['detection_time'] = detection_time
        test_results['detection_success'] = len(symmetry_results) > 0
        
        # Test pattern analysis
        print("Testing pattern analysis...")
        start_time = time.time()
        analysis_results = self.analyzer.analyze_pattern(test_pattern.pattern_data)
        analysis_time = time.time() - start_time
        
        test_results['analysis_time'] = analysis_time
        test_results['analysis_success'] = 'complexity_metrics' in analysis_results
        
        # Test grid operations
        print("Testing grid operations...")
        grid = self.grid_system.create_grid((5, 5), grid_id="test")
        start_time = time.time()
        
        connections_added = 0
        for i in range(5):
            x1, y1 = i % 5, (i // 5) % 5
            x2, y2 = (i + 1) % 5, ((i + 1) // 5) % 5
            if self.grid_system.add_connection((x1, y1), (x2, y2), grid_id="test"):
                connections_added += 1
        
        operations_time = time.time() - start_time
        
        test_results['operations_time'] = operations_time
        test_results['operations_success'] = connections_added > 0
        
        # Print test results
        print("Test Results:")
        for test_name, result in test_results.items():
            if isinstance(result, bool):
                status = "✅ PASS" if result else "❌ FAIL"
                print(f"  {test_name}: {status}")
            else:
                print(f"  {test_name}: {result:.3f} seconds")
        
        self.demo_results['test_results'] = test_results
        print("✅ Testing framework demonstration completed")
    
    def demo_performance_analysis(self):
        """Demonstrate performance analysis"""
        print("\n⚡ Performance Analysis Demo")
        print("-" * 40)
        
        # Performance benchmarks
        benchmarks = {}
        
        # Pattern generation benchmark
        print("Benchmarking pattern generation...")
        start_time = time.time()
        for _ in range(50):
            pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        generation_time = time.time() - start_time
        benchmarks['generation'] = generation_time / 50
        
        # Symmetry detection benchmark
        print("Benchmarking symmetry detection...")
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        start_time = time.time()
        for _ in range(25):
            results = self.detector.detect_all_symmetries(pattern.pattern_data)
        detection_time = time.time() - start_time
        benchmarks['detection'] = detection_time / 25
        
        # Pattern analysis benchmark
        print("Benchmarking pattern analysis...")
        start_time = time.time()
        for _ in range(10):
            results = self.analyzer.analyze_pattern(pattern.pattern_data)
        analysis_time = time.time() - start_time
        benchmarks['analysis'] = analysis_time / 10
        
        # Grid operations benchmark
        print("Benchmarking grid operations...")
        grid = self.grid_system.create_grid((8, 8), grid_id="benchmark")
        start_time = time.time()
        for i in range(25):
            x1, y1 = i % 8, (i // 8) % 8
            x2, y2 = (i + 1) % 8, ((i + 1) // 8) % 8
            self.grid_system.add_connection((x1, y1), (x2, y2), grid_id="benchmark")
        operations_time = time.time() - start_time
        benchmarks['grid_operations'] = operations_time / 25
        
        # Print benchmark results
        print("Performance Benchmarks:")
        for component, time_per_operation in benchmarks.items():
            print(f"  {component}: {time_per_operation:.4f} seconds per operation")
        
        self.demo_results['benchmarks'] = benchmarks
        print("✅ Performance analysis demonstration completed")
    
    def demo_integration(self):
        """Demonstrate system integration"""
        print("\n🔗 Integration Demo")
        print("-" * 40)
        
        # Create a comprehensive test case
        print("Running integrated workflow...")
        
        # 1. Generate pattern
        pattern = self.algorithm.generate_basic_pattern(SymmetryType.RADIAL)
        print("  ✅ Pattern generated")
        
        # 2. Detect symmetry
        symmetry_results = self.detector.detect_all_symmetries(pattern.pattern_data)
        print("  ✅ Symmetry detected")
        
        # 3. Analyze pattern
        analysis_results = self.analyzer.analyze_pattern(pattern.pattern_data)
        print("  ✅ Pattern analyzed")
        
        # 4. Create grid representation
        grid = self.grid_system.create_grid((8, 8), grid_id="integration")
        print("  ✅ Grid created")
        
        # 5. Add connections based on pattern
        active_points = np.argwhere(pattern.pattern_data)
        connections_added = 0
        for i in range(len(active_points) - 1):
            p1 = (active_points[i][1], active_points[i][0])  # (x, y)
            p2 = (active_points[i + 1][1], active_points[i + 1][0])
            if self.grid_system.add_connection(p1, p2, grid_id="integration"):
                connections_added += 1
        print(f"  ✅ {connections_added} connections added")
        
        # 6. Encode and decode
        encoded = self.grid_system.encode_pattern("integration", EncodingFormat.COMPRESSED)
        decoded = self.grid_system.decode_pattern(encoded, EncodingFormat.COMPRESSED, "integration_decoded")
        print("  ✅ Pattern encoded and decoded")
        
        # 7. Get final statistics
        stats = self.grid_system.get_grid_statistics("integration")
        print(f"  ✅ Final statistics: {stats['total_connections']} connections, {stats['density']:.3f} density")
        
        self.demo_results['integration'] = {
            'pattern': pattern,
            'symmetry_results': symmetry_results,
            'analysis_results': analysis_results,
            'grid': grid,
            'encoded': encoded,
            'decoded': decoded,
            'stats': stats
        }
        
        print("✅ Integration demonstration completed")
    
    def print_summary(self):
        """Print demonstration summary"""
        print("\n📊 Phase 2 Demonstration Summary")
        print("=" * 60)
        
        # Pattern generation summary
        if 'patterns' in self.demo_results:
            print(f"Patterns generated: {len(self.demo_results['patterns'])}")
            for name, pattern in self.demo_results['patterns'].items():
                complexity = self.algorithm.calculate_complexity(pattern.pattern_data)
                print(f"  {name}: complexity {complexity:.3f}")
        
        # Symmetry detection summary
        if 'symmetry_results' in self.demo_results:
            print(f"Symmetry analysis completed for {len(self.demo_results['symmetry_results'])} patterns")
        
        # Pattern analysis summary
        if 'analysis_results' in self.demo_results:
            print(f"Pattern analysis completed for {len(self.demo_results['analysis_results'])} patterns")
        
        # Grid representation summary
        if 'grids' in self.demo_results:
            print(f"Grid types tested: {len(self.demo_results['grids'])}")
            for name, grid_data in self.demo_results['grids'].items():
                print(f"  {name}: {len(grid_data['grid'].points)} points")
        
        # Performance summary
        if 'benchmarks' in self.demo_results:
            print("Performance benchmarks:")
            for component, time_per_op in self.demo_results['benchmarks'].items():
                print(f"  {component}: {time_per_op:.4f}s per operation")
        
        # Test results summary
        if 'test_results' in self.demo_results:
            passed_tests = sum(1 for result in self.demo_results['test_results'].values() 
                             if isinstance(result, bool) and result)
            total_tests = sum(1 for result in self.demo_results['test_results'].values() 
                            if isinstance(result, bool))
            print(f"Tests passed: {passed_tests}/{total_tests}")
        
        print("\n🎯 Phase 2 Objectives Achieved:")
        print("  ✅ Core algorithm architecture designed")
        print("  ✅ Symmetry detection algorithms implemented")
        print("  ✅ Pattern analysis functions created")
        print("  ✅ Grid-based representation developed")
        print("  ✅ Testing framework established")
        print("  ✅ Performance benchmarks completed")
        print("  ✅ System integration validated")
        
        print("\n🚀 Ready to proceed to Phase 3: Kolam Generator Prototype")


def main():
    """Main function to run the Phase 2 demo"""
    print("🌀 Kolam Design Generation - Phase 2 Demo")
    print("Institution: M.G.M.'s College of Engineering, Nanded")
    print("Department: Information Technology")
    print("Subject: Project Phase 1 (BTITP709)")
    print("Theme: Heritage & Culture")
    print()
    
    # Create and run demo
    demo = Phase2Demo()
    demo.run_complete_demo()


if __name__ == "__main__":
    main()
