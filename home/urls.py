# home/urls.py
from django.urls import path
from .views import index,download_filtered_data,import_and_render_page
# ,import_and_render_page)

urlpatterns = [
    path('', index, name='index'),  # Route to the index view
    path('update', import_and_render_page, name='import_and_render_page'),  #
    path('download/', download_filtered_data, name='download_filtered_data'),
]
