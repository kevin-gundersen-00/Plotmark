from django.test import TestCase
from django.urls import reverse

from garden.agent.tools import (
    add_planting,
    brief_plot,
    list_plots,
    mark_planting_ready,
)
from garden.models import CareNote, Planting, Plot


class PlotViewsTests(TestCase):
    def setUp(self):
        self.plot = Plot.objects.create(
            code="A12",
            gardener="Nora Ellis",
            section="North Block",
            bed_count=3,
            status=Plot.Status.PLANTED,
        )
        Planting.objects.create(
            plot=self.plot,
            crop="Tomato",
            variety="Cherokee Purple",
            planted_on="2026-05-12",
            status=Planting.Status.GROWING,
        )

    def test_list_shows_brand_and_plot(self):
        response = self.client.get(reverse("garden:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Plotmark")
        self.assertContains(response, "A12")

    def test_create_plot(self):
        response = self.client.post(
            reverse("garden:create"),
            {
                "code": "d09",
                "gardener": "Amina Cole",
                "section": "West Path",
                "bed_count": 2,
                "status": "fallow",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Plot.objects.filter(code="D09").exists())

    def test_add_and_mark_ready(self):
        response = self.client.post(
            reverse("garden:add_planting", kwargs={"pk": self.plot.pk}),
            {
                "crop": "Pepper",
                "variety": "Shishito",
                "planted_on": "2026-06-01",
                "expected_harvest": "2026-08-15",
                "status": "growing",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        planting = Planting.objects.get(plot=self.plot, crop="Pepper")
        ready = self.client.post(
            reverse(
                "garden:mark_ready",
                kwargs={"pk": self.plot.pk, "planting_id": planting.pk},
            )
        )
        self.assertEqual(ready.status_code, 302)
        planting.refresh_from_db()
        self.assertEqual(planting.status, Planting.Status.READY)

    def test_status_filter(self):
        Plot.objects.create(
            code="C07",
            gardener="Sam Ortega",
            section="South Fence",
            bed_count=1,
            status=Plot.Status.FALLOW,
        )
        response = self.client.get(reverse("garden:list"), {"status": "planted"})
        self.assertContains(response, "A12")
        self.assertNotContains(response, "C07")

    def test_agent_page_loads_without_key(self):
        response = self.client.get(reverse("garden:agent"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Agent")


class AgentToolsTests(TestCase):
    def setUp(self):
        self.plot = Plot.objects.create(
            code="A12",
            gardener="Nora Ellis",
            section="North Block",
            bed_count=3,
            status=Plot.Status.PLANTED,
        )
        CareNote.objects.create(
            plot=self.plot,
            body="Keep watering even on tomatoes.",
            severity=CareNote.Severity.CAUTION,
        )

    def test_list_and_brief_tools(self):
        listing = list_plots.invoke({})
        self.assertIn("A12", listing)
        brief = brief_plot.invoke({"plot_id": self.plot.pk})
        self.assertIn("A12", brief)
        self.assertIn("caution", brief.lower())

    def test_add_and_mark_ready_tools(self):
        created = add_planting.invoke(
            {
                "plot_id": self.plot.pk,
                "crop": "Basil",
                "planted_on": "2026-06-01",
                "variety": "Genovese",
                "status": "growing",
            }
        )
        self.assertIn("Added planting", created)
        planting = Planting.objects.get(plot=self.plot, crop="Basil")
        ready = mark_planting_ready.invoke({"planting_id": planting.pk})
        self.assertIn("ready", ready.lower())
        planting.refresh_from_db()
        self.assertEqual(planting.status, Planting.Status.READY)
