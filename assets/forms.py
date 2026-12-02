from django import forms

from .models import Asset, Category, Location, Status


class AssetForm(forms.ModelForm):
    """Form used by both CreateView and UpdateView."""

    class Meta:
        model = Asset
        # "tag" is editable=False and created_at/updated_at are automatic,
        # so they are not part of the form.
        fields = [
            "name",
            "description",
            "category",
            "location",
            "status",
            "serial_number",
            "purchase_date",
            "purchase_price",
            "assigned_to",
            "notes",
        ]
        widgets = {
            # type="date" gives a native date picker; the format pre-fills it when editing.
            "purchase_date": forms.DateInput(attrs={"type":"date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # A model-level default is not possible with a ForeignKey, so new assets
        # start as "Available" through the form's initial value.
        if not self.instance.pk:
            self.fields["status"].initial = (
                Status.objects.filter(slug="available").values_list("pk", flat=True).first()
            )


class AssetFilterForm(forms.Form):
    """Search/filter bar of the asset list, submitted via GET."""

    q = forms.CharField(
        required = False,
        label = "Search",
        widget = forms.TextInput(attrs={"placeholder": "Tag, name or serial number"}),
    )
    category = forms.ModelChoiceField(
        queryset = Category.objects.all(),  # options are read from the database at render time
        required = False,
        empty_label = "All categories"
    )
    location = forms.ModelChoiceField(
        queryset = Location.objects.all(),
        required = False,
        empty_label = "All locations"
    )
    status = forms.ModelChoiceField(
        queryset=Status.objects.all(),
        required=False,
        empty_label="All statuses",
    )


class AssetLimitedForm(forms.ModelForm):
    """Form for users who may only edit certain fields of an assert"""

    class Meta:
        model = Asset
        fields = [
            "status",
            "assigned_to",
            "notes",
            "location",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class StatusForm(forms.ModelForm):
    class Meta:
        model = Status
        fields = ["name", "color"]
        widgets = {"color": forms.TextInput(attrs={"type": "color"})}