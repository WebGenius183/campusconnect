from django import forms
from django.core.exceptions import ValidationError

from .models import Post
import os

from .text import MAX_HASHTAGS, extract_hashtags

MAX_IMAGES = 4
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_VIDEO_EXTENSIONS = {'.mp4', '.mov', '.webm'}
MAX_VIDEO_BYTES = 30 * 1024 *1024 #30MB 

def looks_like_video(f):
    """Check the first bytes of the file, not just its name."""
    head = f.read(16)
    f.seek(0)
    if head[4:8] == b"ftyp":              # MP4 / MOV
        return True
    if head[:4] == b"\x1a\x45\xdf\xa3":   # WebM / Matroska
        return True
    return False

class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            cleaned = [single_clean(item, initial) for item in data]
        else:
            cleaned = [single_clean(data, initial)]
        return [item for item in cleaned if item]


class BasePostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "What's happening on campus?"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["body"].required = False

    def clean_body(self):
            body = self.cleaned_data.get("body", "")
            if len(extract_hashtags(body)) > MAX_HASHTAGS:
                raise ValidationError(f"Use up to {MAX_HASHTAGS} hashtags per post.")
            return body


class PostEditForm(BasePostForm):
    """Editing: text only. A post can't be edited down to nothing."""

    def clean(self):
        cleaned = super().clean()
        body = (cleaned.get("body") or "").strip()
        has_media = bool(self.instance.pk) and self.instance.media.exists()
        if not body and not has_media:
            raise ValidationError("A post can't be empty.")
        return cleaned


class PostForm(BasePostForm):
    """Creating posts and replies: text plus photos OR one video."""

    images = MultipleImageField(required=False)
    video = forms.FileField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["images"].widget.attrs.update({"accept": "image/*"})

    def clean_images(self):
        files = self.cleaned_data.get("images", [])
        if len(files) > MAX_IMAGES:
            raise ValidationError(f"You can attach up to {MAX_IMAGES} images.")
        for f in files:
            if f.size > MAX_IMAGE_BYTES:
                raise ValidationError(f"{f.name} is larger than 5 MB.")
        return files

    def clean_video(self):
        f = self.cleaned_data.get("video")
        if not f:
            return None
        if os.path.splitext(f.name)[1].lower() not in ALLOWED_VIDEO_EXTENSIONS:
            raise ValidationError("Videos must be MP4, MOV or WebM.")
        if f.size > MAX_VIDEO_BYTES:
            raise ValidationError("Videos can be up to 30 MB.")
        if not looks_like_video(f):
            raise ValidationError("That file doesn't look like a video.")
        return f

    def clean(self):
        cleaned = super().clean()
        images = cleaned.get("images") or []
        video = cleaned.get("video")
        body = (cleaned.get("body") or "").strip()

        if images and video:
            raise ValidationError("Attach photos or a video, not both.")
        if not body and not images and not video:
            raise ValidationError("Write something, or attach a photo or video.")
        return cleaned