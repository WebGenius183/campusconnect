from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Profile, User

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

MAX_AVATAR_BYTES = 3 * 1024 * 1024  # 3 MB


class ProfileForm(forms.ModelForm):
    remove_avatar = forms.BooleanField(required=False, label="Remove current photo")

    class Meta:
        model = Profile
        fields = ["display_name", "bio", "avatar", "university", "department"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3}),
            "avatar": forms.FileInput(
                attrs={"accept": "image/*", "class": "avatar-file-input"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["university"].required = False
        self.fields["university"].empty_label = "Select your university"

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if avatar and hasattr(avatar, "content_type") and avatar.size > MAX_AVATAR_BYTES:
            raise ValidationError("Profile photos can be up to 2 MB.")
        return avatar

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.cleaned_data.get("remove_avatar") and not self.files.get("avatar"):
            profile.avatar = ""
        if commit:
            profile.save()
        return profile