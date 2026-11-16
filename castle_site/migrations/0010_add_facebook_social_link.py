from django.db import migrations

FACEBOOK = {
    'name': 'Facebook',
    'icon_class': 'fab fa-facebook-f',
    'link': 'https://www.facebook.com/share/19wPocG3gD/?mibextid=wwXIfr',
}


def add_facebook(apps, schema_editor):
    SocialMediaLink = apps.get_model('castle_site', 'SocialMediaLink')
    # Leave an existing Facebook entry alone so a link edited in the admin is kept.
    if not SocialMediaLink.objects.filter(name__iexact=FACEBOOK['name']).exists():
        SocialMediaLink.objects.create(**FACEBOOK)


def remove_facebook(apps, schema_editor):
    SocialMediaLink = apps.get_model('castle_site', 'SocialMediaLink')
    SocialMediaLink.objects.filter(name=FACEBOOK['name'], link=FACEBOOK['link']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('castle_site', '0009_delete_clientpayment_delete_paymentaccount'),
    ]

    operations = [
        migrations.RunPython(add_facebook, remove_facebook),
    ]
