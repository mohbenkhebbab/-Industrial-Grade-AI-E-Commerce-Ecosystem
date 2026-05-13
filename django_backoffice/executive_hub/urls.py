from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.portal, name='portal'),
    path('login/', auth_views.LoginView.as_view(template_name='executive_hub/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    # CMO - Marketing Hub
    path('cmo/', views.cmo_dashboard, name='cmo_dashboard'),
    path('cmo/crm/', views.cmo_crm, name='cmo_crm'),
    path('cmo/segments/', views.cmo_segments, name='cmo_segments'),
    path('cmo/add-product/', views.cmo_add_product, name='cmo_add_product'),
    
    # CFO - Finance Hub
    path('cmo/best-seller/', views.cmo_best_seller, name='cmo_best_seller'),
    path('profile/', views.profile, name='profile'),
    path('profile/password/', views.change_password, name='change_password'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('manage-users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('manage-users/update-role/<int:user_id>/', views.update_user_role, name='update_user_role'),
    path('cfo/', views.cfo_dashboard, name='cfo_dashboard'),
    path('cfo/sales/', views.cfo_sales, name='cfo_sales'),
    path('cfo/predict/', views.cfo_predict, name='cfo_predict'),
    path('bi-report/', views.bi_report, name='bi_report'),
    
    # CIO - Tech Hub
    path('cio/', views.cio_dashboard, name='cio_dashboard'),
    path('cio/pipelines/', views.cio_pipelines, name='cio_pipelines'),
    path('cio/models/', views.cio_models, name='cio_models'),
    
    # BI Global View
    path('bi-report/', views.bi_report, name='bi_report'),
]
