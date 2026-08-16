from django import forms

from .models import CareNote, Planting, Plot


class PlotForm(forms.ModelForm):
    class Meta:
        model = Plot
        fields = ["code", "gardener", "section", "bed_count", "status", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class PlantingForm(forms.ModelForm):
    class Meta:
        model = Planting
        fields = [
            "crop",
            "variety",
            "planted_on",
            "expected_harvest",
            "status",
            "notes",
        ]
        widgets = {
            "planted_on": forms.DateInput(attrs={"type": "date"}),
            "expected_harvest": forms.DateInput(attrs={"type": "date"}),
            "crop": forms.TextInput(attrs={"placeholder": "Tomato"}),
            "variety": forms.TextInput(attrs={"placeholder": "Cherokee Purple"}),
            "notes": forms.TextInput(attrs={"placeholder": "North bed"}),
        }


class CareNoteForm(forms.ModelForm):
    class Meta:
        model = CareNote
        fields = ["body", "severity"]
        widgets = {
            "body": forms.TextInput(
                attrs={"placeholder": "Aphids on kale — rinse tomorrow"}
            ),
        }


class AgentChatForm(forms.Form):
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "placeholder": "Brief plot A12 and list plantings that are ready",
            }
        ),
    )
