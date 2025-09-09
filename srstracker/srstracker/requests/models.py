from django.db import models
from datetime import date

class ServiceRequest(models.Model):
    sr_number = models.CharField("SR NO", max_length=50, unique=True)
    summary = models.CharField("Summary", max_length=255)
    sr_assigned_date = models.DateField("SR Assigned Date")
    scheduled_date = models.DateField("Scheduled Date", null=True, blank=True)
    expected_complete_date = models.DateField("Expected Complete Date", null=True, blank=True)
    assigned_to = models.CharField("Assigned To", max_length=100)
    comments_dsm = models.TextField("Comments for DSM discussion", blank=True)
    status_schedule = models.CharField("Status of the SR/Schedule", max_length=100)
    crq = models.CharField("CRQ if any", max_length=100, blank=True, null=True)
    priority = models.CharField("Priority", max_length=20, choices=[("Low","Low"),("Medium","Medium"),("High","High")])
    status = models.CharField("Status", max_length=50)

    def business_days_since_created(self):
        delta = date.today() - self.sr_assigned_date
        return delta.days

    def __str__(self):
        return f"{self.sr_number} - {self.summary}"
