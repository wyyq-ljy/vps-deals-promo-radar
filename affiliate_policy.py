"""Phase A: disclosures. No affiliate URLs are installed by this module."""
LEGAL_PAGES = {
    'privacy/': ('Privacy Policy', 'Privacy practices at Made by Yong.'),
    'terms/': ('Terms of Use', 'Terms for using the website.'),
    'disclaimer/': ('Disclaimer & Affiliate Disclosure', 'Editorial and affiliate disclosure.'),
    'contact/': ('Contact', 'Contact Made by Yong.'),
    'about/': ('About & Methodology', 'How VPS quotes are verified and ranked.'),
}
def disclosure():
    return ('<aside class="affiliate-disclosure"><strong>Disclosure:</strong> '
            'This page may contain affiliate links. If you buy through them, we may earn a commission at no extra cost to you. '
            'Prices are verified against each provider\'s official page — '
            '<a href="/about">see how we verify</a>. '
            'No approved affiliate links have been added to this version.</aside>')
