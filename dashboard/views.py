from collections import defaultdict

from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Count, Sum
from django.views.generic import TemplateView

from assets.models import Asset, AssetHistory, Category, Location, Status


def percent(part, whole):
    return round(part * 100 / whole) if whole else 0


def build_location_tree(total_assets):
    """Build a nested tree of locations with cumulative asset counts for the dashboard view."""
    locations = Location.objects.annotate(direct_count=Count("assets")).order_by("name")
    children = defaultdict(list)
    for location in locations:
        children[location.parent_id].append(location)


    def build(location):
        child_nodes = [build(child) for child in children[location.pk]]
        total = location.direct_count + sum(node["total"] for node in child_nodes)
        return {
            "pk": location.pk,
            "name": location.name,
            "direct": location.direct_count,
            "total": total,
            "percent": percent(total, total_assets),
            "direct_percent": percent(location.direct_count, total_assets),
            "sub_percent": percent(total - location.direct_count, total_assets),
            "children": child_nodes,
        }

    return [build(root) for root in children[None]]


class DashboardView(PermissionRequiredMixin, TemplateView):
    permission_required = ["assets.view_asset", "assets.view_assethistory"]
    template_name = "dashboard/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        total_assets = Asset.objects.count()
        # All statuses, including custom ones and those with zero assets.
        statuses = list(Status.objects.annotate(n=Count("assets")).order_by("name"))
        status_counts = {status.slug: status.n for status in statuses}

        context["total_assets"] = total_assets
        context["total_value"] = Asset.objects.aggregate(total=Sum("purchase_price"))["total"]
        context["in_use"] = status_counts.get("in_use", 0)
        context["in_maintenance"] = status_counts.get("maintenance", 0)

        # Iterate over Status.choices so statuses with zero assets still appear.
        context["by_status"] = [
            {
                "pk": status.pk,
                "name": status.name,
                "color" : status.color,
                "count": status.n,
                "percent": percent(status.n, total_assets),
            }
            for status in statuses
        ]

        context["by_category"] = [
            {
                "pk": category.pk,
                "name": category.name,
                "count": category.n,
                "percent": percent(category.n, total_assets),
            }
            for category in Category.objects.annotate(n=Count("assets")).order_by("-n", "name")
        ]

        context["location_tree"] = build_location_tree(total_assets)
        context["recent_events"] = AssetHistory.objects.select_related("asset", "user")[:10]
        return context