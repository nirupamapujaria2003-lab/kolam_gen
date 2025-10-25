"""
API views for Kolam Design Generation web application.

This module provides REST API endpoints for pattern generation,
visualization, and management.
"""

import json
import time
import logging
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.conf import settings
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.serializers import AuthTokenSerializer
from django.contrib.auth import authenticate
from django.utils import timezone
import numpy as np

# Import Phase 3 components
from kolam_generator import KolamGenerator, GenerationParameters
from kolam_visualizer import KolamVisualizer, VisualizationConfig, VisualizationStyle, ExportFormat
from kolam_algorithm import SymmetryType, ComplexityLevel

# Import models
from .models import (
    KolamPattern, PatternVariation, GenerationHistory,
    UserPreferences, PatternCollection, CollectionPattern
)
from .serializers import (
    KolamPatternSerializer, PatternVariationSerializer,
    GenerationHistorySerializer, UserPreferencesSerializer,
    PatternCollectionSerializer, CollectionPatternSerializer
)

# Set up logging
logger = logging.getLogger('kolam_app')

# Initialize generators
kolam_generator = KolamGenerator()
kolam_visualizer = KolamVisualizer()


class KolamPatternViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Kolam patterns with CRUD operations.
    """
    queryset = KolamPattern.objects.all()
    serializer_class = KolamPatternSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Filter patterns based on user and visibility"""
        queryset = KolamPattern.objects.all()
        
        # Filter by user if authenticated
        if self.request.user.is_authenticated:
            queryset = queryset.filter(
                Q(user=self.request.user) | Q(is_public=True)
            )
        else:
            queryset = queryset.filter(is_public=True)
        
        # Filter by symmetry type
        symmetry = self.request.query_params.get('symmetry', None)
        if symmetry:
            queryset = queryset.filter(symmetry_type=symmetry)
        
        # Filter by complexity level
        complexity = self.request.query_params.get('complexity', None)
        if complexity:
            queryset = queryset.filter(complexity_level=complexity)
        
        # Filter by quality score
        min_quality = self.request.query_params.get('min_quality', None)
        if min_quality:
            queryset = queryset.filter(quality_score__gte=float(min_quality))
        
        # Search by name or description
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        """Set user when creating pattern"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def generate_variations(self, request, pk=None):
        """Generate variations of a pattern"""
        pattern = self.get_object()
        
        try:
            # Get variation parameters
            num_variations = int(request.data.get('num_variations', 3))
            variation_strength = float(request.data.get('variation_strength', 0.3))
            
            # Generate variations using Phase 3 generator
            variations = kolam_generator.generate_variations(
                pattern, num_variations, variation_strength
            )
            
            # Save variations to database
            saved_variations = []
            for variation in variations:
                variation_obj = PatternVariation.objects.create(
                    parent_pattern=pattern,
                    variation_type='mutation',  # Default type
                    variation_strength=variation_strength,
                    pattern_data=variation.pattern_data.tolist(),
                    dots=variation.dots,
                    complexity_score=0.0,  # Will be calculated
                    symmetry_score=0.0,    # Will be calculated
                    quality_score=0.0      # Will be calculated
                )
                saved_variations.append(variation_obj)
            
            # Serialize and return
            serializer = PatternVariationSerializer(saved_variations, many=True)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Error generating variations: {e}")
            return Response(
                {'error': 'Failed to generate variations'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def export(self, request, pk=None):
        """Export pattern to various formats"""
        pattern = self.get_object()
        
        try:
            # Get export parameters
            format_type = request.data.get('format', 'png')
            quality = request.data.get('quality', 'high')
            style = request.data.get('style', 'modern')
            
            # Create visualization
            config = VisualizationConfig(
                style=VisualizationStyle(style),
                figure_size=(10, 10),
                dpi=300 if quality == 'high' else 150
            )
            visualizer = KolamVisualizer(config)
            
            # Generate pattern for visualization
            pattern_data = np.array(pattern.pattern_data)
            from kolam_algorithm import KolamPattern as AlgorithmPattern
            
            algo_pattern = AlgorithmPattern(
                grid_size=pattern.get_grid_size(),
                dots=pattern.dots,
                symmetry_type=SymmetryType(pattern.symmetry_type),
                complexity_level=ComplexityLevel(pattern.complexity_level),
                pattern_data=pattern_data,
                metadata=pattern.metadata
            )
            
            # Create visualization
            fig = visualizer.visualize_pattern(algo_pattern)
            
            # Export to file
            filename = f"kolam_pattern_{pattern.id}.{format_type}"
            filepath = settings.MEDIA_ROOT / filename
            
            success = visualizer.export_visualization(
                fig, str(filepath), ExportFormat(format_type.upper())
            )
            
            if success:
                return Response({
                    'success': True,
                    'filename': filename,
                    'url': f"{settings.MEDIA_URL}{filename}"
                })
            else:
                return Response(
                    {'error': 'Failed to export pattern'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
                
        except Exception as e:
            logger.error(f"Error exporting pattern: {e}")
            return Response(
                {'error': 'Failed to export pattern'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def generate_pattern(request):
    """
    Generate a new Kolam pattern using the Phase 3 generator.
    """
    try:
        # Get generation parameters
        data = request.data
        
        # Validate parameters
        grid_size = data.get('grid_size', [8, 8])
        if len(grid_size) != 2:
            return Response(
                {'error': 'Grid size must be [width, height]'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        symmetry_type = data.get('symmetry_type', 'radial')
        complexity_level = data.get('complexity_level', 'intermediate')
        density = float(data.get('density', 0.5))
        seed = data.get('seed', None)
        
        # Validate symmetry type
        if symmetry_type not in settings.KOLAM_SETTINGS['ALLOWED_SYMMETRY_TYPES']:
            return Response(
                {'error': f'Invalid symmetry type: {symmetry_type}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate complexity level
        if complexity_level not in settings.KOLAM_SETTINGS['ALLOWED_COMPLEXITY_LEVELS']:
            return Response(
                {'error': f'Invalid complexity level: {complexity_level}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate density
        if not 0.0 <= density <= 1.0:
            return Response(
                {'error': 'Density must be between 0.0 and 1.0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create generation parameters
        params = GenerationParameters(
            grid_size=tuple(grid_size),
            symmetry_type=SymmetryType(symmetry_type),
            complexity_level=ComplexityLevel(complexity_level),
            density=density,
            seed=seed
        )
        
        # Generate pattern
        start_time = time.time()
        result = kolam_generator.generate_pattern(params)
        generation_time = time.time() - start_time
        
        # Save pattern to database
        pattern = KolamPattern.objects.create(
            name=data.get('name', ''),
            description=data.get('description', ''),
            grid_size_x=grid_size[0],
            grid_size_y=grid_size[1],
            symmetry_type=symmetry_type,
            complexity_level=complexity_level,
            density=density,
            pattern_data=result.pattern.pattern_data.tolist(),
            dots=result.pattern.dots,
            complexity_score=result.complexity_score,
            symmetry_score=result.symmetry_score,
            quality_score=result.quality_score,
            generation_time=generation_time,
            seed=seed,
            generation_parameters=params.__dict__,
            metadata=result.metadata,
            user=request.user if request.user.is_authenticated else None,
            is_public=data.get('is_public', False)
        )
        
        # Save generation history
        GenerationHistory.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_id=request.session.session_key,
            grid_size_x=grid_size[0],
            grid_size_y=grid_size[1],
            symmetry_type=symmetry_type,
            complexity_level=complexity_level,
            density=density,
            seed=seed,
            generation_time=generation_time,
            complexity_score=result.complexity_score,
            symmetry_score=result.symmetry_score,
            quality_score=result.quality_score,
            pattern=pattern
        )
        
        # Serialize and return
        serializer = KolamPatternSerializer(pattern)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error generating pattern: {e}")
        return Response(
            {'error': 'Failed to generate pattern'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_pattern_statistics(request):
    """
    Get statistics about patterns in the system.
    """
    try:
        # Get basic counts
        total_patterns = KolamPattern.objects.count()
        public_patterns = KolamPattern.objects.filter(is_public=True).count()
        featured_patterns = KolamPattern.objects.filter(is_featured=True).count()
        
        # Get user patterns if authenticated
        user_patterns = 0
        if request.user.is_authenticated:
            user_patterns = KolamPattern.objects.filter(user=request.user).count()
        
        # Get symmetry type distribution
        symmetry_distribution = KolamPattern.objects.values('symmetry_type').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Get complexity level distribution
        complexity_distribution = KolamPattern.objects.values('complexity_level').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Get average scores
        avg_scores = KolamPattern.objects.aggregate(
            avg_complexity=Avg('complexity_score'),
            avg_symmetry=Avg('symmetry_score'),
            avg_quality=Avg('quality_score'),
            avg_generation_time=Avg('generation_time')
        )
        
        # Get recent patterns
        recent_patterns = KolamPattern.objects.filter(
            is_public=True
        ).order_by('-created_at')[:10]
        
        return Response({
            'total_patterns': total_patterns,
            'public_patterns': public_patterns,
            'featured_patterns': featured_patterns,
            'user_patterns': user_patterns,
            'symmetry_distribution': list(symmetry_distribution),
            'complexity_distribution': list(complexity_distribution),
            'average_scores': avg_scores,
            'recent_patterns': KolamPatternSerializer(recent_patterns, many=True).data
        })
        
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return Response(
            {'error': 'Failed to get statistics'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_collection(request):
    """
    Create a new pattern collection.
    """
    try:
        data = request.data
        
        collection = PatternCollection.objects.create(
            name=data.get('name', ''),
            description=data.get('description', ''),
            user=request.user,
            is_public=data.get('is_public', False)
        )
        
        serializer = PatternCollectionSerializer(collection)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating collection: {e}")
        return Response(
            {'error': 'Failed to create collection'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_pattern_to_collection(request):
    """
    Add a pattern to a collection.
    """
    try:
        data = request.data
        collection_id = data.get('collection_id')
        pattern_id = data.get('pattern_id')
        
        collection = get_object_or_404(PatternCollection, id=collection_id, user=request.user)
        pattern = get_object_or_404(KolamPattern, id=pattern_id, user=request.user)
        
        # Check if pattern is already in collection
        if CollectionPattern.objects.filter(collection=collection, pattern=pattern).exists():
            return Response(
                {'error': 'Pattern already in collection'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Add pattern to collection
        CollectionPattern.objects.create(
            collection=collection,
            pattern=pattern,
            order=data.get('order', 0)
        )
        
        return Response({'success': True})
        
    except Exception as e:
        logger.error(f"Error adding pattern to collection: {e}")
        return Response(
            {'error': 'Failed to add pattern to collection'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_user_preferences(request):
    """
    Get user preferences and settings.
    """
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
    
    try:
        preferences, created = UserPreferences.objects.get_or_create(user=request.user)
        serializer = UserPreferencesSerializer(preferences)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error getting user preferences: {e}")
        return Response(
            {'error': 'Failed to get user preferences'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_user_preferences(request):
    """
    Update user preferences and settings.
    """
    try:
        preferences, created = UserPreferences.objects.get_or_create(user=request.user)
        
        # Update preferences
        data = request.data
        for field in ['default_grid_size_x', 'default_grid_size_y', 'default_symmetry_type',
                     'default_complexity_level', 'default_density', 'preferred_visualization_style',
                     'show_grid', 'show_metadata', 'auto_save_patterns', 'email_notifications',
                     'pattern_updates']:
            if field in data:
                setattr(preferences, field, data[field])
        
        preferences.save()
        
        serializer = UserPreferencesSerializer(preferences)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error updating user preferences: {e}")
        return Response(
            {'error': 'Failed to update user preferences'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Template views for frontend
def index(request):
    """Home page"""
    return render(request, 'index.html')


def generator(request):
    """Pattern generator page"""
    return render(request, 'generator.html')


def gallery(request):
    """Pattern gallery page"""
    return render(request, 'gallery.html')


def about(request):
    """About page"""
    return render(request, 'about.html')


