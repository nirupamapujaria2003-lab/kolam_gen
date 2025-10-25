"""
Test script to check all imports
"""

print("Testing imports...")

try:
    from kolam_algorithm import KolamAlgorithm, SymmetryType, ComplexityLevel, KolamPattern
    print("✓ kolam_algorithm imported successfully")
except Exception as e:
    print(f"✗ kolam_algorithm import failed: {e}")

try:
    from symmetry_detection import SymmetryDetector
    print("✓ symmetry_detection imported successfully")
except Exception as e:
    print(f"✗ symmetry_detection import failed: {e}")

try:
    from pattern_analysis import PatternAnalyzer
    print("✓ pattern_analysis imported successfully")
except Exception as e:
    print(f"✗ pattern_analysis import failed: {e}")

try:
    from grid_representation import GridRepresentation, GridType, EncodingFormat
    print("✓ grid_representation imported successfully")
except Exception as e:
    print(f"✗ grid_representation import failed: {e}")

try:
    from kolam_generator import KolamGenerator, GenerationParameters, GenerationResult
    print("✓ kolam_generator imported successfully")
except Exception as e:
    print(f"✗ kolam_generator import failed: {e}")

try:
    from kolam_visualizer import KolamVisualizer, VisualizationConfig, VisualizationStyle, ExportFormat
    print("✓ kolam_visualizer imported successfully")
except Exception as e:
    print(f"✗ kolam_visualizer import failed: {e}")

print("\nAll imports tested!")

