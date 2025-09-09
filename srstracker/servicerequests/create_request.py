from django.shortcuts import render, redirect
from .forms import ServiceRequestForm
from .models import ServiceRequest

def create_request(request):
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('request_list')  # After saving, go back to list
    else:
        form = ServiceRequestForm()
    return render(request, 'servicerequests/create_request.html', {'form': form})
