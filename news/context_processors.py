from .models import Topic

def navigation_topics(request):
    return {"navigation_topics": Topic.objects.filter(is_active=True, is_featured=True)}
