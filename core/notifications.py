import logging

from django.conf import settings
from django.core.mail import EmailMessage, send_mail
from django.urls import reverse

log = logging.getLogger(__name__)


def _send(user, subject, body):
    try:
        send_mail(subject, body, None, [user.email], fail_silently=False)
    except Exception:  # a mail problem must never break sign-up, login or posting
        log.exception("Could not email %s", user.email)


def _name(user):
    return user.first_name or "there"


def send_welcome(user):
    _send(user, "Welcome to CampusFind",
          f"Hi {_name(user)},\n\nYour CampusFind account is ready. Report a missing item and we'll "
          "email you when a possible match is registered.\n\n- CampusFind")


def send_login_notice(user):
    _send(user, "New sign-in to CampusFind",
          f"Hi {_name(user)},\n\nYour account ({user.email}) just signed in to CampusFind. "
          "If this wasn't you, change your password.\n\n- CampusFind")


def notify_match(match):
    lost, found = match.lost, match.found
    _send(lost.reporter, f"Possible match for your missing {lost.name} ({match.percent}%)",
          f"Hi {_name(lost.reporter)},\n\nA found item may be yours: \"{found.name}\", found at "
          f"{found.location}.\nCompatibility: {match.percent}% ({', '.join(match.reasons)})\n\n"
          f"Compare photos here: {getattr(settings, 'SITE_URL', '')}{reverse('alerts')}\n"
          f"To claim it, visit the {settings.DESK_NAME}. Bring your school ID and describe a unique detail.\n"
          f"Your tracking code: {lost.code}\n\n- CampusFind")


def notify_found_it(notice):
    """Email the person who posted a missing-item report that someone says they found it."""
    item, finder = notice.item, notice.finder
    note = f"\nMessage from {finder.first_name or 'the finder'}:\n\"{notice.message}\"\n" if notice.message else ""
    try:
        EmailMessage(
            f"Someone says they found your missing {item.name}",
            f"Hi {_name(item.reporter)},\n\n{finder.first_name or 'A student'} ({finder.email}) pressed \"Found it\" on your "
            f"missing-item report: \"{item.name}\" (tracking code {item.code}).\n{note}\n"
            f"Just reply to this email to reach them. Please meet in a public place on campus, or arrange to pick it up "
            f"at the {settings.DESK_NAME} when it is open, and bring your school ID.\n"
            f"Once you have your item, please let the {settings.DESK_NAME} know so the report can be closed.\n\n- CampusFind",
            None, [item.reporter.email], reply_to=[finder.email]).send(fail_silently=False)
        return True
    except Exception:
        log.exception("Could not email %s", item.reporter.email)
        return False
