"""
Default InSync legal copy (used when DB rows are missing). Edit live content in Admin → InSync Legal Pages.
"""

DEFAULT_INSYNC_LEGAL_PAGES = [
    {
        'slug': 'privacy',
        'title': 'Privacy Policy',
        'footer_label': 'Privacy',
        'seo_title': 'Privacy Policy | InSync',
        'meta_description': 'How DASCAIN Pte. Ltd. handles personal data when you use the InSync Learning Intelligence Platform.',
        'show_in_footer': True,
        'is_active': True,
        'order': 1,
        'body_html': '',
        'sections': [
            {
                'heading': 'Scope',
                'body': 'This policy applies to the InSync website, product demos, and platform services operated by DASCAIN Pte. Ltd. [Legal text to be provided — reviewed by counsel.]',
            },
            {
                'heading': 'What we collect',
                'body': 'Account details, learning activity, assessment responses, and support communications. [Legal text to be provided.]',
            },
            {
                'heading': 'How we use data',
                'body': 'To deliver the platform, improve learning analytics, provide support, and meet legal obligations. [Legal text to be provided.]',
            },
            {
                'heading': 'Your rights',
                'body': 'You may request access, correction, or deletion subject to applicable law. Contact Connect@dascain.com. [Legal text to be provided.]',
            },
        ],
    },
    {
        'slug': 'cookies',
        'title': 'Cookie Policy',
        'footer_label': 'Cookies',
        'seo_title': 'Cookie Policy | InSync',
        'meta_description': 'How InSync uses cookies and similar technologies.',
        'show_in_footer': True,
        'is_active': True,
        'order': 2,
        'body_html': '',
        'sections': [
            {
                'heading': 'What cookies we use',
                'body': 'Essential session and security cookies for login and platform function. [Legal text to be provided.]',
            },
            {
                'heading': 'Analytics',
                'body': 'Optional analytics cookies may be used to understand product usage. [Legal text to be provided.]',
            },
            {
                'heading': 'Managing preferences',
                'body': 'You can control optional cookies through your browser settings. [Legal text to be provided.]',
            },
        ],
    },
    {
        'slug': 'terms',
        'title': 'Terms of Use',
        'footer_label': 'Terms',
        'seo_title': 'Terms of Use | InSync',
        'meta_description': 'Terms governing use of the InSync Learning Intelligence Platform.',
        'show_in_footer': True,
        'is_active': True,
        'order': 3,
        'body_html': '',
        'sections': [
            {
                'heading': 'Use of InSync',
                'body': 'InSync is provided for authorised educational and institutional use. [Legal text to be provided.]',
            },
            {
                'heading': 'Intellectual property',
                'body': 'Platform content, software, and branding remain the property of DASCAIN Pte. Ltd. and its licensors. [Legal text to be provided.]',
            },
            {
                'heading': 'No professional advice',
                'body': 'InSync does not provide legal, regulatory, or academic certification. [Legal text to be provided.]',
            },
            {
                'heading': 'Limitation of liability',
                'body': '[Legal text to be provided — reviewed by counsel.]',
            },
            {
                'heading': 'Governing law',
                'body': '[Legal text to be provided — reviewed by counsel.]',
            },
        ],
    },
]