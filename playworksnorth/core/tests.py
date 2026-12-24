from django.test import TestCase


class LanguageSwitchTests(TestCase):
    """The default language is unprefixed, so the URL prefix alone decides the
    language. The switcher must therefore link to the translated URL of the
    page rather than post to set_language, which cannot translate /fr/ back to
    / (it resolves the path under the active language, EN, where /fr/ does not
    exist)."""

    def test_english_page_links_to_french(self):
        r = self.client.get('/')
        self.assertContains(r, '<html lang="en"')
        self.assertContains(r, 'hreflang="fr" href="/fr/"')

    def test_french_page_links_back_to_english(self):
        r = self.client.get('/fr/')
        self.assertContains(r, '<html lang="fr"')
        self.assertContains(r, 'hreflang="en" href="/"')

    def test_following_the_english_link_serves_english(self):
        r = self.client.get('/', HTTP_ACCEPT_LANGUAGE='fr', HTTP_COOKIE='django_language=fr')
        self.assertContains(r, '<html lang="en"')


class CopyrightLineTests(TestCase):
    """The footer names the copyright holder by the trade name registered with
    the Registraire des entreprises du Québec, which has a French form and an
    English version, so each language gets its own. The brand in the header
    stays plain Playworks North."""

    def test_english_footer_uses_registered_english_name(self):
        r = self.client.get('/')
        self.assertContains(r, 'Playworks North Studio, Montreal.')

    def test_french_footer_uses_registered_french_name(self):
        r = self.client.get('/fr/')
        self.assertContains(r, 'Studio Playworks North, Montréal.')


class FrenchCatalogTests(TestCase):
    """Every project card string must have a French translation. The GodotHire
    card shipped in English on /fr/ for two months because its strings were
    never added to the catalog."""

    def test_every_project_card_is_translated(self):
        from django.utils import translation
        from .views import PROJECTS
        for p in PROJECTS:
            for key in ('kind', 'status', 'blurb'):
                with translation.override('en'):
                    english = str(p[key])
                with translation.override('fr'):
                    french = str(p[key])
                self.assertNotEqual(french, english, f"{p['name']} {key} has no French translation")


class SocialLinkTests(TestCase):
    def test_bluesky_links_to_the_domain_handle(self):
        r = self.client.get('/')
        self.assertContains(r, 'https://bsky.app/profile/playworksnorth.com"')
        self.assertNotContains(r, 'playworksnorth.bsky.social')


class EdNoKaCardTests(TestCase):
    """The card opens ednoka.com and names both releases, Google Play first
    because it is the main one."""

    PLAY = 'https://play.google.com/store/apps/details?id=com.edouardmurat.games.ednoka'
    STEAM = 'https://store.steampowered.com/app/3256100/'

    def test_card_links_to_the_website(self):
        for path in ('/', '/fr/'):
            self.assertContains(self.client.get(path), '<a href="https://ednoka.com" rel="noopener">EdNoKa</a>')

    def test_both_stores_are_linked_with_google_play_first(self):
        for path in ('/', '/fr/'):
            html = self.client.get(path).content.decode()
            self.assertIn(f'href="{self.PLAY}"', html)
            self.assertIn(f'href="{self.STEAM}"', html)
            self.assertLess(html.index(self.PLAY), html.index(self.STEAM))

    def test_stores_label_is_translated(self):
        self.assertContains(self.client.get('/fr/'), 'Disponible sur')


class GarminCardTests(TestCase):
    """One card for the three watch games, right after EdNoKa."""

    def test_card_follows_ednoka_and_links_each_game(self):
        for path, title in (('/', 'Garmin watch games'), ('/fr/', 'Jeux pour montres Garmin')):
            html = self.client.get(path).content.decode()
            self.assertLess(html.index('>EdNoKa</a>'), html.index(title))
            self.assertLess(html.index(title), html.index('>Zenith Caller</a>'))
            for app in ('ac1033bc-7176-4138-ab84-ddcd52a87c1d', 'dfafc322-d928-4f1c-8692-86a8caf0352e',
                        '121d81ae-4b60-4035-a7a2-648d742698bf'):
                self.assertIn(f'href="https://apps.garmin.com/apps/{app}"', html)

    def test_available_on_label_is_only_on_ednoka(self):
        self.assertContains(self.client.get('/'), 'Available on', count=1)


class ProjectOrderTests(TestCase):
    """Eddy's order (2026-12-24): EdNoKa is the focus, Zenith Caller is last,
    It Shall Pass is off the site."""

    def test_order(self):
        from .views import PROJECTS
        self.assertEqual([str(p['name']) for p in PROJECTS],
                         ['EdNoKa', 'GodotHire', 'ThirdAngle', 'Garmin watch games', 'Zenith Caller'])

    def test_only_ednoka_is_featured(self):
        from .views import PROJECTS
        self.assertEqual([p['name'] for p in PROJECTS if p.get('featured')], ['EdNoKa'])
        self.assertContains(self.client.get('/'), '<li class="featured">', count=1)

    def test_it_shall_pass_is_gone(self):
        for path in ('/', '/fr/'):
            self.assertNotContains(self.client.get(path), 'It Shall Pass')
