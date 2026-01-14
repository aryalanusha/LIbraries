from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAdminUser
from django.db.models import Prefetch

from .models import Author, Category, Post, Comment
from .serializers import (
    AuthorSerializer,
    CategorySerializer,
    PostListSerializer,
    PostDetailSerializer,
    CommentSerializer,
)

class AuthorViewset(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    @action(detail=True, methods=["get"])
    def a_posts(self, request, pk=None):
        author = self.get_object()
        posts = Post.objects.filter(author=author)
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)

class CategoryViewset(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class PostViewset(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author").prefetch_related(
        "categories",
        Prefetch(
            "comments",
            queryset=Comment.objects.filter(is_approved=True)
        )
    )
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["is_published", "author", "categories"]
    search_fields = ["title"]

    def get_serializer_class(self):
        if self.action in ["list", "published", "a_posts"]:
            return PostListSerializer
        return PostDetailSerializer

    @action(detail=False, methods=["get"])
    def published(self, request):
        posts = Post.objects.filter(is_published=True)
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def publish(self, request, pk=None):
        post = self.get_object()
        post.is_published = True
        post.save()
        return Response(
            {"message": "Post published successfully"}, status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["get"])
    def comments(self, request, pk=None):
        post = self.get_object()
        approved_comments = post.comments.filter(is_approved=True)
        serializer = CommentSerializer(approved_comments, many=True)
        return Response(serializer.data)

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

    def create(self, request, post_id=None):
        post = get_object_or_404(Post, id=post_id)
        if not post.is_published:
            return Response(
                {"error": "Cannot add comment to unpublished post."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(post=post, is_approved=False)  # Pending by default
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAdminUser],
        url_path="pending",
    )
    def pending(self, request):
        comments = Comment.objects.filter(is_approved=False)
        serializer = self.get_serializer(comments, many=True)
        return Response(serializer.data)

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminUser],
        url_path="approve",
    )
    def approve(self, request, pk=None):
        comment = self.get_object()
        comment.is_approved = True
        comment.save()
        return Response(
            {"message": "Comment approved successfully"}, status=status.HTTP_200_OK
        )
