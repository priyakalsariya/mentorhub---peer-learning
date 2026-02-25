from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth import authenticate,login as auth_login, login, logout
from django.contrib.auth.decorators import login_required
from .models import Profile,Material,Session, Material,Availability, SessionRequest
from .forms import ProfileSetupForm,UserRegistrationForm,AvailabilityForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
import os

# Create your views here.
def home(request):
    return render(request,'home.html')

def register(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! Please login.")
            return redirect("login")
    else:
        form = UserRegistrationForm()
    return render(request, "register.html", {"form": form})

def login_view(request):
     if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            profile, created = Profile.objects.get_or_create(user=user)

            # if role not selected → go to role selection
            if profile.role is None or profile.role == "":
                return redirect("role_selection")

            # if role exists but no bio/skills/experience → profile setup
            if not profile.bio or not profile.skills or not profile.experience:
                return redirect("profile_setup")

            # else go to dashboard
            if profile.role == "mentor":
                return redirect("mentor_dashboard")
            else:
                return redirect("mentee_dashboard")

     return render(request, "login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect("login")



@login_required
def role_selection(request):
     if request.method == "POST":
        role = request.POST.get("role")
        profile, created = Profile.objects.get_or_create(user=request.user)
        profile.role = role
        profile.save()
        return redirect("profile_setup")
     return render(request, "role_selection.html")

@login_required
def profile_setup(request):
    profile = request.user.profile

    if request.method == "POST":
        form = ProfileSetupForm(request.POST, instance=profile, role=profile.role)
        if form.is_valid():
            form.save()
            if profile.role == 'mentor':
                return redirect('mentor_dashboard')
            else:
                return redirect('mentee_dashboard')
    else:
        form = ProfileSetupForm(instance=profile, role=profile.role)

    return render(request, "profile_setup.html", {"form": form, "role": profile.role})
    
@login_required
def mentor_dashboard(request):
    # Get the logged-in mentor’s Profile
    profile = get_object_or_404(Profile, user=request.user, role='mentor')
    

    pending_requests = SessionRequest.objects.filter(mentor=profile, status="pending").order_by('-created_at')
    # approved_sessions = SessionRequest.objects.filter(mentor=profile, status="approved").order_by('-created_at')
    total_mentees = SessionRequest.objects.filter(mentor=profile).values('mentee').distinct().count()
    resources_uploaded = Material.objects.filter(mentor=request.user).count()
    recent_materials = Material.objects.filter(mentor=request.user).order_by("-uploaded_at")[:5]

    upcoming_sessions = SessionRequest.objects.filter(
        mentor=profile,
        status='approved'
    ).order_by('-created_at')

    return render(request, "mentor_dashboard.html", {
        "profile": profile,
        "pending_requests": pending_requests,
        "upcoming_sessions": upcoming_sessions,
        "total_mentees": total_mentees,
        "resources_uploaded": resources_uploaded,
        "recent_materials": recent_materials,
    })


@login_required
def edit_profile(request):
    profile = get_object_or_404(Profile, user=request.user)

    # Pass the role so the form hides the irrelevant fields
    form = ProfileSetupForm(instance=profile, role=profile.role)

    if request.method == 'POST':
        form = ProfileSetupForm(request.POST, instance=profile, role=profile.role)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            if profile.role == 'mentor':
                return redirect('mentor_dashboard')
            else:
                return redirect('mentee_dashboard')

    return render(request, 'edit_profile.html', {'form': form, 'profile': profile})


@login_required
def mentee_dashboard(request):
    return render(request, "mentee_dashboard.html")


@login_required
def upload_material(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        file = request.FILES.get("file")

        Material.objects.create(
            mentor=request.user,
            title=title,
            description=description,
            file=file
        )
        return redirect("mentor_dashboard")  # after upload go back to dashboard

    return render(request, "upload_material.html")

def about_us(request):
    return render(request,'about_us.html')

def how_it_works(request):
    return render(request, 'how_it_works.html')



@login_required
def set_availability(request):
    # Get the logged-in user's Profile
    profile = request.user.profile  

    if request.method == "POST":
        form = AvailabilityForm(request.POST)
        if form.is_valid():
            availability = form.save(commit=False)
            availability.mentor = profile   # ✅ assign Profile instead of User
            availability.save()
            return redirect('mentor_dashboard')
    else:
        form = AvailabilityForm()

    # Get all availabilities for this mentor
    availabilities = Availability.objects.filter(mentor=profile)
    return render(request, 'set_availability.html', {
        'form': form,
        'availabilities': availabilities
    })

@login_required
def browse_mentors(request):
    # Get all mentors with their availability
    mentors = (
        Profile.objects.filter(role="mentor")
        .select_related("user")
        .prefetch_related("availabilities")
    )
    return render(request, "browse_mentors.html", {"mentors": mentors})

@login_required
def confirm_request(request, mentor_id):
    mentor = get_object_or_404(Profile, id=mentor_id, role='mentor')

    if request.method == 'POST':
        # Get current user's Profile (mentee)
        mentee = get_object_or_404(Profile, user=request.user, role='mentee')

        # Prevent duplicate requests
        existing_request = SessionRequest.objects.filter(
            mentee=mentee, mentor=mentor, status='pending'
        ).exists()

        if existing_request:
            messages.warning(request, f'You already sent a session request to {mentor.user.username}.')
        else:
            SessionRequest.objects.create(mentee=mentee, mentor=mentor)
            messages.success(request, f'Session request sent to {mentor.user.username}!')

        return redirect('browse_mentors')

    return render(request, 'confirm_request.html', {'mentor': mentor})

@login_required
def mentor_requests(request):
    mentor = request.user.profile
    requests = SessionRequest.objects.filter(mentor=mentor)
    return render(request, 'mentor_requests.html', {'requests': requests})

@login_required
def update_request_status(request, request_id, action):
    session_request = get_object_or_404(SessionRequest, id=request_id)
    if action == 'approve':
        session_request.status = 'approved'
        messages.success(request, f'Session with {session_request.mentee.user.username} approved.')
    elif action == 'reject':
        session_request.status = 'rejected'
        messages.info(request, f'Session request from {session_request.mentee.user.username} rejected.')
    session_request.save()
    return redirect('mentor_requests')


@login_required
def approve_request(request, request_id):
    session_request = get_object_or_404(SessionRequest, id=request_id)

    # Create a real Session
    Session.objects.create(
        mentor=session_request.mentor,
        mentee=session_request.mentee,
        date=timezone.now(),  # You can replace this with selected date/time
        status="approved"
    )

    # Delete or mark the request as handled
    session_request.delete()

    messages.success(request, f"Session with {session_request.mentee.user.username} has been approved!")
    return redirect('mentor_dashboard')


@login_required
def reject_request(request, request_id):
    req = get_object_or_404(SessionRequest, id=request_id, mentor__user=request.user)
    req.status = "rejected"
    req.save()
    messages.info(request, f"Session request from {req.mentee.user.username} rejected.")
    return redirect('mentor_dashboard')

@login_required
def my_sessions(request):
    profile = get_object_or_404(Profile, user=request.user, role='mentee')

    upcoming_sessions = SessionRequest.objects.filter(
        mentee=profile,
        status='approved'
    ).order_by('-created_at')

    return render(request, 'my_sessions.html', {
        'upcoming_sessions': upcoming_sessions,
        'profile': profile,
    })

@login_required
def view_materials(request):
    # Show all materials uploaded by mentors
    materials = Material.objects.all().order_by('-uploaded_at')
    return render(request, 'view_materials.html', {'materials': materials})

@login_required
def material_detail(request, material_id):
    material = get_object_or_404(Material, id=material_id)
    return render(request, 'material_detail.html', {'material': material})

@login_required
def delete_material(request, material_id):
    material = get_object_or_404(Material, id=material_id)

    # Ensure only the owner mentor can delete their file
    if request.user != material.mentor:
      messages.error(request, "You are not allowed to delete this resource.")
      return redirect('mentor_dashboard')

    # Delete the file from storage (if exists)
    if material.file and os.path.exists(material.file.path):
        os.remove(material.file.path)

    # Delete the database entry
    material.delete()
    messages.success(request, "Resource deleted successfully!")
    return redirect('mentor_dashboard')




