from django.db import models
from django.urls import reverse


class Plot(models.Model):
    class Status(models.TextChoices):
        FALLOW = "fallow", "Fallow"
        PREP = "prep", "Prep"
        PLANTED = "planted", "Planted"
        HARVEST = "harvest", "Harvest"

    code = models.CharField(max_length=20, unique=True)
    gardener = models.CharField(max_length=120)
    section = models.CharField(max_length=80)
    bed_count = models.PositiveIntegerField(default=1)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.FALLOW,
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} — {self.gardener}"

    def get_absolute_url(self):
        return reverse("garden:detail", kwargs={"pk": self.pk})

    @property
    def planting_count(self) -> int:
        return self.plantings.count()

    @property
    def ready_count(self) -> int:
        return self.plantings.filter(status=Planting.Status.READY).count()


class Planting(models.Model):
    class Status(models.TextChoices):
        SEEDED = "seeded", "Seeded"
        GROWING = "growing", "Growing"
        READY = "ready", "Ready"
        HARVESTED = "harvested", "Harvested"

    plot = models.ForeignKey(
        Plot,
        on_delete=models.CASCADE,
        related_name="plantings",
    )
    crop = models.CharField(max_length=80)
    variety = models.CharField(max_length=120, blank=True, default="")
    planted_on = models.DateField()
    expected_harvest = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SEEDED,
    )
    notes = models.CharField(max_length=240, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["planted_on", "id"]

    def __str__(self) -> str:
        label = self.variety or self.crop
        return f"{self.crop} ({label})" if self.variety else self.crop


class CareNote(models.Model):
    class Severity(models.TextChoices):
        INFO = "info", "Info"
        CAUTION = "caution", "Caution"

    plot = models.ForeignKey(
        Plot,
        on_delete=models.CASCADE,
        related_name="care_notes",
    )
    body = models.CharField(max_length=400)
    severity = models.CharField(
        max_length=20,
        choices=Severity.choices,
        default=Severity.INFO,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.body[:60]
