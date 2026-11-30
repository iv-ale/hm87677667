from rest_framework import viewsets

from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    """CRUD-доступ к задачам: /api/tasks/."""

    queryset = Task.objects.all()
    serializer_class = TaskSerializer
