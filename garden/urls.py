from django.urls import path

from . import views

app_name = "garden"

urlpatterns = [
    path("", views.PlotListView.as_view(), name="list"),
    path("new/", views.PlotCreateView.as_view(), name="create"),
    path("agent/", views.AgentChatView.as_view(), name="agent"),
    path("agent/clear/", views.ClearAgentChatView.as_view(), name="agent_clear"),
    path("<int:pk>/", views.PlotDetailView.as_view(), name="detail"),
    path("<int:pk>/plantings/", views.AddPlantingView.as_view(), name="add_planting"),
    path(
        "<int:pk>/plantings/<int:planting_id>/ready/",
        views.MarkReadyView.as_view(),
        name="mark_ready",
    ),
    path(
        "<int:pk>/plantings/<int:planting_id>/harvest/",
        views.MarkHarvestedView.as_view(),
        name="mark_harvested",
    ),
    path("<int:pk>/notes/", views.AddNoteView.as_view(), name="add_note"),
]
