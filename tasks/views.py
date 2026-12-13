from django.utils import timezone
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Task
from .forms import TaskForm


def task_list(request):

    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(completed=True).count()
    pending_tasks = Task.objects.filter(completed=False).count()

    tasks = Task.objects.all().order_by('due_date')

    search_query = request.GET.get('search', '')
    priority_filter = request.GET.get('priority', '')

    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'tasks': tasks,
        'search_query': search_query,
        'priority_filter': priority_filter,
        'today': timezone.localdate(),
    }

    return render(request, 'tasks/task_list.html', context)


def add_task(request):

    if request.method == 'POST':
        form = TaskForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('task_list')

    else:
        form = TaskForm()

    return render(request, 'tasks/add_task.html', {'form': form})


def complete_task(request, task_id):

    task = get_object_or_404(Task, id=task_id)

    if request.method == 'POST':
        task.completed = True
        task.save()

    return redirect('task_list')


def delete_task(request, task_id):

    task = get_object_or_404(Task, id=task_id)

    if request.method == 'POST':
        task.delete()

    return redirect('task_list')


def edit_task(request, task_id):

    task = get_object_or_404(Task, id=task_id)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            return redirect('task_list')

    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/edit_task.html', {'form': form})
