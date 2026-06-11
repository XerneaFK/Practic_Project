from django.contrib import admin
from django.urls import path
from my_app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Сотрудники
    path('sotrudniki/', views.sotrudnik_list, name='sotrudnik_list'),
    path('sotrudniki/<int:pk>/', views.sotrudnik_detail, name='sotrudnik_detail'),
    path('sotrudniki/create/', views.sotrudnik_create, name='sotrudnik_create'),
    path('sotrudniki/<int:pk>/update/', views.sotrudnik_update, name='sotrudnik_update'),
    path('sotrudniki/<int:pk>/delete/', views.sotrudnik_delete, name='sotrudnik_delete'),

    # Факт добычи
    path('fact-dobycha/', views.fact_dobycha_list, name='fact_dobycha_list'),
    path('fact-dobycha/create/', views.fact_dobycha_create, name='fact_dobycha_create'),
    path('fact-dobycha/<int:pk>/update/', views.fact_dobycha_update, name='fact_dobycha_update'),
    path('fact-dobycha/<int:pk>/delete/', views.fact_dobycha_delete, name='fact_dobycha_delete'),

    # Экскаваторы
    path('ekskavatory/', views.ekskavator_list, name='ekskavator_list'),
    path('ekskavatory/create/', views.ekskavator_create, name='ekskavator_create'),
    path('ekskavatory/<int:pk>/update/', views.ekskavator_update, name='ekskavator_update'),
    path('ekskavatory/<int:pk>/delete/', views.ekskavator_delete, name='ekskavator_delete'),

    # Самосвалы
    path('samosvaly/', views.samosval_list, name='samosval_list'),

    # Рейсы
    path('reisy/', views.reis_list, name='reis_list'),

    # План добычи
    path('plan-dobycha/', views.plan_dobycha_list, name='plan_dobycha_list'),
    path('plan-dobycha/create/', views.plan_dobycha_create, name='plan_dobycha_create'),

    # Самосвалы
    path('samosvaly/', views.samosval_list, name='samosval_list'),
    path('samosvaly/create/', views.samosval_create, name='samosval_create'),
    path('samosvaly/<int:pk>/update/', views.samosval_update, name='samosval_update'),
    path('samosvaly/<int:pk>/delete/', views.samosval_delete, name='samosval_delete'),

    # Рейсы
    path('reisy/', views.reis_list, name='reis_list'),
    path('reisy/create/', views.reis_create, name='reis_create'),
    path('reisy/<int:pk>/update/', views.reis_update, name='reis_update'),
    path('reisy/<int:pk>/delete/', views.reis_delete, name='reis_delete'),

    # Экспорт Excel
    path('export-excel/', views.export_report_excel, name='export_report_excel'),
]