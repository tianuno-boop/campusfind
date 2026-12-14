import logging

from django import forms
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .campus import CATEGORIES, COLORS, LOCATIONS
from .models import Item

log = logging.getLogger(__name__)

DOMAIN = settings.SCHOOL_EMAIL_DOMAIN
DT = "%Y-%m-%dT%H:%M"


def choices(values):
    return [("", "Choose...")] + [(v, v) for v in values]


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(label="Your name", max_length=60)
    email = forms.EmailField(label="School email", help_text=f"Must end in @{DOMAIN}",
                             widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": f"name@{DOMAIN}"}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not email.endswith("@" + DOMAIN):
            raise forms.ValidationError(f"Use your school email ending in @{DOMAIN}.")
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists. Log in instead.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="School email", widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}))

    def clean_username(self):
        email = self.cleaned_data["username"].strip().lower()
        if not email.endswith("@" + DOMAIN) and not User.objects.filter(username__iexact=email, is_staff=True).exists():
            raise forms.ValidationError(f"Use your school email ending in @{DOMAIN}.")
        return email


class ReportForm(forms.ModelForm):
    category = forms.ChoiceField(choices=choices(CATEGORIES))
    color = forms.ChoiceField(label="Main color", choices=choices(COLORS))
    location = forms.ChoiceField(choices=choices([n for n, _, _ in LOCATIONS]))
    happened_at = forms.DateTimeField(input_formats=[DT],
                                      widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT))
    photo = forms.ImageField(label="Photo of the item")   # required for found items, optional for missing ones
    confirm = forms.BooleanField()
    field_order = ["name", "category", "color", "location", "happened_at", "photo", "description", "confirm"]

    class Meta:
        model = Item
        fields = ["name", "category", "color", "location", "happened_at", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3, "placeholder": "Brand, size, stickers..."}),
                   "name": forms.TextInput(attrs={"placeholder": "e.g. Blue tumbler"})}
        labels = {"name": "Item name", "description": "Description"}

    def __init__(self, *args, kind, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.kind, self.user = kind, user
        lost = kind == "lost"
        self.fields["location"].label = "Where you last saw it" if lost else "Where you found it"
        self.fields["location"].help_text = "Use the number from the official campus map. Not sure? Check the Campus map page."
        self.fields["happened_at"].label = "Date and time last seen" if lost else "Date and time found"
        self.fields["happened_at"].widget.attrs["max"] = timezone.localtime().strftime(DT)
        self.fields["confirm"].label = ("The details above are true." if lost
                                        else f"I have turned this item over to the {settings.DESK_NAME}.")
        if lost:   # a photo helps the matching but is not needed to report a missing item
            self.fields["photo"].required = False
            self.fields["photo"].label = "Photo of the item (optional)"
            self.fields["photo"].help_text = "Add one if you have it, or a photo of an item that looks just like yours."

    def clean_happened_at(self):
        value = self.cleaned_data["happened_at"]
        if value > timezone.now() + timezone.timedelta(minutes=5):
            raise forms.ValidationError("The date and time cannot be in the future.")
        return value

    def clean(self):
        data = super().clean()
        if not self.user or self.errors.get("name") or self.errors.get("category"):
            return data
        mine = Item.objects.filter(reporter=self.user, kind=self.kind)
        name, category = (data.get("name") or "").strip(), data.get("category")
        if name and category and mine.filter(status="open", name__iexact=name, category=category).exists():
            raise forms.ValidationError(
                f"You already have an open report for \"{name}\" in the {category} category. "
                "Check My alerts (or Browse) instead of reporting the same item again.")
        since = timezone.now() - timezone.timedelta(minutes=settings.REPORT_WINDOW_MINUTES)
        if Item.objects.filter(reporter=self.user, created_at__gte=since).count() >= settings.REPORT_LIMIT:
            raise forms.ValidationError(
                f"You've sent several reports in a short time. Please wait about {settings.REPORT_WINDOW_MINUTES} "
                "minutes before sending another.")
        return data


class FoundItForm(forms.Form):
    message = forms.CharField(
        label="Message to the owner (optional)", max_length=300, required=False,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "e.g. I'm near the Student Center until 5 PM"}))


class SafePasswordResetForm(PasswordResetForm):
    email = forms.EmailField(label="Your registered school email", max_length=254,
                             widget=forms.EmailInput(attrs={"autocomplete": "email", "autofocus": True}))

    def send_mail(self, *args, **kwargs):
        try:
            super().send_mail(*args, **kwargs)
        except Exception:   # a mail problem must not show an error page (or reveal whether the account exists)
            log.exception("Could not send the password reset email")
