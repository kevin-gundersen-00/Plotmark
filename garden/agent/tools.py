"""LangChain tools backed by Plotmark Django models."""

from __future__ import annotations

from langchain.tools import tool

from garden.models import CareNote, Planting, Plot


def _plot_line(plot: Plot) -> str:
    return (
        f"- [#{plot.pk}] {plot.code} · {plot.gardener} · {plot.section} "
        f"({plot.status}) — {plot.planting_count} plantings, "
        f"{plot.ready_count} ready · {plot.bed_count} beds"
    )


@tool
def list_plots(status: str = "") -> str:
    """List garden plots, optionally filtered by status.

    Args:
        status: Optional status filter: fallow, prep, planted, harvest.
    """
    qs = Plot.objects.all()
    key = status.strip().lower()
    if key:
        if key not in Plot.Status.values:
            return "status must be fallow, prep, planted, or harvest."
        qs = qs.filter(status=key)
    plots = list(qs[:50])
    if not plots:
        return "No matching plots."
    return "Plots:\n" + "\n".join(_plot_line(p) for p in plots)


@tool
def get_plot(plot_id: int) -> str:
    """Get one plot with planting and note counts.

    Args:
        plot_id: Plot primary key.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."
    return (
        f"Plot #{plot.pk}\n"
        f"Code: {plot.code}\n"
        f"Gardener: {plot.gardener}\n"
        f"Section: {plot.section}\n"
        f"Beds: {plot.bed_count}\n"
        f"Status: {plot.status}\n"
        f"Plantings: {plot.planting_count} ({plot.ready_count} ready)\n"
        f"Notes: {plot.notes or '(none)'}"
    )


@tool
def create_plot(
    code: str,
    gardener: str,
    section: str,
    bed_count: int = 1,
    status: str = "fallow",
    notes: str = "",
) -> str:
    """Create a garden plot and return its id.

    Args:
        code: Plot code, e.g. A12.
        gardener: Gardener name.
        section: Garden section or block.
        bed_count: Number of beds.
        status: fallow, prep, planted, or harvest.
        notes: Optional plot notes.
    """
    clean_status = status.strip().lower() or "fallow"
    if clean_status not in Plot.Status.values:
        return "status must be fallow, prep, planted, or harvest."
    if not code.strip():
        return "code is required."
    if bed_count < 1:
        return "bed_count must be at least 1."
    clean_code = code.strip().upper()
    if Plot.objects.filter(code=clean_code).exists():
        return f"Plot code {clean_code} already exists."
    plot = Plot.objects.create(
        code=clean_code,
        gardener=gardener.strip(),
        section=section.strip(),
        bed_count=bed_count,
        status=clean_status,
        notes=notes.strip(),
    )
    return f"Created plot #{plot.pk}: {plot.code}."


@tool
def list_plantings(plot_id: int, status: str = "") -> str:
    """List plantings for a plot.

    Args:
        plot_id: Plot primary key.
        status: Optional seeded, growing, ready, or harvested.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."

    qs = plot.plantings.all()
    status_key = status.strip().lower()
    if status_key:
        if status_key not in Planting.Status.values:
            return "status must be seeded, growing, ready, or harvested."
        qs = qs.filter(status=status_key)

    plantings = list(qs)
    if not plantings:
        return "No matching plantings."
    lines = [
        f"- [#{p.pk}] {p.crop}"
        f"{' · ' + p.variety if p.variety else ''} "
        f"({p.status}) planted {p.planted_on}"
        f"{' · harvest ~' + str(p.expected_harvest) if p.expected_harvest else ''}"
        for p in plantings
    ]
    return f"Plantings for {plot.code}:\n" + "\n".join(lines)


@tool
def add_planting(
    plot_id: int,
    crop: str,
    planted_on: str,
    variety: str = "",
    expected_harvest: str = "",
    status: str = "seeded",
    notes: str = "",
) -> str:
    """Add a planting to a plot.

    Args:
        plot_id: Plot primary key.
        crop: Crop name.
        planted_on: ISO date YYYY-MM-DD.
        variety: Optional variety.
        expected_harvest: Optional ISO date YYYY-MM-DD.
        status: seeded, growing, ready, or harvested.
        notes: Optional planting notes.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."

    status_key = status.strip().lower() or "seeded"
    if status_key not in Planting.Status.values:
        return "status must be seeded, growing, ready, or harvested."
    if not crop.strip():
        return "crop is required."

    planting = Planting.objects.create(
        plot=plot,
        crop=crop.strip(),
        variety=variety.strip(),
        planted_on=planted_on.strip(),
        expected_harvest=expected_harvest.strip() or None,
        status=status_key,
        notes=notes.strip(),
    )
    if plot.status in {Plot.Status.FALLOW, Plot.Status.PREP}:
        plot.status = Plot.Status.PLANTED
        plot.save(update_fields=["status", "updated_at"])
    return f"Added planting #{planting.pk}: {planting}."


@tool
def mark_planting_ready(planting_id: int) -> str:
    """Mark a planting ready to harvest.

    Args:
        planting_id: Planting primary key.
    """
    try:
        planting = Planting.objects.select_related("plot").get(pk=planting_id)
    except Planting.DoesNotExist:
        return f"Planting {planting_id} was not found."
    if planting.status == Planting.Status.HARVESTED:
        return f"Planting #{planting.pk} was already harvested."
    if planting.status == Planting.Status.READY:
        return f"Planting #{planting.pk} is already ready."
    planting.status = Planting.Status.READY
    planting.save(update_fields=["status", "updated_at"])
    return f"Marked planting #{planting.pk} ready: {planting}."


@tool
def mark_planting_harvested(planting_id: int) -> str:
    """Mark a planting harvested.

    Args:
        planting_id: Planting primary key.
    """
    try:
        planting = Planting.objects.select_related("plot").get(pk=planting_id)
    except Planting.DoesNotExist:
        return f"Planting {planting_id} was not found."
    if planting.status == Planting.Status.HARVESTED:
        return f"Planting #{planting.pk} is already harvested."
    planting.status = Planting.Status.HARVESTED
    planting.save(update_fields=["status", "updated_at"])
    return f"Harvested planting #{planting.pk}: {planting}."


@tool
def list_notes(plot_id: int) -> str:
    """List care notes for a plot.

    Args:
        plot_id: Plot primary key.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."
    notes = list(plot.care_notes.all()[:30])
    if not notes:
        return "No care notes."
    lines = [f"- [#{note.pk}] ({note.severity}) {note.body}" for note in notes]
    return f"Notes for {plot.code}:\n" + "\n".join(lines)


@tool
def add_note(plot_id: int, body: str, severity: str = "info") -> str:
    """Add a care note to a plot.

    Args:
        plot_id: Plot primary key.
        body: Note text.
        severity: info or caution.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."
    sev = severity.strip().lower() or "info"
    if sev not in CareNote.Severity.values:
        return "severity must be info or caution."
    if not body.strip():
        return "body is required."
    note = CareNote.objects.create(
        plot=plot,
        body=body.strip(),
        severity=sev,
    )
    return f"Added note #{note.pk} ({note.severity})."


@tool
def brief_plot(plot_id: int) -> str:
    """Build a concise garden brief for a plot.

    Args:
        plot_id: Plot primary key.
    """
    try:
        plot = Plot.objects.get(pk=plot_id)
    except Plot.DoesNotExist:
        return f"Plot {plot_id} was not found."

    plantings = list(plot.plantings.all())
    notes = list(plot.care_notes.all()[:5])
    ready = [p for p in plantings if p.status == Planting.Status.READY]
    growing = [p for p in plantings if p.status == Planting.Status.GROWING]
    lines = [
        f"Brief — {plot.code}",
        f"Gardener {plot.gardener} · {plot.section} · status {plot.status}",
        f"Beds: {plot.bed_count}",
        f"Plantings: {len(plantings)} total · {len(ready)} ready · {len(growing)} growing",
    ]
    if ready:
        sample = ", ".join(
            f"{p.crop}{(' ' + p.variety) if p.variety else ''}" for p in ready[:8]
        )
        lines.append(f"Ready now: {sample}")
    if notes:
        lines.append("Recent notes:")
        lines.extend(f"  - ({n.severity}) {n.body}" for n in notes)
    if plot.notes:
        lines.append(f"Plot notes: {plot.notes}")
    return "\n".join(lines)


ALL_TOOLS = [
    list_plots,
    get_plot,
    create_plot,
    list_plantings,
    add_planting,
    mark_planting_ready,
    mark_planting_harvested,
    list_notes,
    add_note,
    brief_plot,
]
