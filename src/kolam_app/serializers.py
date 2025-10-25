"""
Serializers for Kolam Design Generation web application.

This module provides serializers for converting model instances
to JSON format for API responses.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    KolamPattern, PatternVariation, GenerationHistory,
    UserPreferences, PatternCollection, CollectionPattern
)


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class KolamPatternSerializer(serializers.ModelSerializer):
    """Serializer for KolamPattern model"""
    
    user = UserSerializer(read_only=True)
    grid_size = serializers.SerializerMethodField()
    dots_count = serializers.SerializerMethodField()
    actual_density = serializers.SerializerMethodField()
    
    class Meta:
        model = KolamPattern
        fields = [
            'id', 'name', 'description', 'grid_size_x', 'grid_size_y',
            'symmetry_type', 'complexity_level', 'density', 'pattern_data',
            'dots', 'complexity_score', 'symmetry_score', 'quality_score',
            'generation_time', 'seed', 'generation_parameters', 'metadata',
            'user', 'created_at', 'updated_at', 'is_public', 'is_featured',
            'grid_size', 'dots_count', 'actual_density'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'complexity_score',
            'symmetry_score', 'quality_score', 'generation_time'
        ]
    
    def get_grid_size(self, obj):
        """Return grid size as tuple"""
        return obj.get_grid_size()
    
    def get_dots_count(self, obj):
        """Return number of active dots"""
        return obj.get_dots_count()
    
    def get_actual_density(self, obj):
        """Return actual density of the pattern"""
        return obj.get_density_actual()
    
    def create(self, validated_data):
        """Create pattern with user assignment"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        return super().create(validated_data)


class PatternVariationSerializer(serializers.ModelSerializer):
    """Serializer for PatternVariation model"""
    
    parent_pattern = KolamPatternSerializer(read_only=True)
    parent_pattern_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = PatternVariation
        fields = [
            'id', 'parent_pattern', 'parent_pattern_id', 'variation_type',
            'variation_strength', 'pattern_data', 'dots', 'complexity_score',
            'symmetry_score', 'quality_score', 'created_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'complexity_score', 'symmetry_score', 'quality_score'
        ]
    
    def create(self, validated_data):
        """Create variation with parent pattern"""
        parent_pattern_id = validated_data.pop('parent_pattern_id')
        parent_pattern = KolamPattern.objects.get(id=parent_pattern_id)
        validated_data['parent_pattern'] = parent_pattern
        return super().create(validated_data)


class GenerationHistorySerializer(serializers.ModelSerializer):
    """Serializer for GenerationHistory model"""
    
    user = UserSerializer(read_only=True)
    pattern = KolamPatternSerializer(read_only=True)
    
    class Meta:
        model = GenerationHistory
        fields = [
            'id', 'user', 'session_id', 'grid_size_x', 'grid_size_y',
            'symmetry_type', 'complexity_level', 'density', 'seed',
            'generation_time', 'complexity_score', 'symmetry_score',
            'quality_score', 'pattern', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Serializer for UserPreferences model"""
    
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserPreferences
        fields = [
            'id', 'user', 'default_grid_size_x', 'default_grid_size_y',
            'default_symmetry_type', 'default_complexity_level', 'default_density',
            'preferred_visualization_style', 'show_grid', 'show_metadata',
            'auto_save_patterns', 'email_notifications', 'pattern_updates',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class PatternCollectionSerializer(serializers.ModelSerializer):
    """Serializer for PatternCollection model"""
    
    user = UserSerializer(read_only=True)
    patterns_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PatternCollection
        fields = [
            'id', 'name', 'description', 'user', 'is_public', 'is_featured',
            'created_at', 'updated_at', 'patterns_count'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def get_patterns_count(self, obj):
        """Return number of patterns in collection"""
        return obj.get_patterns_count()
    
    def create(self, validated_data):
        """Create collection with user assignment"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        return super().create(validated_data)


class CollectionPatternSerializer(serializers.ModelSerializer):
    """Serializer for CollectionPattern model"""
    
    collection = PatternCollectionSerializer(read_only=True)
    pattern = KolamPatternSerializer(read_only=True)
    collection_id = serializers.IntegerField(write_only=True)
    pattern_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = CollectionPattern
        fields = [
            'id', 'collection', 'pattern', 'collection_id', 'pattern_id',
            'order', 'added_at'
        ]
        read_only_fields = ['id', 'added_at']
    
    def create(self, validated_data):
        """Create collection pattern with references"""
        collection_id = validated_data.pop('collection_id')
        pattern_id = validated_data.pop('pattern_id')
        
        collection = PatternCollection.objects.get(id=collection_id)
        pattern = KolamPattern.objects.get(id=pattern_id)
        
        validated_data['collection'] = collection
        validated_data['pattern'] = pattern
        
        return super().create(validated_data)


class PatternGenerationSerializer(serializers.Serializer):
    """Serializer for pattern generation requests"""
    
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    grid_size = serializers.ListField(
        child=serializers.IntegerField(min_value=4, max_value=20),
        min_length=2, max_length=2
    )
    symmetry_type = serializers.ChoiceField(
        choices=[('radial', 'Radial'), ('bilateral', 'Bilateral'),
                 ('rotational', 'Rotational'), ('none', 'None')]
    )
    complexity_level = serializers.ChoiceField(
        choices=[('basic', 'Basic'), ('intermediate', 'Intermediate'),
                 ('advanced', 'Advanced'), ('expert', 'Expert')]
    )
    density = serializers.FloatField(min_value=0.0, max_value=1.0)
    seed = serializers.IntegerField(required=False, allow_null=True)
    is_public = serializers.BooleanField(default=False)
    
    def validate_grid_size(self, value):
        """Validate grid size"""
        if len(value) != 2:
            raise serializers.ValidationError("Grid size must have exactly 2 elements")
        if value[0] < 4 or value[0] > 20 or value[1] < 4 or value[1] > 20:
            raise serializers.ValidationError("Grid size must be between 4 and 20")
        return value


class PatternVariationRequestSerializer(serializers.Serializer):
    """Serializer for pattern variation requests"""
    
    num_variations = serializers.IntegerField(min_value=1, max_value=10, default=3)
    variation_strength = serializers.FloatField(min_value=0.0, max_value=1.0, default=0.3)
    variation_type = serializers.ChoiceField(
        choices=[('mutation', 'Mutation'), ('rotation', 'Rotation'),
                 ('scaling', 'Scaling'), ('symmetry_change', 'Symmetry Change')],
        required=False
    )


class PatternExportSerializer(serializers.Serializer):
    """Serializer for pattern export requests"""
    
    format = serializers.ChoiceField(
        choices=[('png', 'PNG'), ('jpg', 'JPG'), ('pdf', 'PDF'),
                 ('svg', 'SVG'), ('eps', 'EPS')],
        default='png'
    )
    quality = serializers.ChoiceField(
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        default='high'
    )
    style = serializers.ChoiceField(
        choices=[('classic', 'Classic'), ('modern', 'Modern'),
                 ('minimal', 'Minimal'), ('colorful', 'Colorful'),
                 ('artistic', 'Artistic')],
        default='modern'
    )
    size = serializers.ListField(
        child=serializers.IntegerField(min_value=4, max_value=20),
        min_length=2, max_length=2, required=False
    )


class CollectionCreateSerializer(serializers.Serializer):
    """Serializer for collection creation requests"""
    
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    is_public = serializers.BooleanField(default=False)
    is_featured = serializers.BooleanField(default=False)


class CollectionPatternAddSerializer(serializers.Serializer):
    """Serializer for adding patterns to collections"""
    
    collection_id = serializers.IntegerField()
    pattern_id = serializers.IntegerField()
    order = serializers.IntegerField(default=0)


class UserPreferencesUpdateSerializer(serializers.Serializer):
    """Serializer for updating user preferences"""
    
    default_grid_size_x = serializers.IntegerField(min_value=4, max_value=20, required=False)
    default_grid_size_y = serializers.IntegerField(min_value=4, max_value=20, required=False)
    default_symmetry_type = serializers.ChoiceField(
        choices=[('radial', 'Radial'), ('bilateral', 'Bilateral'),
                 ('rotational', 'Rotational'), ('none', 'None')],
        required=False
    )
    default_complexity_level = serializers.ChoiceField(
        choices=[('basic', 'Basic'), ('intermediate', 'Intermediate'),
                 ('advanced', 'Advanced'), ('expert', 'Expert')],
        required=False
    )
    default_density = serializers.FloatField(min_value=0.0, max_value=1.0, required=False)
    preferred_visualization_style = serializers.ChoiceField(
        choices=[('classic', 'Classic'), ('modern', 'Modern'),
                 ('minimal', 'Minimal'), ('colorful', 'Colorful'),
                 ('artistic', 'Artistic')],
        required=False
    )
    show_grid = serializers.BooleanField(required=False)
    show_metadata = serializers.BooleanField(required=False)
    auto_save_patterns = serializers.BooleanField(required=False)
    email_notifications = serializers.BooleanField(required=False)
    pattern_updates = serializers.BooleanField(required=False)


