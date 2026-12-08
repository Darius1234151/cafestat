from django import forms

class UploadForm(forms.Form):
    csv_file = forms.FileField(label="Тапсырыстар CSV файлы")

    def clean_csv_file(self):
        f = self.cleaned_data["csv_file"]
        # Тек .csv кеңейтімін қабылдау
        if not f.name.lower().endswith(".csv"):
            raise forms.ValidationError("Тек .csv кеңейтімді файл қабылданады.")
        # Файл көлемін 2 МБ-пен шектеу
        if f.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Файл көлемі 2 МБ-тан аспауы тиіс.")
        return f