from .views import AuthorViewset, CategoryViewset,PostViewset,CommentViewSet
from rest_framework import routers
from django.urls import path,include



router = routers.DefaultRouter()
router.register(r'author',AuthorViewset)
router.register(r'category',CategoryViewset)
router.register(r'post',PostViewset)
router.register(r'comment',CommentViewSet)

urlpatterns = [
    path('api/',include(router.urls)),
    
]
