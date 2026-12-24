import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .forms import ContactForm
from .recaptcha import verify_recaptcha

logger = logging.getLogger(__name__)

PROJECTS = [
    {
        'name': 'EdNoKa',
        'kind': _('Game'),
        'status': _('Released'),
        'blurb': _('Five mini-games where correct answers power the play. 36 quizzes for ages 8 to 11.'),
        'url': 'https://ednoka.com',
        'link_label': _('Site'),
        # Main release first: the template styles the first store as primary.
        'stores': [
            {'label': 'Google Play', 'url': 'https://play.google.com/store/apps/details?id=com.edouardmurat.games.ednoka'},
            {'label': 'Steam', 'url': 'https://store.steampowered.com/app/3256100/'},
        ],
        'image': 'core/projects/ednoka.jpg',
    },
    {
        'name': _('Garmin watch games'),
        'kind': _('Game'),
        'status': _('Released'),
        'blurb': _('Three small games for your wrist: a goat on a cliff, a medieval trading house run by your steps, and a ski resort that grows with your sleep and workouts.'),
        'url': 'https://apps.garmin.com/developer/78c67dc6-f869-4fe9-a52e-b2071c6e9dde/apps',
        'link_label': 'Connect IQ',
        # The buttons name games, not stores: no 'Available on' label.
        'stores_are_games': True,
        'stores': [
            {'label': 'Goat Day', 'url': 'https://apps.garmin.com/apps/ac1033bc-7176-4138-ab84-ddcd52a87c1d'},
            {'label': 'Countinghouse', 'url': 'https://apps.garmin.com/apps/dfafc322-d928-4f1c-8692-86a8caf0352e'},
            {'label': 'First Chair', 'url': 'https://apps.garmin.com/apps/121d81ae-4b60-4035-a7a2-648d742698bf'},
        ],
        'image': 'core/projects/garmin.png',
    },
    {
        'name': 'Zenith Caller',
        'kind': _('App'),
        'status': _('In development'),
        'blurb': _('A voice coach for Apex Legends. It watches your match and calls the play out loud while you play.'),
        'url': 'https://zenithcaller.com',
        'link_label': _('Site'),
        'image': 'core/projects/zenith-caller.svg',
    },
    {
        'name': 'ThirdAngle',
        'kind': _('Game assets'),
        'status': _('Released'),
        'blurb': _('Isometric pixel art for game makers: 28 room packs, plus full game kits for Godot and Unity.'),
        'url': 'https://thirdangle.itch.io',
        'link_label': 'itch.io',
        'image': 'core/projects/thirdangle.png',
    },
    {
        'name': 'GodotHire',
        'kind': _('Job board'),
        'status': _('Live'),
        'blurb': _('A job board for the Godot game engine community, connecting studios with Godot developers.'),
        'url': 'https://godothire.com',
        'link_label': _('Site'),
        'image': 'core/projects/godothire.svg',
    },
    {
        'name': 'It Shall Pass',
        'kind': _('Game'),
        'status': _('In development'),
        'blurb': _('A meditation game. You sit still in a neon city for about an hour, then press one key at just the right moment.'),
        'url': '',
        'link_label': '',
        'image': 'core/projects/it-shall-pass.svg',
    },
]

SOCIALS = [
    {'label': 'Bluesky', 'url': 'https://bsky.app/profile/playworksnorth.com'},
    {'label': 'itch.io', 'url': 'https://playworksnorth.itch.io'},
    {'label': 'GitHub', 'url': 'https://github.com/playworksnorth'},
]

CONTACT_EMAIL = 'contact@playworksnorth.com'


def home(request):
    return render(request, 'core/home.html', {
        'projects': PROJECTS,
        'socials': SOCIALS,
        'contact_email': CONTACT_EMAIL,
        'form': ContactForm(),
        'recaptcha_site_key': settings.RECAPTCHA_SITE_KEY,
    })


def contact_submit(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            token = request.POST.get('g-recaptcha-response', '')
            if verify_recaptcha(token, request.META.get('REMOTE_ADDR')):
                try:
                    EmailMessage(
                        subject=_('New message from %(name)s via playworksnorth.com') % {'name': form.cleaned_data['name']},
                        body='From: %s <%s>\n\n%s' % (
                            form.cleaned_data['name'],
                            form.cleaned_data['email'],
                            form.cleaned_data['message'],
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        to=[settings.CONTACT_RECIPIENT_EMAIL],
                        reply_to=[form.cleaned_data['email']],
                    ).send()
                    messages.success(request, _('Thanks, your message is on its way.'))
                except Exception:
                    logger.exception('Failed to send contact form email')
                    messages.error(request, _('Something went wrong sending your message. Please try again shortly.'))
            else:
                messages.error(request, _('The captcha check failed. Please try again.'))
        else:
            messages.error(request, _('Please fill in every field and try again.'))
    return redirect(f"{reverse('core:home')}#contact")
