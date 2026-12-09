"""API views for cats and achievements."""
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated

from .models import Achievement, Cat
from .permissions import IsOwnerOrReadOnly
from .serializers import AchievementSerializer, CatSerializer


class CatViewSet(viewsets.ModelViewSet):
    """CRUD for cats; only the owner can change or delete a cat."""

    queryset = Cat.objects.prefetch_related('achievements').order_by('id')
    serializer_class = CatSerializer
    pagination_class = PageNumberPagination
    permission_classes = (IsAuthenticated, IsOwnerOrReadOnly)

    def perform_create(self, serializer):
        """Make the current user the owner of the new cat."""
        serializer.save(owner=self.request.user)


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only list of all achievements."""

    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    pagination_class = None
