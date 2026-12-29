from django.db import models
from django.urls import reverse
from django.utils import timezone
import uuid


class Investigation(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=200)
    organization = models.CharField(max_length=200)
    target_domain = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    scope = models.TextField(blank=True)
    authorization_notes = models.TextField(blank=True)
    assessed_at = models.DateTimeField(default=timezone.now, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('investigation_workspace', args=[self.public_id])


class Category(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class ChecklistItem(models.Model):
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name


class CollectedData(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('not_applicable', 'Not Applicable'),
    ]
    CONFIDENCE_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='collected_data')
    checklist_item = models.ForeignKey(ChecklistItem, on_delete=models.CASCADE, related_name='collected_data')
    collected_value = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    confidence = models.CharField(max_length=10, choices=CONFIDENCE_CHOICES, default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['checklist_item__display_order']
        unique_together = ('investigation', 'checklist_item')


class Evidence(models.Model):
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='evidence')
    collected_data = models.ForeignKey(CollectedData, on_delete=models.CASCADE, null=True, blank=True, related_name='evidence')
    file = models.FileField(upload_to='evidence/%Y/%m/')
    description = models.CharField(max_length=300)
    source_url = models.URLField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.description


class Finding(models.Model):
    SEVERITY_CHOICES = [
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('informational', 'Informational'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('confirmed', 'Confirmed'),
        ('resolved', 'Resolved'),
        ('false_positive', 'False Positive'),
    ]

    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='findings')
    title = models.CharField(max_length=250)
    description = models.TextField()
    affected_asset = models.CharField(max_length=255, blank=True)
    evidence = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    impact = models.TextField(blank=True)
    likelihood = models.CharField(max_length=100, blank=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='informational')
    recommendation = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Report(models.Model):
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='reports')
    title = models.CharField(max_length=250)
    pdf_file = models.FileField(upload_to='reports/', blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['-generated_at']
