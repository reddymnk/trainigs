import django_filters
from django.contrib.auth.models import User
from .models import ServiceRequest


class ServiceRequestFilter(django_filters.FilterSet):
    assigned_to = django_filters.ChoiceFilter(
        field_name='assigned_to',
        label="Assigned To"
    )

    class Meta:
        model = ServiceRequest
        fields = ['sr_number', 'sr_assigned_date', 'status', 'priority', 'assigned_to']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Populate dropdown choices dynamically from ServiceRequest.assigned_to
        self.filters['assigned_to'].extra['choices'] = [
            (user.id, user.get_full_name() or user.username)
            for user in User.objects.filter(
                id__in=ServiceRequest.objects.values_list('assigned_to', flat=True)
            )
        ]