import csv
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side
from openpyxl.worksheet.filters import AutoFilter
from django.shortcuts import render, redirect, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.http import HttpResponse, HttpResponseForbidden, Http404
from django.contrib import messages
import pandas as pd
from .forms import ServiceRequestForm, UserRegisterForm   # 👈 this is required!
from .forms import UploadExcelForm   # ✅ use your actual form name
from .models import ServiceRequest
from django.contrib import admin
from .filters import ServiceRequestFilter


@login_required
def request_list(request):
    if request.user.is_staff:  
        # Staff can see all SRs
        queryset = ServiceRequest.objects.all().order_by("-sr_assigned_date")
    else:
        # Normal users only see SRs assigned to them
        queryset = ServiceRequest.objects.filter(assigned_to=request.user).order_by("-sr_assigned_date")

    filter = ServiceRequestFilter(request.GET, queryset=queryset)

    return render(
        request,
        "servicerequests/request_list.html",
        {"filter": filter}
    )



@login_required
def create_request(request):
    # Only staff can access this
    if not request.user.is_staff:
        return HttpResponseForbidden("🚫 You are not allowed to create service requests.")

    if request.method == "POST":
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("request_list")
    else:
        form = ServiceRequestForm()

    return render(request, "servicerequests/create_request.html", {"form": form})



@login_required
def export_csv(request):
    # Staff gets all SRs, user gets only their own
    if request.user.is_staff:
        qs = ServiceRequest.objects.all()
    else:
        qs = ServiceRequest.objects.filter(assigned_to=request.user)

    # Apply filters
    filterset = ServiceRequestFilter(request.GET, queryset=qs)
    queryset = filterset.qs  

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="service_requests.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'SR NO', 'Summary', 'SR Assigned Date', 'Scheduled Date',
        'Expected Complete Date', 'Assigned To', 'Comments',
        'Status of the SR/Schedule', 'CRQ', 'Priority', 'Status',
        'Business Days Since Created'
    ])

    for req in queryset:
        writer.writerow([
            req.sr_number,
            req.summary,
            req.sr_assigned_date,
            req.scheduled_date,
            req.expected_complete_date,
            req.assigned_to,
            req.comments,
            req.status_of_schedule,
            req.crq,
            req.priority,
            req.status,
            req.business_days_since_created(),
        ])

    return response


def export_excel(request):
    # Staff can see all SRs
    if request.user.is_staff:
        qs = ServiceRequest.objects.all()
    else:
        # Normal users only see their assigned SRs
        qs = ServiceRequest.objects.filter(assigned_to=request.user)

    # filterset = ServiceRequestFilter(request.GET, queryset=ServiceRequest.objects.all())
    # queryset = filterset.qs  # apply filters

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Service Requests"

    headers = [
        'SR NO', 'Summary', 'SR Assigned Date', 'Scheduled Date',
        'Expected Complete Date', 'Assigned To', 'Comments', 'Status of SR/Schedule',
        'CRQ', 'Priority', 'Status',
        'Business Days Since Created'
    ]
    ws.append(headers)

    # ✅ Header style (bold + background color)
    header_fill = PatternFill(start_color="1ba3e0", end_color="1ba3e0", fill_type="solid")
    bold_font = Font(bold=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for cell in ws[1]:
        cell.font = bold_font
        cell.fill = header_fill
        cell.border = thin_border

    # ✅ Data rows
    for req in qs:
        ws.append([
            req.sr_number,
            req.summary,
            req.sr_assigned_date,
            req.scheduled_date,
            req.expected_complete_date,
            req.assigned_to.username if req.assigned_to else "",
            req.comments,
            req.status_of_schedule,
            req.crq,
            req.priority,
            req.status,
            req.business_days_since_created(),
        ])

    # ✅ Apply borders to all cells
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column):
        for cell in row:
            cell.border = thin_border

    # ✅ Auto-adjust column widths
    for column_cells in ws.columns:
        length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
        ws.column_dimensions[column_cells[0].column_letter].width = length + 2

    # ✅ Freeze header row (row 1)
    ws.freeze_panes = "A2"

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response['Content-Disposition'] = 'attachment; filename=service_requests.xlsx'
    wb.save(response)
    return response


@login_required
def edit_request(request, pk):
    sr = get_object_or_404(ServiceRequest, pk=pk)

    # Permission rules:
    # Staff can edit everything
    # Users can only edit if they are the assignee
    if not request.user.is_staff and sr.assigned_to != request.user:
        return HttpResponseForbidden("⛔ You do not have permission to edit this Service Request.")

    if request.method == "POST":
        form = ServiceRequestForm(request.POST, instance=sr)
        if form.is_valid():
            form.save()
            return redirect("request_list")
    else:
        form = ServiceRequestForm(instance=sr)

    return render(request, "servicerequests/request_form.html", {"form": form, "sr": sr})


@login_required
def delete_request(request, pk):
    sr = get_object_or_404(ServiceRequest, pk=pk)

    # Restrict access → only staff or assigned user
    if not (request.user.is_staff or sr.assigned_to == request.user):
        return HttpResponseForbidden("You do not have permission to delete this request.")

    if request.method == "POST":
        sr.delete()
        return redirect("request_list")

    return render(request, "servicerequests/delete_request.html", {"sr": sr})


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Registration successful. Please log in.")
            return redirect("login")   # 👈 redirect to login page after registration
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = UserRegisterForm()

    return render(request, "registration/register.html", {"form": form})

def custom_logout(request):
    logout(request)
    if request.user.is_staff or request.user.is_superuser:
        return redirect('/admin/login/')
    return redirect('login')  # your normal login

def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get("next", "request_list")  # redirect back if ?next= exists
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password")
    # Always render the login page on GET (or failed POST)
    return render(request, "login.html", {})


@login_required
def upload_excel(request):
    if request.method == "POST":
        form = UploadExcelForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES["file"]

            wb = openpyxl.load_workbook(excel_file)
            sheet = wb.active

            created_count = 0
            updated_count = 0

            for row in sheet.iter_rows(min_row=2, values_only=True):
                values = list(row)

                # Ensure we always have at least 11 items
                while len(values) < 11:
                    values.append(None)

                sr_number = values[0]
                summary = values[1]
                sr_assigned_date = values[2]
                scheduled_date = values[3]
                expected_complete_date = values[4]
                assigned_to_username = values[5]
                comments = values[6]
                status_of_schedule = values[7]
                crq = values[8]
                priority = values[9]
                status = values[10]

                assigned_to = None
                if assigned_to_username:
                    assigned_to = User.objects.filter(username=assigned_to_username).first()

                obj, created = ServiceRequest.objects.update_or_create(
                    sr_number=sr_number,
                    defaults={
                        "summary": summary,
                        "sr_assigned_date": sr_assigned_date,
                        "scheduled_date": scheduled_date,
                        "expected_complete_date": expected_complete_date,
                        "assigned_to": assigned_to,
                        "comments": comments,
                        "status_of_schedule": status_of_schedule,
                        "crq": crq,
                        "priority": priority,
                        "status": status,
                    },
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

            messages.success(
                request,
                f"✅ Upload complete! {created_count} new SRs created, {updated_count} SRs updated."
            )
            return redirect("request_list")
    else:
        form = UploadExcelForm()

    return render(request, "servicerequests/upload_excel.html", {"form": form})