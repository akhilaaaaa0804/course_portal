from django import forms
from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['code', 'title', 'instructor', 'category', 'credits', 'seat_limit', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_credits(self):
        credits = self.cleaned_data.get('credits')
        if credits is not None and (credits < 1 or credits > 6):
            raise forms.ValidationError("Credits must be between 1 and 6.")
        return credits

    def clean_seat_limit(self):
        seats = self.cleaned_data.get('seat_limit')
        if seats is not None and seats < 1:
            raise forms.ValidationError("Seat limit must be at least 1.")
        return seats