"""
URL configuration for kolam_app.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'patterns', views.KolamPatternViewSet)

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
    
    # Pattern generation
    path('generate/', views.generate_pattern, name='generate_pattern'),
    
    # Statistics
    path('statistics/', views.get_pattern_statistics, name='pattern_statistics'),
    
    # Collections
    path('collections/create/', views.create_collection, name='create_collection'),
    path('collections/add-pattern/', views.add_pattern_to_collection, name='add_pattern_to_collection'),
    
    # User preferences
    path('preferences/', views.get_user_preferences, name='get_user_preferences'),
    path('preferences/update/', views.update_user_preferences, name='update_user_preferences'),
    
    # Authentication
    path('auth/', include('rest_framework.urls')),
    path('auth/token/', views.ObtainAuthToken.as_view(), name='obtain_auth_token'),
    
    # Template views
    path('generator/', views.generator, name='generator'),
    path('gallery/', views.gallery, name='gallery'),
    path('about/', views.about, name='about'),
]


