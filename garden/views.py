from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import CreateView, DetailView, ListView

from .forms import AgentChatForm, CareNoteForm, PlantingForm, PlotForm
from .models import Planting, Plot


class PlotListView(ListView):
    model = Plot
    template_name = "garden/plot_list.html"
    context_object_name = "plots"

    def get_queryset(self):
        qs = Plot.objects.all()
        status = self.request.GET.get("status", "").strip()
        q = self.request.GET.get("q", "").strip()
        if status in Plot.Status.values:
            qs = qs.filter(status=status)
        if q:
            qs = qs.filter(
                Q(code__icontains=q)
                | Q(gardener__icontains=q)
                | Q(section__icontains=q)
                | Q(notes__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Plot.Status.choices
        context["current_status"] = self.request.GET.get("status", "")
        context["q"] = self.request.GET.get("q", "")
        return context


class PlotDetailView(DetailView):
    model = Plot
    template_name = "garden/plot_detail.html"
    context_object_name = "plot"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["plantings"] = self.object.plantings.all()
        context["care_notes"] = self.object.care_notes.all()[:20]
        context["planting_form"] = PlantingForm()
        context["note_form"] = CareNoteForm()
        return context


class PlotCreateView(CreateView):
    model = Plot
    form_class = PlotForm
    template_name = "garden/plot_form.html"

    def form_valid(self, form):
        form.instance.code = form.cleaned_data["code"].strip().upper()
        messages.success(self.request, f"Opened plot {form.instance.code}.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "New plot"
        context["submit_label"] = "Save plot"
        return context


class AddPlantingView(View):
    def post(self, request, pk):
        plot = get_object_or_404(Plot, pk=pk)
        form = PlantingForm(request.POST)
        if form.is_valid():
            planting = form.save(commit=False)
            planting.plot = plot
            planting.save()
            if plot.status in {Plot.Status.FALLOW, Plot.Status.PREP}:
                plot.status = Plot.Status.PLANTED
                plot.save(update_fields=["status", "updated_at"])
            messages.success(request, f"Added {planting}.")
        else:
            messages.error(request, "Could not add planting. Check the form.")
        return redirect(plot.get_absolute_url())


class MarkReadyView(View):
    def post(self, request, pk, planting_id):
        plot = get_object_or_404(Plot, pk=pk)
        planting = get_object_or_404(Planting, pk=planting_id, plot=plot)
        if planting.status == Planting.Status.READY:
            messages.info(request, f"{planting} is already ready.")
        elif planting.status == Planting.Status.HARVESTED:
            messages.error(request, f"{planting} was already harvested.")
        else:
            planting.status = Planting.Status.READY
            planting.save(update_fields=["status", "updated_at"])
            messages.success(request, f"Marked {planting} ready to harvest.")
        return redirect(plot.get_absolute_url())


class MarkHarvestedView(View):
    def post(self, request, pk, planting_id):
        plot = get_object_or_404(Plot, pk=pk)
        planting = get_object_or_404(Planting, pk=planting_id, plot=plot)
        if planting.status == Planting.Status.HARVESTED:
            messages.info(request, f"{planting} is already harvested.")
        else:
            planting.status = Planting.Status.HARVESTED
            planting.save(update_fields=["status", "updated_at"])
            messages.success(request, f"Harvested {planting}.")
        return redirect(plot.get_absolute_url())


class AddNoteView(View):
    def post(self, request, pk):
        plot = get_object_or_404(Plot, pk=pk)
        form = CareNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.plot = plot
            note.save()
            messages.success(request, "Care note added.")
        else:
            messages.error(request, "Could not add note.")
        return redirect(plot.get_absolute_url())


class AgentChatView(View):
    template_name = "garden/agent_chat.html"

    def get(self, request):
        history = request.session.get("agent_history", [])
        return render(
            request,
            self.template_name,
            {
                "form": AgentChatForm(),
                "history": history,
                "agent_ready": self._agent_ready(),
            },
        )

    def post(self, request):
        form = AgentChatForm(request.POST)
        history = list(request.session.get("agent_history", []))
        if not form.is_valid():
            messages.error(request, "Enter a question for Plotmark.")
            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "history": history,
                    "agent_ready": self._agent_ready(),
                },
            )

        message = form.cleaned_data["message"].strip()
        history.append({"role": "user", "content": message})

        try:
            from garden.agent.service import ask

            if not request.session.session_key:
                request.session.save()
            thread_id = request.session.session_key or "plotmark-web"
            reply = ask(message, thread_id=f"web-{thread_id}")
            history.append({"role": "assistant", "content": reply})
        except Exception as exc:  # noqa: BLE001 - show agent errors in UI
            history.append(
                {
                    "role": "assistant",
                    "content": f"I could not answer: {exc}",
                }
            )

        request.session["agent_history"] = history[-20:]
        return redirect("garden:agent")

    @staticmethod
    def _agent_ready() -> bool:
        from django.conf import settings

        key = (settings.OPENAI_API_KEY or "").strip()
        return bool(key) and not key.startswith("sk-your-key")


class ClearAgentChatView(View):
    def post(self, request):
        request.session["agent_history"] = []
        messages.info(request, "Cleared chat thread.")
        return redirect("garden:agent")
