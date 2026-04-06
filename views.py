from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Task


def index(request):
    tasks = Task.objects.all()
    stats = {
        'todo': tasks.filter(status='todo').count(),
        'inprogress': tasks.filter(status='inprogress').count(),
        'done': tasks.filter(status='done').count(),
        'total': tasks.count(),
    }
    return render(request, 'taskmanager/index.html', {'tasks': tasks, 'stats': stats})


@csrf_exempt
@require_http_methods(["POST"])
def create_task(request):
    data = json.loads(request.body)
    task = Task.objects.create(
        title=data['title'],
        description=data.get('description', ''),
        priority=data.get('priority', 'medium'),
        status=data.get('status', 'todo'),
    )
    return JsonResponse({'id': task.id, 'title': task.title, 'status': task.status,
                         'priority': task.priority, 'description': task.description})


@csrf_exempt
@require_http_methods(["PATCH"])
def update_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    data = json.loads(request.body)
    for field in ['title', 'description', 'priority', 'status']:
        if field in data:
            setattr(task, field, data[field])
    task.save()
    return JsonResponse({'id': task.id, 'title': task.title, 'status': task.status,
                         'priority': task.priority, 'description': task.description})


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.delete()
    return JsonResponse({'deleted': True})


def health(request):
    return JsonResponse({'status': 'ok', 'service': 'taskmanager'})
