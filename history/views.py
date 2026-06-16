from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import PredictionHistory
from .pdf_reports import build_prediction_pdf
from .services import get_history_details


@login_required
def history_list_view(request):
    queryset = PredictionHistory.objects.filter(user=request.user)

    module = request.GET.get('module', '')
    if module:
        queryset = queryset.filter(module=module)

    paginator = Paginator(queryset, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'module': module,
        'total_count': queryset.count(),
    }
    return render(request, 'history/history_list.html', context)


@login_required
def history_delete_view(request, pk):
    record = get_object_or_404(PredictionHistory, pk=pk, user=request.user)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Prediction record deleted successfully.')
    return redirect('history:history_list')


@login_required
def history_detail_view(request, pk):
    record = get_object_or_404(PredictionHistory, pk=pk, user=request.user)
    return render(request, 'history/history_detail.html', {
        'record': record,
        'details': get_history_details(record),
    })


@login_required
def history_report_view(request, pk):
    record = get_object_or_404(PredictionHistory, pk=pk, user=request.user)
    details = get_history_details(record)
    pdf = build_prediction_pdf(record, details)
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="prediction_report_{details["prediction_id"]}.pdf"'
    )
    return response
