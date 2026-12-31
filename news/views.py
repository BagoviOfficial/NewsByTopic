from django.shortcuts import get_object_or_404, render
from .models import NewsArticle, Topic

def home(request):
    topics = Topic.objects.filter(is_active=True)
    featured_articles = NewsArticle.objects.select_related("topic").filter(topic__is_active=True)[:8]
    return render(request, "news/home.html", {"topics": topics, "featured_articles": featured_articles})


def topic_detail(request, slug):
    topic = get_object_or_404(Topic, slug=slug, is_active=True)
    articles = NewsArticle.objects.filter(topic=topic)
    return render(request, "news/topic_detail.html", {"topic": topic, "articles": articles})
