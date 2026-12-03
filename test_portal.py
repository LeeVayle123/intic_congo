import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'INTIC_HUB.settings')
django.setup()
from django.test import Client
from django.urls import reverse

client = Client()
# GET portal page
resp = client.get(reverse('administration:portal'))
print('GET portal status', resp.status_code)
# POST correct credentials
post_data = {'portal_user': 'INTICONGO', 'portal_pass': 'intic_congo2026'}
resp = client.post(reverse('administration:portal'), data=post_data, follow=True)
print('POST portal final URL', resp.request['PATH_INFO'])
print('POST portal final status', resp.status_code)
# Check if we are on dashboard
print('Is dashboard?', resp.resolver_match.url_name == 'dashboard')
