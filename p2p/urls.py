from django.urls import path
from .views import *

urlpatterns = [
    path('',home, name='home'), 
    path('login/', login_view, name='login'),
    path('register/',register, name='register'),
    path('logout/',logout_view,name='logout'),


    path('role_selection/',role_selection, name='role_selection'),
    path("profile-setup/",profile_setup, name="profile_setup"),

    path('mentor_dashboard/',mentor_dashboard,name='mentor_dashboard'),
    path("mentee-dashboard/", mentee_dashboard, name="mentee_dashboard"),
   
    path("upload-material/",upload_material, name="upload_material"),
    path('view-materials/',view_materials, name='view_materials'),
    path('material_detail/<int:material_id>/',material_detail, name='material_detail'),
    path('delete-material/<int:material_id>/',delete_material, name='delete_material'),

    path('set-availability/',set_availability, name='set_availability'),

    path('browse-mentors/',browse_mentors, name="browse_mentors"),
    path('confirm-request/<int:mentor_id>/', confirm_request, name='confirm_request'),
    path('mentor-requests/',mentor_requests, name='mentor_requests'),
    path('update-request/<int:request_id>/<str:action>/',update_request_status, name='update_request_status'),
    path('my-sessions/',my_sessions, name="my_sessions"),
    path('edit-profile/',edit_profile, name="edit_profile"),
    
    path('about_us/',about_us,name='about_us'),
    path('how-it-works/',how_it_works, name='how_it_works'),

]
