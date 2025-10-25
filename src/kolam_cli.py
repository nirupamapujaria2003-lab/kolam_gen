"""
Kolam Command-Line Interface - Phase 3

This module provides a comprehensive command-line interface for the Kolam
Design Generation system, allowing users to generate, visualize, and manage
patterns through terminal commands.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import argparse
import sys
import os
import json
import time
from typing import List, Dict, Optional
from datetime import datetime

# Import Phase 3 components
from kolam_generator import KolamGenerator, GenerationParameters, GenerationResult
from kolam_visualizer import KolamVisualizer, VisualizationConfig, VisualizationStyle, ExportFormat
from kolam_algorithm import SymmetryType, ComplexityLevel


class KolamCLI:
    """
    Command-line interface for Kolam Design Generation
    
    Provides comprehensive CLI functionality for pattern generation,
    visualization, and management.
    """
    
    def __init__(self):
        """Initialize the CLI"""
        self.generator = KolamGenerator()
        self.visualizer = KolamVisualizer()
        self.session_data = {
            'patterns_generated': 0,
            'session_start': time.time(),
            'output_directory': 'output'
        }
        
        # Create output directory
        os.makedirs(self.session_data['output_directory'], exist_ok=True)
    
    def run(self, args: List[str] = None):
        """Run the CLI with given arguments"""
        parser = self._create_parser()
        parsed_args = parser.parse_args(args)
        
        try:
            # Execute command
            if parsed_args.command == 'generate':
                self._handle_generate(parsed_args)
            elif parsed_args.command == 'visualize':
                self._handle_visualize(parsed_args)
            elif parsed_args.command == 'batch':
                self._handle_batch(parsed_args)
            elif parsed_args.command == 'compare':
                self._handle_compare(parsed_args)
            elif parsed_args.command == 'export':
                self._handle_export(parsed_args)
            elif parsed_args.command == 'stats':
                self._handle_stats(parsed_args)
            elif parsed_args.command == 'interactive':
                self._handle_interactive(parsed_args)
            else:
                parser.print_help()
        
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            sys.exit(1)
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser"""
        parser = argparse.ArgumentParser(
            description="Kolam Design Generation CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python kolam_cli.py generate --symmetry radial --complexity intermediate
  python kolam_cli.py visualize --input pattern.json --output pattern.png
  python kolam_cli.py batch --count 10 --symmetry bilateral
  python kolam_cli.py compare --patterns pattern1.json pattern2.json
  python kolam_cli.py export --input pattern.json --format png --quality high
  python kolam_cli.py stats
  python kolam_cli.py interactive
            """
        )
        
        # Main command
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Generate command
        generate_parser = subparsers.add_parser('generate', help='Generate a Kolam pattern')
        generate_parser.add_argument('--grid-size', type=int, nargs=2, default=[8, 8],
                                   help='Grid size (width height)')
        generate_parser.add_argument('--symmetry', choices=['radial', 'bilateral', 'rotational', 'none'],
                                   default='radial', help='Symmetry type')
        generate_parser.add_argument('--complexity', choices=['basic', 'intermediate', 'advanced', 'expert'],
                                   default='intermediate', help='Complexity level')
        generate_parser.add_argument('--density', type=float, default=0.5,
                                   help='Pattern density (0.0 to 1.0)')
        generate_parser.add_argument('--seed', type=int, help='Random seed for reproducibility')
        generate_parser.add_argument('--output', '-o', help='Output filename')
        generate_parser.add_argument('--show', action='store_true', help='Show visualization')
        generate_parser.add_argument('--variations', type=int, default=0,
                                   help='Number of variations to generate')
        
        # Visualize command
        visualize_parser = subparsers.add_parser('visualize', help='Visualize a Kolam pattern')
        visualize_parser.add_argument('--input', '-i', required=True, help='Input pattern file')
        visualize_parser.add_argument('--output', '-o', help='Output image file')
        visualize_parser.add_argument('--style', choices=['classic', 'modern', 'minimal', 'colorful', 'artistic'],
                                    default='classic', help='Visualization style')
        visualize_parser.add_argument('--size', type=int, nargs=2, default=[10, 10],
                                    help='Figure size (width height)')
        visualize_parser.add_argument('--show-grid', action='store_true', help='Show grid')
        visualize_parser.add_argument('--show-metadata', action='store_true', help='Show metadata')
        
        # Batch command
        batch_parser = subparsers.add_parser('batch', help='Generate multiple patterns')
        batch_parser.add_argument('--count', type=int, default=5, help='Number of patterns to generate')
        batch_parser.add_argument('--symmetry', choices=['radial', 'bilateral', 'rotational', 'none'],
                                default='radial', help='Symmetry type')
        batch_parser.add_argument('--complexity', choices=['basic', 'intermediate', 'advanced', 'expert'],
                                default='intermediate', help='Complexity level')
        batch_parser.add_argument('--output-dir', default='batch_output', help='Output directory')
        batch_parser.add_argument('--format', choices=['png', 'jpg', 'pdf', 'svg'],
                                default='png', help='Output format')
        
        # Compare command
        compare_parser = subparsers.add_parser('compare', help='Compare multiple patterns')
        compare_parser.add_argument('--patterns', nargs='+', required=True,
                                   help='Pattern files to compare')
        compare_parser.add_argument('--output', '-o', help='Output comparison file')
        compare_parser.add_argument('--metrics', action='store_true', help='Show metrics comparison')
        
        # Export command
        export_parser = subparsers.add_parser('export', help='Export pattern to various formats')
        export_parser.add_argument('--input', '-i', required=True, help='Input pattern file')
        export_parser.add_argument('--format', choices=['png', 'jpg', 'pdf', 'svg', 'eps'],
                                 default='png', help='Export format')
        export_parser.add_argument('--quality', choices=['low', 'medium', 'high'],
                                 default='high', help='Export quality')
        export_parser.add_argument('--output', '-o', help='Output filename')
        
        # Stats command
        stats_parser = subparsers.add_parser('stats', help='Show generation statistics')
        stats_parser.add_argument('--session', action='store_true', help='Show session statistics')
        stats_parser.add_argument('--performance', action='store_true', help='Show performance metrics')
        
        # Interactive command
        interactive_parser = subparsers.add_parser('interactive', help='Start interactive mode')
        interactive_parser.add_argument('--style', choices=['classic', 'modern', 'minimal', 'colorful', 'artistic'],
                                      default='modern', help='Visualization style')
        
        return parser
    
    def _handle_generate(self, args):
        """Handle generate command"""
        print("Generating Kolam pattern...")
        
        # Parse arguments
        symmetry_type = SymmetryType(args.symmetry)
        complexity_level = ComplexityLevel(args.complexity)
        
        # Create parameters
        params = GenerationParameters(
            grid_size=tuple(args.grid_size),
            symmetry_type=symmetry_type,
            complexity_level=complexity_level,
            density=args.density,
            seed=args.seed
        )
        
        # Generate pattern
        result = self.generator.generate_pattern(params)
        self.session_data['patterns_generated'] += 1
        
        # Generate variations if requested
        if args.variations > 0:
            print(f"Generating {args.variations} variations...")
            variations = self.generator.generate_variations(
                result.pattern, 
                num_variations=args.variations
            )
            result.variations = variations
        
        # Save pattern
        if args.output:
            filename = args.output
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"kolam_{args.symmetry}_{timestamp}.json"
        
        success = self.generator.save_pattern(result, filename)
        if success:
            print(f"Pattern saved to: {filename}")
        else:
            print("Error saving pattern")
        
        # Show visualization if requested
        if args.show:
            print("Displaying visualization...")
            fig = self.visualizer.visualize_generation_result(result, show_variations=args.variations > 0)
            plt.show()
        
        # Print results
        print(f"\nGeneration Results:")
        print(f"  Complexity Score: {result.complexity_score:.3f}")
        print(f"  Symmetry Score: {result.symmetry_score:.3f}")
        print(f"  Quality Score: {result.quality_score:.3f}")
        print(f"  Generation Time: {result.generation_time:.3f} seconds")
        if result.variations:
            print(f"  Variations Generated: {len(result.variations)}")
    
    def _handle_visualize(self, args):
        """Handle visualize command"""
        print(f"Visualizing pattern from: {args.input}")
        
        # Load pattern
        result = self.generator.load_pattern(args.input)
        if result is None:
            print("Error loading pattern")
            return
        
        # Set visualization style
        style = VisualizationStyle(args.style)
        self.visualizer.set_style(style)
        
        # Create visualization
        fig = self.visualizer.visualize_generation_result(result)
        
        # Save if output specified
        if args.output:
            format_type = ExportFormat.PNG  # Default
            if args.output.endswith('.jpg'):
                format_type = ExportFormat.JPG
            elif args.output.endswith('.pdf'):
                format_type = ExportFormat.PDF
            elif args.output.endswith('.svg'):
                format_type = ExportFormat.SVG
            
            success = self.visualizer.export_visualization(fig, args.output, format_type)
            if success:
                print(f"Visualization saved to: {args.output}")
            else:
                print("Error saving visualization")
        else:
            # Show visualization
            plt.show()
    
    def _handle_batch(self, args):
        """Handle batch command"""
        print(f"Generating {args.count} patterns...")
        
        # Create output directory
        os.makedirs(args.output_dir, exist_ok=True)
        
        # Generate patterns
        results = []
        for i in range(args.count):
            print(f"Generating pattern {i+1}/{args.count}...")
            
            params = GenerationParameters(
                grid_size=(8, 8),
                symmetry_type=SymmetryType(args.symmetry),
                complexity_level=ComplexityLevel(args.complexity),
                density=0.5
            )
            
            result = self.generator.generate_pattern(params)
            results.append(result)
            
            # Save pattern
            pattern_filename = os.path.join(args.output_dir, f"pattern_{i+1:03d}.json")
            self.generator.save_pattern(result, pattern_filename)
            
            # Save visualization
            fig = self.visualizer.visualize_generation_result(result)
            viz_filename = os.path.join(args.output_dir, f"pattern_{i+1:03d}.{args.format}")
            format_type = ExportFormat(args.format.upper())
            self.visualizer.export_visualization(fig, viz_filename, format_type)
            plt.close(fig)
        
        print(f"Batch generation completed. Results saved to: {args.output_dir}")
        
        # Print summary
        avg_quality = sum(r.quality_score for r in results) / len(results)
        avg_time = sum(r.generation_time for r in results) / len(results)
        print(f"Average Quality Score: {avg_quality:.3f}")
        print(f"Average Generation Time: {avg_time:.3f} seconds")
    
    def _handle_compare(self, args):
        """Handle compare command"""
        print(f"Comparing {len(args.patterns)} patterns...")
        
        # Load patterns
        results = []
        for pattern_file in args.patterns:
            result = self.generator.load_pattern(pattern_file)
            if result is not None:
                results.append(result)
            else:
                print(f"Warning: Could not load {pattern_file}")
        
        if len(results) < 2:
            print("Error: Need at least 2 patterns to compare")
            return
        
        # Create comparison plot
        fig = self.visualizer.create_comparison_plot(results, "Pattern Comparison")
        
        # Save or show
        if args.output:
            self.visualizer.export_visualization(fig, args.output, ExportFormat.PNG)
            print(f"Comparison saved to: {args.output}")
        else:
            plt.show()
        
        # Show metrics if requested
        if args.metrics:
            print("\nPattern Metrics:")
            for i, result in enumerate(results):
                print(f"  Pattern {i+1}:")
                print(f"    Quality: {result.quality_score:.3f}")
                print(f"    Complexity: {result.complexity_score:.3f}")
                print(f"    Symmetry: {result.symmetry_score:.3f}")
                print(f"    Generation Time: {result.generation_time:.3f}s")
    
    def _handle_export(self, args):
        """Handle export command"""
        print(f"Exporting pattern: {args.input}")
        
        # Load pattern
        result = self.generator.load_pattern(args.input)
        if result is None:
            print("Error loading pattern")
            return
        
        # Create visualization
        fig = self.visualizer.visualize_generation_result(result)
        
        # Determine output filename
        if args.output:
            filename = args.output
        else:
            base_name = os.path.splitext(args.input)[0]
            filename = f"{base_name}.{args.format}"
        
        # Export
        format_type = ExportFormat(args.format.upper())
        success = self.visualizer.export_visualization(fig, filename, format_type)
        
        if success:
            print(f"Pattern exported to: {filename}")
        else:
            print("Error exporting pattern")
        
        plt.close(fig)
    
    def _handle_stats(self, args):
        """Handle stats command"""
        print("Kolam Generation Statistics")
        print("=" * 40)
        
        # Session stats
        if args.session:
            session_time = time.time() - self.session_data['session_start']
            print(f"Session Duration: {session_time:.1f} seconds")
            print(f"Patterns Generated: {self.session_data['patterns_generated']}")
        
        # Performance stats
        if args.performance:
            stats = self.generator.get_performance_stats()
            print(f"Total Generated: {stats['total_generated']}")
            print(f"Average Generation Time: {stats['average_generation_time']:.3f} seconds")
            print(f"Best Complexity Score: {stats['best_complexity_score']:.3f}")
            print(f"Best Symmetry Score: {stats['best_symmetry_score']:.3f}")
        
        # Generation history
        history = self.generator.get_generation_history()
        if history:
            print(f"\nGeneration History: {len(history)} patterns")
            avg_quality = sum(r.quality_score for r in history) / len(history)
            print(f"Average Quality Score: {avg_quality:.3f}")
        
        # Best patterns
        best_patterns = self.generator.get_best_patterns()
        if best_patterns:
            print(f"\nBest Patterns: {len(best_patterns)}")
            for i, result in enumerate(best_patterns[:3]):
                print(f"  {i+1}. Quality: {result.quality_score:.3f}, "
                      f"Complexity: {result.complexity_score:.3f}")
    
    def _handle_interactive(self, args):
        """Handle interactive command"""
        print("Starting interactive mode...")
        print("Use Ctrl+C to exit")
        
        # Set visualization style
        style = VisualizationStyle(args.style)
        self.visualizer.set_style(style)
        
        try:
            # Create interactive plot
            fig = self.visualizer.create_interactive_plot(self.generator)
            plt.show()
        except KeyboardInterrupt:
            print("\nInteractive mode exited")
        except Exception as e:
            print(f"Error in interactive mode: {e}")


def main():
    """Main function for CLI"""
    cli = KolamCLI()
    cli.run()


if __name__ == "__main__":
    main()


