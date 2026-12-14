from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Max, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .campus import CATEGORIES, LEGACY_LOCATIONS, LOCATIONS, MAP_H, MAP_W
from .forms import FoundItForm, LoginForm, ReportForm, SignUpForm
from .models import FoundNotice, Item, ItemPhoto, Match, shrink
from .notifications import notify_found_it, send_login_notice, send_welcome

FOUND_LIST = "/browse/?kind=found"


def staff_required(view):
    """Admin domain: only staff accounts (the OSO desk) get through."""
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


# ---------- accounts ----------
def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        send_welcome(user)
        return redirect("dashboard")
    return render(request, "auth.html", {"form": form, "title": "Create your CampusFind account",
                                         "button": "Sign up", "alt_url": "login",
                                         "alt_text": "Already have an account? Log in"})


class CampusLoginView(LoginView):
    authentication_form = LoginForm
    template_name = "auth.html"
    redirect_authenticated_user = True
    extra_context = {"title": "Log in to CampusFind", "button": "Log in", "alt_url": "signup",
                     "alt_text": "New here? Sign up with your school email", "forgot": True}

    def form_valid(self, form):
        response = super().form_valid(form)
        send_login_notice(self.request.user)
        return response


# ---------- viewer domain (students) ----------
def home(request):
    items = Item.objects.visible()
    stats = {"lost": items.filter(kind="lost", status="open").count(),
             "found": items.filter(kind="found", status="open").count(),
             "claimed": items.filter(kind="found", status="claimed").count()}
    steps = [
        ("Report", f"Lost something? Describe it, add a photo if you have one, and say where and when you last had it. "
                   f"Found something? Bring it to the {settings.DESK_NAME} and register it."),
        ("Match", "The system compares lost and found reports and shows a compatibility percentage."),
        ("Get alerted", "We email your school address when a possible match appears. Matches also show under My alerts."),
        ("Claim", f"Go to the {settings.DESK_NAME}, prove the item is yours, and it is marked Claimed."),
    ]
    return render(request, "home.html", {"stats": stats, "steps": steps})


@login_required
def dashboard(request):
    visible = Item.objects.visible()
    mine = visible.filter(kind="lost", reporter=request.user)
    return render(request, "dashboard.html", {
        "open_reports": mine.filter(status="open").count(),
        "waiting": visible.filter(kind="found", status="open").count(),
        "my_reports": mine.prefetch_related("matches")[:5],
        "recent_found": visible.filter(kind="found", status="open").order_by("-created_at")[:6]})


@login_required
def browse(request):
    kind, category = request.GET.get("kind", ""), request.GET.get("category", "")
    location, q = request.GET.get("location", ""), request.GET.get("q", "").strip()
    items = Item.objects.visible()
    if kind in ("lost", "found"):
        items = items.filter(kind=kind)
    if category:
        items = items.filter(category=category)
    if location:
        items = items.filter(location=location)
    for term in q.split():
        items = items.filter(Q(name__icontains=term) | Q(description__icontains=term)
                             | Q(color__icontains=term) | Q(category__icontains=term))
    old = set(Item.objects.filter(location__in=LEGACY_LOCATIONS).values_list("location", flat=True))
    locations = [n for n, _, _ in LOCATIONS] + sorted(old)   # old place names appear only if a record uses them
    page = Paginator(items, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "browse.html", {
        "page": page, "qs": params.urlencode(), "kind": kind, "category": category, "location": location, "q": q,
        "categories": CATEGORIES, "locations": locations})


@login_required
def campus_map(request):
    visible = Item.objects.visible()
    by_place = {}
    for it in visible.order_by("-happened_at"):
        by_place.setdefault(it.location, []).append(it)
    places, pins = [], {}
    for n, (label, x, y) in enumerate(LOCATIONS, start=1):
        items = by_place.get(label, [])
        count = sum(1 for it in items if it.status == "open")
        places.append({"n": n, "label": label, "count": count,
                       "x": x, "y": y})
        pins[label] = [{"name": it.name, "kind": it.kind, "claimed": it.status == "claimed", "code": it.code, "url": reverse("item_detail", args=[it.pk]),
                        "when": timezone.localtime(it.happened_at).strftime("%b %d, %I:%M %p").replace(" 0", " ")}
                       for it in items[:8]] + ([{"more": len(items) - 8}] if len(items) > 8 else [])
    place = request.GET.get("place", "")
    here = visible.filter(location=place) if place else None
    return render(request, "map.html", {"places": places, "pins": pins, "place": place, "here": here,
                                        "map_w": MAP_W, "map_h": MAP_H})


@login_required
def report(request, kind):
    initial = {}
    if request.GET.get("location") in {name for name, _, _ in LOCATIONS}:   # opened from the map
        initial["location"] = request.GET["location"]
    form = ReportForm(request.POST or None, request.FILES or None, kind=kind, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.kind, item.reporter = kind, request.user
        upload = form.cleaned_data.get("photo")
        photo_bytes = shrink(upload) if upload else None
        with transaction.atomic():
            item.save()  # saving runs the matching and sends the match emails
            if photo_bytes:
                ItemPhoto.objects.create(item=item, data=photo_bytes)
        found = Match.objects.filter(lost=item) if kind == "lost" else Match.objects.filter(found=item)
        count, best = found.count(), found.aggregate(b=Max("percent"))["b"]
        if kind == "lost":
            text = f"Report saved. Your tracking code is {item.code}. "
            text += (f"We found {count} possible match(es). Best: {best}%." if count else
                     "No likely match yet. We'll email you when one appears.")
            messages.success(request, text)
            return redirect("alerts")
        messages.success(request, "Report saved. " + (
            f"It matches {count} missing-item report(s). Best: {best}%. Their owners were emailed."
            if count else "No likely match yet. The system keeps comparing new reports."))
        return redirect(FOUND_LIST)
    return render(request, "report.html", {"form": form, "kind": kind})


@login_required
def alerts(request):
    reports = Item.objects.visible().filter(kind="lost", reporter=request.user).prefetch_related("matches__found")
    visible_ids = set(Item.objects.visible().values_list("id", flat=True))
    rows = []
    for r in reports:
        shown = [m for m in r.matches.all()
                 if m.found_id in visible_ids and (m.found.status == "open" or r.status == "claimed")]
        rows.append({"report": r, "matches": shown})
    return render(request, "alerts.html", {"rows": rows})


# ---------- admin domain (OSO desk) ----------
@staff_required
def desk(request):
    found = (Item.objects.visible().filter(kind="found").select_related("reporter")
             .prefetch_related("found_matches__lost__reporter"))
    visible = Item.objects.visible()
    stats = {"on_hand": visible.filter(kind="found", status="open").count(),
             "with_owner": visible.filter(kind="found", status="open", found_matches__lost__status="open").distinct().count(),
             "missing": visible.filter(kind="lost", status="open").count(),
             "claimed": visible.filter(kind="found", status="claimed").count()}
    return render(request, "desk.html", {"found": found, "stats": stats})


@staff_required
def release(request, pk):
    item = get_object_or_404(Item, pk=pk, kind="found", status="open")
    owners = [m for m in item.found_matches.select_related("lost__reporter") if m.lost.status == "open"]
    error = ""
    if request.method == "POST":
        if not request.POST.get("verified"):
            error = "Confirm that you checked the school ID and proof of ownership."
        else:
            lost_id = request.POST.get("lost")
            item.mark_claimed()
            for m in owners:
                if str(m.lost_id) == lost_id:
                    m.lost.mark_claimed()
            messages.success(request, "Item marked as Claimed.")
            return redirect("desk")
    return render(request, "release.html", {"item": item, "owners": owners, "error": error})


@login_required
def photo(request, pk):
    row = get_object_or_404(ItemPhoto, item_id=pk)
    response = HttpResponse(bytes(row.data), content_type="image/jpeg")
    response["Cache-Control"] = "private, max-age=86400"
    return response


def google_verification(request):
    """Proves to Google Search Console that this site is ours (HTML file method)."""
    return HttpResponse("google-site-verification: google8d059df089f83660.html", content_type="text/html")


def sitemap(request):
    """Only the public pages. Everything else needs a school login, so Google cannot see it."""
    urls = [request.build_absolute_uri(reverse(n)) for n in ("home", "login", "signup")]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>'
    return HttpResponse(xml, content_type="application/xml")


def robots(request):
    """Public pages are open to search engines; only the private, login-only areas are blocked."""
    private = ["admin", "dashboard", "browse", "map", "report", "photo", "alerts", "desk"]
    lines = ["User-agent: *"] + [f"Disallow: /{p}/" for p in private]
    lines += ["", f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}", ""]
    return HttpResponse("\n".join(lines), content_type="text/plain")


# ---------- item details and "Found it" ----------
@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.visible(), pk=pk)
    mine = item.reporter_id == request.user.id
    can_report_found = item.kind == "lost" and item.status == "open" and not mine
    return render(request, "item_detail.html", {
        "item": item, "mine": mine, "can_report_found": can_report_found,
        "already": can_report_found and item.found_notices.filter(finder=request.user).exists(),
        "notice_count": item.found_notices.count() if mine else 0,
        "form": FoundItForm()})


@login_required
@require_POST
def found_it(request, pk):
    item = get_object_or_404(Item.objects.visible(), pk=pk, kind="lost", status="open")
    back = redirect("item_detail", pk=item.pk)
    if item.reporter_id == request.user.id:
        messages.error(request, "This is your own report.")
        return back
    form = FoundItForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Your message is too long (300 characters at most).")
        return back
    since = timezone.now() - timezone.timedelta(hours=1)
    if FoundNotice.objects.filter(finder=request.user, created_at__gte=since).count() >= 10:
        messages.error(request, "You've sent many notices in a short time. Please try again later.")
        return back
    notice, created = FoundNotice.objects.get_or_create(
        item=item, finder=request.user, defaults={"message": form.cleaned_data["message"].strip()})
    if not created:
        messages.info(request, "You already told the owner you found this item.")
    elif notify_found_it(notice):
        messages.success(request, f"Thank you! We emailed the owner. They will contact you at {request.user.email}.")
    else:
        messages.warning(request, "We saved your notice, but the email could not be sent. "
                                  f"Please bring the item to the {settings.DESK_NAME} too.")
    return back
