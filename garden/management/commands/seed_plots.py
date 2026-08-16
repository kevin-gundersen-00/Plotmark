from datetime import date

from django.core.management.base import BaseCommand

from garden.models import CareNote, Planting, Plot


class Command(BaseCommand):
    help = "Seed demo plots, plantings, and care notes"

    def handle(self, *args, **options):
        if Plot.objects.exists():
            self.stdout.write("Plots already exist; skipping seed.")
            return

        a12 = Plot.objects.create(
            code="A12",
            gardener="Nora Ellis",
            section="North Block",
            bed_count=3,
            status=Plot.Status.PLANTED,
            notes="Drip line installed; afternoon shade on bed 3.",
        )
        Planting.objects.create(
            plot=a12,
            crop="Tomato",
            variety="Cherokee Purple",
            planted_on=date(2026, 5, 12),
            expected_harvest=date(2026, 8, 20),
            status=Planting.Status.READY,
            notes="Cage supports set.",
        )
        Planting.objects.create(
            plot=a12,
            crop="Basil",
            variety="Genovese",
            planted_on=date(2026, 6, 1),
            expected_harvest=date(2026, 8, 10),
            status=Planting.Status.GROWING,
        )
        CareNote.objects.create(
            plot=a12,
            body="Blossom end rot risk — keep watering even.",
            severity=CareNote.Severity.CAUTION,
        )

        b04 = Plot.objects.create(
            code="B04",
            gardener="Jordan Lee",
            section="East Orchard Edge",
            bed_count=2,
            status=Plot.Status.PREP,
            notes="Need compost before late greens.",
        )
        Planting.objects.create(
            plot=b04,
            crop="Kale",
            variety="Lacinato",
            planted_on=date(2026, 7, 15),
            expected_harvest=date(2026, 9, 1),
            status=Planting.Status.SEEDED,
        )
        CareNote.objects.create(
            plot=b04,
            body="Mulch after next rain.",
            severity=CareNote.Severity.INFO,
        )

        Plot.objects.create(
            code="C07",
            gardener="Sam Ortega",
            section="South Fence",
            bed_count=1,
            status=Plot.Status.FALLOW,
            notes="Resting after spring peas.",
        )

        self.stdout.write(
            self.style.SUCCESS("Seeded 3 plots with plantings and care notes.")
        )
