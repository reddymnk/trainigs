from django.db import models
from django.utils import timezone
from datetime import date
from django.contrib.auth.models import User   # 👈 add this line

class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('on_hold', 'On Hold'),
        ('closed', 'Closed'),
        ('scheduled', 'Scheduled'),
    ]

    sr_number = models.CharField(max_length=15, primary_key=True, unique=True, verbose_name="SR NO")
    summary = models.CharField(max_length=255)
    sr_assigned_date = models.DateField()
    scheduled_date = models.DateField(null=True, blank=True)
    expected_complete_date = models.DateField(null=True, blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    comments = models.TextField(blank=True, verbose_name="Comments for DSM discussion")
    status_of_schedule = models.CharField(max_length=100, verbose_name="Status of the SR/Schedule")
    crq = models.CharField(max_length=15, blank=True, verbose_name="CRQ if any")
    priority = models.CharField(
        max_length=50,
        choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')],
        default='Medium'
    )
    status = models.CharField(
        max_length=50,
        choices=[('Open', 'Open'), ('In Progress', 'In Progress'), ('Closed', 'Closed'), ('scheduled', 'Scheduled'), ('Pending', 'Pending'),],
        default='Open'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def business_days_since_created(self):
        delta = date.today() - self.sr_assigned_date
        return delta.days

    def __str__(self):
        return f"SR NO{self.sr_number} - {self.summary}"