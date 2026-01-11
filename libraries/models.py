from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

# Create your models here.

class Book(models.Model):
    GENRE_CHOICES = [
        ('Fiction', 'Fiction'),
        ('Non-Fiction', 'Non-Fiction'),
        ('Mystery', 'Mystery'),
        ('Science', 'Science'),
        ('Biography', 'Biography'),
        ('Love','Love')
    ]

    title = models.CharField(max_length=100)
    author = models.CharField(max_length=100)
    isbn = models.IntegerField( unique=True, null=True, blank=True)
    published_date = models.DateField(null=True, blank=True)
    genre = models.CharField( max_length=20,choices=GENRE_CHOICES )
    is_available = models.BooleanField(default=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def clean(self):
        # Validate that published_date is not in the future
        if self.published_date and self.published_date > timezone.now().date():
            raise ValidationError("Published date cannot be in the future.")

    def save(self, *args, **kwargs):
        self.full_clean()  # Run validation before saving
        super().save(*args, **kwargs)


    def __str__(self):
        return self.title
