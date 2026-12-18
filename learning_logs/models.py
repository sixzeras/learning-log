from django.conf import settings
from django.db import models

class Topic(models.Model):
    text = models.CharField("Название темы", max_length=160)
    date_added = models.DateTimeField("Создана", auto_now_add=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="topics")

    class Meta:
        ordering = ["-date_added", "-pk"]
        verbose_name = "тема"
        verbose_name_plural = "темы"

    def __str__(self):
        return self.text

class Entry(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="entries")
    text = models.TextField("Текст записи", max_length=18000)
    date_added = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        ordering = ["-date_added", "-pk"]
        verbose_name = "запись"
        verbose_name_plural = "записи"

    def __str__(self):
        return self.text[:60]
