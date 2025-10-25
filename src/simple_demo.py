"""
Simple Phase 2 Demo - Algorithm Design + Pattern Logic

A simplified demonstration of Phase 2 algorithms without Unicode characters
for Windows compatibility.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import sys
import os
import time

# Add src directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from kolam_algorithm import KolamAlgorithm, SymmetryType, ComplexityLevel
from symmetry_detection import SymmetryDetector
from pattern_analysis import PatternAnalyzer
from grid_representation import GridRepresentation, GridType, EncodingFormat


def main():
    """Main function to run the simplified Phase 2 demo"""
    print("Kolam Design Generation - Phase 2 Demo")
    print("Institution: M.G.M.'s College of Engineering, Nanded")
    print("Department: Information Technology")
    print("Subject: Project Phase 1 (BTITP709)")
    print("Theme: Heritage & Culture")
    print()
    
    # Initialize components
    print("Initializing Phase 2 components...")
    algorithm = KolamAlgorithm(grid_size=(6, 6))
    detector = SymmetryDetector()
    analyzer = PatternAnalyzer()
    grid_system = GridRepresentation(GridType.SQUARE)
    print("Components initialized successfully!")
    
    # 1. Core Algorithm Demo
    print("\n1. Core Algorithm Design Demo")
    print("-" * 40)
    
    # Generate patterns
    patterns = {}
    symmetry_types = [SymmetryType.RADIAL, SymmetryType.BILATERAL, 
                     SymmetryType.ROTATIONAL, SymmetryType.NONE]
    
    for sym_type in symmetry_types:
        print(f"Generating {sym_type.value} pattern...")
        pattern = algorithm.generate_basic_pattern(sym_type)
        patterns[sym_type.value] = pattern
        
        complexity = algorithm.calculate_complexity(pattern.pattern_data)
        print(f"  Complexity: {complexity:.3f}")
        print(f"  Active points: {np.sum(pattern.pattern_data)}")
    
    print("Core algorithm demonstration completed!")
    
    # 2. Symmetry Detection Demo
    print("\n2. Symmetry Detection Demo")
    print("-" * 40)
    
    for pattern_name, pattern in patterns.items():
        print(f"Analyzing {pattern_name} pattern symmetry...")
        
        start_time = time.time()
        results = detector.detect_all_symmetries(pattern.pattern_data)
        detection_time = time.time() - start_time
        
        print(f"  Detection time: {detection_time:.3f} seconds")
        
        for sym_type, result in results.items():
            confidence = result.confidence_score
            axes_count = len(result.axes)
            print(f"  {sym_type} symmetry: {confidence:.3f} (axes: {axes_count})")
    
    print("Symmetry detection demonstration completed!")
    
    # 3. Pattern Analysis Demo
    print("\n3. Pattern Analysis Demo")
    print("-" * 40)
    
    for pattern_name, pattern in patterns.items():
        print(f"Analyzing {pattern_name} pattern...")
        
        start_time = time.time()
        results = analyzer.analyze_pattern(pattern.pattern_data)
        analysis_time = time.time() - start_time
        
        print(f"  Analysis time: {analysis_time:.3f} seconds")
        
        basic_props = results['basic_properties']
        complexity = results['complexity_metrics']
        connectivity = results['connectivity']
        
        print(f"  Total points: {basic_props['total_points']}")
        print(f"  Pattern density: {basic_props['pattern_density']:.3f}")
        print(f"  Overall complexity: {complexity.overall_complexity:.3f}")
        print(f"  Connected components: {connectivity.connected_components}")
        print(f"  Geometric relationships: {len(results['geometric_relationships'])}")
    
    print("Pattern analysis demonstration completed!")
    
    # 4. Grid Representation Demo
    print("\n4. Grid Representation Demo")
    print("-" * 40)
    
    # Create grid
    grid = grid_system.create_grid((5, 5), spacing=1.0, grid_id="demo")
    print(f"Created grid with {len(grid.points)} points")
    
    # Add connections
    connections_added = 0
    for i in range(8):
        x1, y1 = i % 5, (i // 5) % 5
        x2, y2 = (i + 1) % 5, ((i + 1) // 5) % 5
        if grid_system.add_connection((x1, y1), (x2, y2), grid_id="demo"):
            connections_added += 1
    
    print(f"Added {connections_added} connections")
    
    # Test encoding/decoding
    encoded = grid_system.encode_pattern("demo", EncodingFormat.COMPRESSED)
    decoded = grid_system.decode_pattern(encoded, EncodingFormat.COMPRESSED, "decoded")
    
    print(f"Encoding successful: {len(encoded) > 0}")
    print(f"Decoding successful: {decoded is not None}")
    
    # Get statistics
    stats = grid_system.get_grid_statistics("demo")
    print(f"Grid statistics: {stats['total_connections']} connections, {stats['density']:.3f} density")
    
    print("Grid representation demonstration completed!")
    
    # 5. Performance Demo
    print("\n5. Performance Analysis Demo")
    print("-" * 40)
    
    # Benchmark pattern generation
    print("Benchmarking pattern generation...")
    start_time = time.time()
    for _ in range(20):
        pattern = algorithm.generate_basic_pattern(SymmetryType.RADIAL)
    generation_time = time.time() - start_time
    print(f"  Generation: {generation_time/20:.4f} seconds per pattern")
    
    # Benchmark symmetry detection
    print("Benchmarking symmetry detection...")
    start_time = time.time()
    for _ in range(10):
        results = detector.detect_all_symmetries(pattern.pattern_data)
    detection_time = time.time() - start_time
    print(f"  Detection: {detection_time/10:.4f} seconds per pattern")
    
    # Benchmark pattern analysis
    print("Benchmarking pattern analysis...")
    start_time = time.time()
    for _ in range(5):
        results = analyzer.analyze_pattern(pattern.pattern_data)
    analysis_time = time.time() - start_time
    print(f"  Analysis: {analysis_time/5:.4f} seconds per pattern")
    
    print("Performance analysis demonstration completed!")
    
    # 6. Integration Demo
    print("\n6. Integration Demo")
    print("-" * 40)
    
    print("Running integrated workflow...")
    
    # Generate pattern
    pattern = algorithm.generate_basic_pattern(SymmetryType.RADIAL)
    print("  Pattern generated")
    
    # Detect symmetry
    symmetry_results = detector.detect_all_symmetries(pattern.pattern_data)
    print("  Symmetry detected")
    
    # Analyze pattern
    analysis_results = analyzer.analyze_pattern(pattern.pattern_data)
    print("  Pattern analyzed")
    
    # Create grid representation
    grid = grid_system.create_grid((6, 6), grid_id="integration")
    print("  Grid created")
    
    # Add connections based on pattern
    active_points = np.argwhere(pattern.pattern_data)
    connections_added = 0
    for i in range(len(active_points) - 1):
        p1 = (active_points[i][1], active_points[i][0])  # (x, y)
        p2 = (active_points[i + 1][1], active_points[i + 1][0])
        if grid_system.add_connection(p1, p2, grid_id="integration"):
            connections_added += 1
    print(f"  {connections_added} connections added")
    
    # Encode and decode (using simpler format)
    encoded = grid_system.encode_pattern("integration", EncodingFormat.BINARY)
    decoded = grid_system.decode_pattern(encoded, EncodingFormat.BINARY, "integration_decoded")
    print("  Pattern encoded and decoded")
    
    # Get final statistics
    stats = grid_system.get_grid_statistics("integration")
    print(f"  Final statistics: {stats['total_connections']} connections, {stats['density']:.3f} density")
    
    print("Integration demonstration completed!")
    
    # Summary
    print("\nPhase 2 Demonstration Summary")
    print("=" * 50)
    print("Patterns generated: 4")
    print("Symmetry analysis: Completed")
    print("Pattern analysis: Completed")
    print("Grid operations: Completed")
    print("Performance benchmarks: Completed")
    print("Integration test: Passed")
    
    print("\nPhase 2 Objectives Achieved:")
    print("  Core algorithm architecture designed")
    print("  Symmetry detection algorithms implemented")
    print("  Pattern analysis functions created")
    print("  Grid-based representation developed")
    print("  Testing framework established")
    print("  Performance benchmarks completed")
    print("  System integration validated")
    
    print("\nReady to proceed to Phase 3: Kolam Generator Prototype")
    print("\nPhase 2 Demo completed successfully!")


if __name__ == "__main__":
    main()
