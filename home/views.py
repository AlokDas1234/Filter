from django.core.paginator import Paginator
from .models import Filter_col
from django.http import HttpResponse
import pandas as pd
from datetime import datetime
from django.shortcuts import render, redirect
from home.utils import import_data_from_sheet
import threading
from django.views.decorators.cache import cache_page

# import pandas as pd
# import requests
# from django.shortcuts import render
# from io import StringIO
# import time
#
# # Corrected Google Sheet CSV link
# GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vShjv-WPOGgDcKQgulzFBe0sIA0Dz-wL6rCzakEHMQFnOUdyTDIB45GllUDcf8Jpk9g1rCfWDXwtMFL/pub?gid=0&single=true&output=csv"


def import_and_render_page(request):
    try:
        import_data_from_sheet()
        print("Data Imported successfully")
        # Optionally, you can add a message to the session to show on the index page
        request.session['message'] = "Data import started. Please refresh the page after a while to see updates."
    except Exception as e:
        # If there's an error, you can also pass an error message
        request.session['message'] = f"An error occurred: {e}"

        # Redirect to the home page
    return redirect('index')
    # return render(request, 'index_.html', {'message': message})

def download_filtered_data(request):
    party_type = request.GET.getlist("party_type")
    item_category = request.GET.getlist("item_category")
    item = request.GET.getlist("item")

    # Retrieve filters

    # party_type = request.POST.get("party_type", "").split(",")
    print("party_type:", party_type)

#     item_category = request.POST.get("item_category", "").split(",")
    print("item_category:", item_category)

#     item = request.POST.get("item", "").split(",")
    print("item:",item)
    start_bill_date = request.GET.get("start_bill_date")
    end_bill_date = request.GET.get("end_bill_date")

    # Filter the data
    filter_data = Filter_col.objects.all()
    if party_type:
        filter_data = filter_data.filter(party_type__in=party_type)
    if item_category:
        filter_data = filter_data.filter(item_category__in=item_category)
    if item:
        filter_data = filter_data.filter(item__in=item)
    if start_bill_date:
        try:
            start_date = datetime.strptime(start_bill_date, "%Y-%m-%d").date()
            filter_data = filter_data.filter(bill_date__gte=start_date)
        except ValueError:
            pass
    if end_bill_date:
        try:
            end_date = datetime.strptime(end_bill_date, "%Y-%m-%d").date()
            filter_data = filter_data.filter(bill_date__lte=end_date)
        except ValueError:
            pass

    # Prepare data for Excel
    data = list(filter_data.values())
    print("Filtered Data:", filter_data)  # Debugging statement
    df = pd.DataFrame(data)

    # Generate Excel response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="filtered_data.xlsx"'

    with pd.ExcelWriter(response, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Filtered Data')

    return response

#
@cache_page(60)
def index(request):
    message = request.session.pop('message', None)  # Retrieve and remove the message from the session
    party_type = request.GET.getlist("party_type")
    item_category = request.GET.getlist("item_category")
    item = request.GET.getlist("item")
    start_bill_date = request.GET.get("start_bill_date")
    end_bill_date = request.GET.get("end_bill_date")

    # Initial query
    filter_data = Filter_col.objects.all()

    # Apply filters based on user input
    if party_type:
        filter_data = filter_data.filter(party_type__in=party_type)
    if item_category:
        filter_data = filter_data.filter(item_category__in=item_category)
    if item:
        filter_data = filter_data.filter(item__in=item)

    # Apply date range filters
    if start_bill_date:
        try:
            start_date = datetime.strptime(start_bill_date, "%Y-%m-%d").date()
            filter_data = filter_data.filter(bill_date__gte=start_date)
        except ValueError:
            print("Invalid start bill date format")

    if end_bill_date:
        try:
            end_date = datetime.strptime(end_bill_date, "%Y-%m-%d").date()
            filter_data = filter_data.filter(bill_date__lte=end_date)
        except ValueError:
            print("Invalid end bill date format")

    # Print the number of records for debugging
    print(f"Filtered data count: {filter_data.count()}")

    # Paginate results
    paginator = Paginator(filter_data, 1000)  # 2000 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Prepare distinct options for filters
    context = {
        'page_obj': page_obj,
        'party_types': Filter_col.objects.values_list('party_type', flat=True).distinct(),
        'item_categories': Filter_col.objects.values_list('item_category', flat=True).distinct(),
        'items': Filter_col.objects.values_list('item', flat=True).distinct(),
        'message': message,  # Add message to the context
    }

    return render(request, 'index_.html', context)

