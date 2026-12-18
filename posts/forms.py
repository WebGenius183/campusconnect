from django import  forms
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["body"]
        widgets = {
            'body': forms.Textarea(
                attrs={'rows':  3, "placeholder": "what's happening on campus?"}
            ),
        }