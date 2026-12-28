from django import  forms
from .models import Post
from  django.core.exceptions import ValidationError

MAX_IMAGES = 4
MAX_IMAGE_BYTES = 5 * 1024 * 1020 #that should be 5mb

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


class PostEditForm(forms.ModelForm):
    """Used for editing: text only."""

    class Meta:
        model = Post
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "What's happening on campus?"}
            ),
        }


class PostForm(PostEditForm):
    """Used for creating posts and replies: text plus images."""

    images = MultipleImageField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["body"].required = False
        self.fields["images"].widget.attrs.update({"accept": "image/*"})

    def clean_images(self):
        files = self.cleaned_data.get("images", [])
        if len(files) > MAX_IMAGES:
            raise ValidationError(f"You can attach up to {MAX_IMAGES} images.")
        for f in files:
            if f.size > MAX_IMAGE_BYTES:
                raise ValidationError(f"{f.name} is larger than 5 MB.")
        return files

    def clean(self):
        cleaned = super().clean()
        body = (cleaned.get("body") or "").strip()
        if not body and not cleaned.get("images"):
            raise ValidationError("Write something or attach an image.")
        return cleaned