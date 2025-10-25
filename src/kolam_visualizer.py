"""
Kolam Visualizer - Phase 3

This module provides comprehensive visualization capabilities for Kolam patterns
including static plots, interactive displays, and export functionality.

Author: Kolam Design Generation Team
Institution: M.G.M.'s College of Engineering, Nanded
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button, RadioButtons
import seaborn as sns
from typing import List, Tuple, Dict, Optional, Union
from enum import Enum
from dataclasses import dataclass
import time
import os
from datetime import datetime

# Import Phase 2 components
from kolam_algorithm import KolamPattern, SymmetryType, ComplexityLevel
from kolam_generator import GenerationResult, KolamGenerator


class VisualizationStyle(Enum):
    """Different visualization styles"""
    CLASSIC = "classic"
    MODERN = "modern"
    MINIMAL = "minimal"
    COLORFUL = "colorful"
    ARTISTIC = "artistic"


class ExportFormat(Enum):
    """Export formats for visualizations"""
    PNG = "png"
    JPG = "jpg"
    PDF = "pdf"
    SVG = "svg"
    EPS = "eps"


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    style: VisualizationStyle = VisualizationStyle.CLASSIC
    figure_size: Tuple[int, int] = (10, 10)
    dpi: int = 300
    background_color: str = "white"
    grid_color: str = "lightgray"
    pattern_color: str = "black"
    highlight_color: str = "red"
    line_width: float = 2.0
    point_size: float = 50.0
    show_grid: bool = True
    show_axes: bool = False
    show_title: bool = True
    show_metadata: bool = True
    animation_speed: float = 1.0
    export_quality: str = "high"


class KolamVisualizer:
    """
    Advanced Kolam pattern visualizer
    
    Provides comprehensive visualization capabilities including static plots,
    interactive displays, animations, and export functionality.
    """
    
    def __init__(self, config: VisualizationConfig = None):
        """Initialize the visualizer"""
        self.config = config or VisualizationConfig()
        self.setup_matplotlib()
        
        # Visualization history
        self.visualization_history = []
        self.current_figure = None
        self.current_axes = None
        
        # Animation support
        self.animation = None
        self.animation_data = []
    
    def setup_matplotlib(self):
        """Setup matplotlib with custom styling"""
        # Set style based on configuration
        if self.config.style == VisualizationStyle.CLASSIC:
            plt.style.use('default')
        elif self.config.style == VisualizationStyle.MODERN:
            plt.style.use('seaborn-v0_8')
        elif self.config.style == VisualizationStyle.MINIMAL:
            plt.style.use('seaborn-v0_8-whitegrid')
        elif self.config.style == VisualizationStyle.COLORFUL:
            plt.style.use('seaborn-v0_8-colorblind')
        elif self.config.style == VisualizationStyle.ARTISTIC:
            plt.style.use('seaborn-v0_8-pastel')
        
        # Set default parameters
        plt.rcParams['figure.facecolor'] = self.config.background_color
        plt.rcParams['axes.facecolor'] = self.config.background_color
        plt.rcParams['savefig.facecolor'] = self.config.background_color
        plt.rcParams['savefig.dpi'] = self.config.dpi
    
    def visualize_pattern(self, pattern: KolamPattern, 
                         title: str = None,
                         show_connections: bool = True,
                         show_symmetry: bool = True) -> plt.Figure:
        """
        Visualize a single Kolam pattern
        
        Args:
            pattern: Kolam pattern to visualize
            title: Custom title for the plot
            show_connections: Whether to show connections between points
            show_symmetry: Whether to highlight symmetry axes
            
        Returns:
            matplotlib Figure object
        """
        # Create figure
        fig, ax = plt.subplots(figsize=self.config.figure_size)
        self.current_figure = fig
        self.current_axes = ax
        
        # Set up the plot
        self._setup_plot(ax, pattern)
        
        # Draw the pattern
        self._draw_pattern(ax, pattern, show_connections)
        
        # Add symmetry highlights if requested
        if show_symmetry:
            self._highlight_symmetry(ax, pattern)
        
        # Add title and metadata
        if title is None:
            title = f"Kolam Pattern - {pattern.symmetry_type.value.title()} Symmetry"
        
        if self.config.show_title:
            ax.set_title(title, fontsize=16, fontweight='bold')
        
        if self.config.show_metadata:
            self._add_metadata_text(ax, pattern)
        
        # Finalize plot
        self._finalize_plot(ax)
        
        # Add to history
        self.visualization_history.append({
            'timestamp': time.time(),
            'pattern': pattern,
            'title': title,
            'config': self.config
        })
        
        return fig
    
    def _setup_plot(self, ax, pattern: KolamPattern):
        """Setup the plot axes and grid"""
        rows, cols = pattern.pattern_data.shape
        
        # Set limits
        ax.set_xlim(-0.5, cols - 0.5)
        ax.set_ylim(-0.5, rows - 0.5)
        
        # Set aspect ratio
        ax.set_aspect('equal')
        
        # Add grid if requested
        if self.config.show_grid:
            ax.grid(True, color=self.config.grid_color, alpha=0.3, linewidth=0.5)
            ax.set_xticks(range(cols))
            ax.set_yticks(range(rows))
        else:
            ax.set_xticks([])
            ax.set_yticks([])
        
        # Hide axes if requested
        if not self.config.show_axes:
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['bottom'].set_visible(False)
            ax.spines['left'].set_visible(False)
    
    def _draw_pattern(self, ax, pattern: KolamPattern, show_connections: bool):
        """Draw the Kolam pattern"""
        pattern_data = pattern.pattern_data
        
        # Draw points
        active_points = np.argwhere(pattern_data)
        
        if len(active_points) > 0:
            # Convert to (x, y) coordinates
            x_coords = active_points[:, 1]
            y_coords = active_points[:, 0]
            
            # Draw points
            ax.scatter(x_coords, y_coords, 
                      s=self.config.point_size, 
                      c=self.config.pattern_color,
                      marker='o', 
                      edgecolors='black',
                      linewidth=1,
                      zorder=3)
            
            # Draw connections if requested
            if show_connections:
                self._draw_connections(ax, active_points)
    
    def _draw_connections(self, ax, active_points: np.ndarray):
        """Draw connections between points"""
        if len(active_points) < 2:
            return
        
        # Simple connection strategy: connect nearby points
        for i, point1 in enumerate(active_points):
            for j, point2 in enumerate(active_points[i+1:], i+1):
                # Calculate distance
                distance = np.sqrt(np.sum((point1 - point2)**2))
                
                # Connect if distance is reasonable
                if distance <= np.sqrt(2) + 0.1:  # Adjacent or diagonal
                    x1, y1 = point1[1], point1[0]
                    x2, y2 = point2[1], point2[0]
                    
                    ax.plot([x1, x2], [y1, y2], 
                           color=self.config.pattern_color,
                           linewidth=self.config.line_width,
                           alpha=0.7,
                           zorder=2)
    
    def _highlight_symmetry(self, ax, pattern: KolamPattern):
        """Highlight symmetry axes"""
        # This is a simplified version - in practice, you'd use the symmetry detector
        rows, cols = pattern.pattern_data.shape
        
        # Draw center lines
        center_x, center_y = cols // 2, rows // 2
        
        # Vertical center line
        ax.axvline(x=center_x - 0.5, color=self.config.highlight_color, 
                  linestyle='--', alpha=0.5, linewidth=2)
        
        # Horizontal center line
        ax.axhline(y=center_y - 0.5, color=self.config.highlight_color, 
                  linestyle='--', alpha=0.5, linewidth=2)
    
    def _add_metadata_text(self, ax, pattern: KolamPattern):
        """Add metadata text to the plot"""
        metadata_text = f"""
        Symmetry: {pattern.symmetry_type.value.title()}
        Complexity: {pattern.complexity_level.value.title()}
        Grid Size: {pattern.grid_size[0]}x{pattern.grid_size[1]}
        Active Points: {np.sum(pattern.pattern_data)}
        """
        
        ax.text(0.02, 0.98, metadata_text, 
               transform=ax.transAxes, 
               fontsize=10,
               verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    def _finalize_plot(self, ax):
        """Finalize the plot"""
        # Set background color
        ax.set_facecolor(self.config.background_color)
        
        # Adjust layout
        plt.tight_layout()
    
    def visualize_generation_result(self, result: GenerationResult,
                                  show_variations: bool = False) -> plt.Figure:
        """
        Visualize a generation result with metrics
        
        Args:
            result: Generation result to visualize
            show_variations: Whether to show pattern variations
            
        Returns:
            matplotlib Figure object
        """
        # Create subplot layout
        if show_variations and result.variations:
            fig, axes = plt.subplots(2, 3, figsize=(15, 10))
            axes = axes.flatten()
        else:
            fig, ax = plt.subplots(figsize=self.config.figure_size)
            axes = [ax]
        
        # Main pattern
        self._draw_pattern(axes[0], result.pattern, show_connections=True)
        axes[0].set_title(f"Main Pattern\nQuality: {result.quality_score:.3f}")
        
        # Add variations if requested
        if show_variations and result.variations:
            for i, variation in enumerate(result.variations[:5]):  # Show max 5 variations
                if i + 1 < len(axes):
                    self._draw_pattern(axes[i + 1], variation, show_connections=True)
                    axes[i + 1].set_title(f"Variation {i + 1}")
        
        # Add metrics text
        metrics_text = f"""
        Generation Time: {result.generation_time:.3f}s
        Complexity Score: {result.complexity_score:.3f}
        Symmetry Score: {result.symmetry_score:.3f}
        Quality Score: {result.quality_score:.3f}
        """
        
        # Add metrics to the main plot
        axes[0].text(0.02, 0.02, metrics_text, 
                    transform=axes[0].transAxes, 
                    fontsize=10,
                    verticalalignment='bottom',
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        # Finalize
        for ax in axes:
            self._finalize_plot(ax)
        
        plt.tight_layout()
        return fig
    
    def create_comparison_plot(self, results: List[GenerationResult],
                             title: str = "Pattern Comparison") -> plt.Figure:
        """
        Create a comparison plot of multiple patterns
        
        Args:
            results: List of generation results
            title: Plot title
            
        Returns:
            matplotlib Figure object
        """
        num_patterns = len(results)
        cols = min(4, num_patterns)
        rows = (num_patterns + cols - 1) // cols
        
        fig, axes = plt.subplots(rows, cols, figsize=(4 * cols, 4 * rows))
        if rows == 1:
            axes = [axes] if cols == 1 else axes
        else:
            axes = axes.flatten()
        
        for i, result in enumerate(results):
            if i < len(axes):
                self._draw_pattern(axes[i], result.pattern, show_connections=True)
                axes[i].set_title(f"Pattern {i + 1}\nQuality: {result.quality_score:.3f}")
                self._finalize_plot(axes[i])
        
        # Hide unused subplots
        for i in range(num_patterns, len(axes)):
            axes[i].set_visible(False)
        
        plt.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        return fig
    
    def create_metrics_plot(self, results: List[GenerationResult]) -> plt.Figure:
        """
        Create a metrics comparison plot
        
        Args:
            results: List of generation results
            
        Returns:
            matplotlib Figure object
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Extract metrics
        complexity_scores = [r.complexity_score for r in results]
        symmetry_scores = [r.symmetry_score for r in results]
        quality_scores = [r.quality_score for r in results]
        generation_times = [r.generation_time for r in results]
        
        # Complexity vs Quality
        axes[0, 0].scatter(complexity_scores, quality_scores, alpha=0.7)
        axes[0, 0].set_xlabel('Complexity Score')
        axes[0, 0].set_ylabel('Quality Score')
        axes[0, 0].set_title('Complexity vs Quality')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Symmetry vs Quality
        axes[0, 1].scatter(symmetry_scores, quality_scores, alpha=0.7)
        axes[0, 1].set_xlabel('Symmetry Score')
        axes[0, 1].set_ylabel('Quality Score')
        axes[0, 1].set_title('Symmetry vs Quality')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Generation Time Distribution
        axes[1, 0].hist(generation_times, bins=10, alpha=0.7, edgecolor='black')
        axes[1, 0].set_xlabel('Generation Time (seconds)')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].set_title('Generation Time Distribution')
        axes[1, 0].grid(True, alpha=0.3)
        
        # Quality Score Distribution
        axes[1, 1].hist(quality_scores, bins=10, alpha=0.7, edgecolor='black')
        axes[1, 1].set_xlabel('Quality Score')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].set_title('Quality Score Distribution')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def create_animation(self, patterns: List[KolamPattern],
                        interval: int = 1000,
                        title: str = "Kolam Pattern Animation") -> FuncAnimation:
        """
        Create an animated visualization of multiple patterns
        
        Args:
            patterns: List of patterns to animate
            interval: Animation interval in milliseconds
            title: Animation title
            
        Returns:
            matplotlib FuncAnimation object
        """
        fig, ax = plt.subplots(figsize=self.config.figure_size)
        
        def animate(frame):
            ax.clear()
            
            if frame < len(patterns):
                pattern = patterns[frame]
                self._draw_pattern(ax, pattern, show_connections=True)
                ax.set_title(f"{title} - Frame {frame + 1}/{len(patterns)}")
                self._finalize_plot(ax)
        
        self.animation = FuncAnimation(fig, animate, frames=len(patterns),
                                     interval=interval, repeat=True)
        
        return self.animation
    
    def export_visualization(self, figure: plt.Figure, 
                           filename: str,
                           format: ExportFormat = ExportFormat.PNG,
                           quality: str = "high") -> bool:
        """
        Export visualization to file
        
        Args:
            figure: matplotlib Figure to export
            filename: Output filename
            format: Export format
            quality: Export quality
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Set export parameters based on quality
            if quality == "high":
                dpi = 300
                bbox_inches = 'tight'
            elif quality == "medium":
                dpi = 150
                bbox_inches = 'tight'
            else:  # low
                dpi = 72
                bbox_inches = None
            
            # Export
            figure.savefig(filename, 
                          format=format.value,
                          dpi=dpi,
                          bbox_inches=bbox_inches,
                          facecolor=self.config.background_color,
                          edgecolor='none')
            
            return True
        except Exception as e:
            print(f"Error exporting visualization: {e}")
            return False
    
    def create_interactive_plot(self, generator: KolamGenerator) -> plt.Figure:
        """
        Create an interactive plot with controls
        
        Args:
            generator: Kolam generator instance
            
        Returns:
            matplotlib Figure object
        """
        fig, ax = plt.subplots(figsize=(12, 8))
        plt.subplots_adjust(bottom=0.25)
        
        # Initial pattern
        initial_params = GenerationParameters()
        result = generator.generate_pattern(initial_params)
        
        # Draw initial pattern
        self._draw_pattern(ax, result.pattern, show_connections=True)
        ax.set_title("Interactive Kolam Generator")
        
        # Add controls
        ax_complexity = plt.axes([0.1, 0.1, 0.3, 0.03])
        ax_symmetry = plt.axes([0.5, 0.1, 0.3, 0.03])
        ax_generate = plt.axes([0.8, 0.1, 0.1, 0.03])
        
        complexity_slider = Slider(ax_complexity, 'Complexity', 0.1, 1.0, 
                                 valinit=0.5, valstep=0.1)
        symmetry_slider = Slider(ax_symmetry, 'Symmetry', 0.1, 1.0, 
                               valinit=0.5, valstep=0.1)
        generate_button = Button(ax_generate, 'Generate')
        
        def update_pattern(val):
            ax.clear()
            
            # Update parameters
            complexity_val = complexity_slider.val
            symmetry_val = symmetry_slider.val
            
            # Map to complexity level
            if complexity_val < 0.3:
                complexity_level = ComplexityLevel.BASIC
            elif complexity_val < 0.7:
                complexity_level = ComplexityLevel.INTERMEDIATE
            else:
                complexity_level = ComplexityLevel.ADVANCED
            
            # Map to symmetry type
            if symmetry_val < 0.3:
                symmetry_type = SymmetryType.NONE
            elif symmetry_val < 0.6:
                symmetry_type = SymmetryType.BILATERAL
            else:
                symmetry_type = SymmetryType.RADIAL
            
            # Generate new pattern
            params = GenerationParameters(
                complexity_level=complexity_level,
                symmetry_type=symmetry_type,
                density=complexity_val
            )
            
            result = generator.generate_pattern(params)
            
            # Draw pattern
            self._draw_pattern(ax, result.pattern, show_connections=True)
            ax.set_title(f"Quality: {result.quality_score:.3f}")
            self._finalize_plot(ax)
            fig.canvas.draw()
        
        def generate_new(event):
            update_pattern(None)
        
        # Connect controls
        complexity_slider.on_changed(update_pattern)
        symmetry_slider.on_changed(update_pattern)
        generate_button.on_clicked(generate_new)
        
        return fig
    
    def get_visualization_history(self) -> List[Dict]:
        """Get visualization history"""
        return self.visualization_history.copy()
    
    def clear_history(self):
        """Clear visualization history"""
        self.visualization_history.clear()
    
    def set_style(self, style: VisualizationStyle):
        """Change visualization style"""
        self.config.style = style
        self.setup_matplotlib()
    
    def update_config(self, **kwargs):
        """Update visualization configuration"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        self.setup_matplotlib()


def main():
    """Main function to demonstrate the visualizer"""
    print("Kolam Visualizer Demo")
    print("=" * 30)
    
    # Initialize visualizer
    config = VisualizationConfig(
        style=VisualizationStyle.MODERN,
        figure_size=(8, 8),
        show_grid=True,
        show_metadata=True
    )
    visualizer = KolamVisualizer(config)
    
    # Initialize generator
    generator = KolamGenerator()
    
    # Generate test patterns
    print("Generating test patterns...")
    results = []
    
    for symmetry in [SymmetryType.RADIAL, SymmetryType.BILATERAL, SymmetryType.ROTATIONAL]:
        params = GenerationParameters(
            grid_size=(6, 6),
            symmetry_type=symmetry,
            complexity_level=ComplexityLevel.INTERMEDIATE
        )
        result = generator.generate_pattern(params)
        results.append(result)
    
    # Visualize patterns
    print("Creating visualizations...")
    
    # Individual pattern
    fig1 = visualizer.visualize_pattern(results[0].pattern, "Radial Symmetry Pattern")
    plt.show()
    
    # Comparison plot
    fig2 = visualizer.create_comparison_plot(results, "Pattern Comparison")
    plt.show()
    
    # Metrics plot
    fig3 = visualizer.create_metrics_plot(results)
    plt.show()
    
    # Export example
    print("Exporting visualization...")
    success = visualizer.export_visualization(fig1, "kolam_pattern.png", ExportFormat.PNG)
    if success:
        print("Visualization exported successfully!")
    
    print("Kolam Visualizer Demo completed!")


if __name__ == "__main__":
    main()
