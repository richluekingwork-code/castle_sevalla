from django import forms
from django.contrib import admin, messages
from django.core.validators import FileExtensionValidator
from django.db.models import Count, Max
from django.utils.html import format_html

from .models import (
    HeroImages, Services, Projects, ProjectImage, Stat, ClientTestimonial,
    Team, PartnersAndSponsors, BackgroundImg, Our_Mission_Vision_Statement,
    BlogNews_Updates, ContactInfo, Group, WebsiteLogo, WebsiteTitle,
    NavContent, MenuItem, SubMenuItem, CompanyResource,
    ClientType, ClientSector, Next_Event, Gallery, VideoFrame,
    FAQ, ContactFormEntry, ContactMessage, Subscriber,
    VideoUpload, CompanyHighlight, SocialMediaLink
)

# Admin Site Customization
admin.site.site_header = "Castle General Group Admin"
admin.site.site_title = "Castle CMS"
admin.site.index_title = "Welcome to Castle General Group Management"

# Register your models here.

@admin.register(HeroImages)
class HeroImagesAdmin(admin.ModelAdmin):
    list_display = ('hero_title', 'submitted_at')

@admin.register(Services)
class ServicesAdmin(admin.ModelAdmin):
    list_display = ('title', 'group', 'date')
    list_filter = ('group',)

class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 0
    fields = ('preview', 'image', 'caption', 'order')
    readonly_fields = ('preview',)

    @admin.display(description='Preview')
    def preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" alt="" style="height:70px;width:100px;object-fit:cover;border-radius:4px;">',
                obj.image.url,
            )
        return ''


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """An image field that accepts several files and validates each one."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleImageInput(attrs={'accept': 'image/jpeg,image/png,image/gif'}))
        kwargs.setdefault('validators', [FileExtensionValidator(['jpg', 'jpeg', 'png', 'gif'])])
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data]
        files = [f for f in files if f]
        if not files:
            if self.required:
                raise forms.ValidationError(self.error_messages['required'], code='required')
            return []
        cleaned, errors = [], []
        for f in files:
            try:
                cleaned.append(super().clean(f, initial))
            except forms.ValidationError as exc:
                errors.extend(f'{f.name}: {message}' for message in exc.messages)
        if errors:
            raise forms.ValidationError(errors)
        return cleaned


class ProjectsAdminForm(forms.ModelForm):
    bulk_images = MultipleImageField(
        required=False,
        label='Upload gallery images',
        help_text=(
            'Select several photos at once (hold Ctrl, or press Ctrl+A in the file window to pick '
            'a whole folder). Each one is added to this project\'s gallery when you click Save. '
            'JPG, PNG or GIF.'
        ),
    )

    class Meta:
        model = Projects
        fields = '__all__'


@admin.register(Projects)
class ProjectsAdmin(admin.ModelAdmin):
    form = ProjectsAdminForm
    list_display = ('title', 'group', 'image_count', 'created_at')
    list_filter = ('group',)
    inlines = [ProjectImageInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_image_count=Count('gallery_images'))

    @admin.display(description='Images', ordering='_image_count')
    def image_count(self, obj):
        return obj._image_count

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        files = form.cleaned_data.get('bulk_images') or []
        if not files:
            return
        project = form.instance
        next_order = (project.gallery_images.aggregate(m=Max('order'))['m'] or 0) + 1
        for position, image in enumerate(files):
            ProjectImage.objects.create(project=project, image=image, order=next_order + position)
        self.message_user(
            request,
            f'{len(files)} image{"s" if len(files) != 1 else ""} added to the gallery of "{project.title}".',
            messages.SUCCESS,
        )

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('fullname', 'title', 'created')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'message')

@admin.register(ContactFormEntry)
class ContactFormEntryAdmin(admin.ModelAdmin):
    list_display = ('subject', 'email', 'phone', 'submitted_at')

# Simple Registrations
admin.site.register(Stat)
admin.site.register(ClientTestimonial)
admin.site.register(PartnersAndSponsors)
admin.site.register(BackgroundImg)
admin.site.register(Our_Mission_Vision_Statement)
admin.site.register(BlogNews_Updates)
admin.site.register(ContactInfo)
admin.site.register(Group)
admin.site.register(WebsiteLogo)
admin.site.register(WebsiteTitle)
admin.site.register(NavContent)
admin.site.register(MenuItem)
admin.site.register(SubMenuItem)
admin.site.register(CompanyResource)
admin.site.register(ClientType)
admin.site.register(ClientSector)
admin.site.register(Next_Event)
admin.site.register(Gallery)
admin.site.register(VideoFrame)
admin.site.register(FAQ)
admin.site.register(Subscriber)
admin.site.register(VideoUpload)
admin.site.register(CompanyHighlight)
admin.site.register(SocialMediaLink)