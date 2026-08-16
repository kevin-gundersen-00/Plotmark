from django.contrib import admin

from .models import CareNote, Planting, Plot


class PlantingInline(admin.TabularInline):
    model = Planting
    extra = 0


class CareNoteInline(admin.TabularInline):
    model = CareNote
    extra = 0


@admin.register(Plot)
class PlotAdmin(admin.ModelAdmin):
    list_display = ("code", "gardener", "section", "bed_count", "status")
    list_filter = ("status", "section")
    search_fields = ("code", "gardener", "section", "notes")
    inlines = [PlantingInline, CareNoteInline]


@admin.register(Planting)
class PlantingAdmin(admin.ModelAdmin):
    list_display = ("crop", "variety", "status", "plot", "planted_on")
    list_filter = ("status", "crop")
    search_fields = ("crop", "variety", "notes", "plot__code")


@admin.register(CareNote)
class CareNoteAdmin(admin.ModelAdmin):
    list_display = ("body", "severity", "plot", "created_at")
    list_filter = ("severity",)
