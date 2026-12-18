from django import forms
from .models import Entry, Topic

class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ("text",)
        widgets = {"text": forms.TextInput(attrs={"class": "form-control", "placeholder": "Например, основы Django", "autofocus": True})}

class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ("text",)
        widgets = {"text": forms.Textarea(attrs={"class": "form-control", "rows": 9,
                   "placeholder": "Что я узнал сегодня? Какие вопросы остались?", "autofocus": True})}
