from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from .forms import EntryForm, TopicForm
from .models import Entry, Topic

def index(request):
    return render(request, "log/index.html")

@login_required
def topics(request):
    search = request.GET.get("q", "").strip()[:160]
    collection = Topic.objects.filter(owner=request.user).annotate(entry_total=Count("entries")).order_by("-date_added", "-pk")
    if search:
        collection = collection.filter(text__icontains=search)
    page = Paginator(collection, 12).get_page(request.GET.get("page"))
    return render(request, "log/topics.html", {"topics": page, "page_obj": page, "search": search})

@login_required
def topic(request, topic_id):
    item = get_object_or_404(Topic, pk=topic_id, owner=request.user)
    page = Paginator(item.entries.all(), 15).get_page(request.GET.get("page"))
    return render(request, "log/topic.html", {"topic": item, "entries": page, "page_obj": page})

@login_required
def new_topic(request):
    form = TopicForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, "Тема создана.")
        return redirect("learning_logs:topic", topic_id=item.pk)
    return render(request, "log/form.html", {"form": form, "heading": "Новая тема", "action": "Создать тему"})

@login_required
def new_entry(request, topic_id):
    item = get_object_or_404(Topic, pk=topic_id, owner=request.user)
    form = EntryForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        entry.topic = item
        entry.save()
        messages.success(request, "Запись добавлена.")
        return redirect("learning_logs:topic", topic_id=item.pk)
    return render(request, "log/form.html", {"form": form, "topic": item, "heading": "Новая запись", "action": "Добавить запись"})

@login_required
def edit_entry(request, entry_id):
    entry = get_object_or_404(Entry.objects.select_related("topic"), pk=entry_id, topic__owner=request.user)
    form = EntryForm(request.POST if request.method == "POST" else None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Изменения сохранены.")
        return redirect("learning_logs:topic", topic_id=entry.topic_id)
    return render(request, "log/form.html", {"form": form, "topic": entry.topic, "heading": "Редактирование записи", "action": "Сохранить изменения"})
