from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if not username or not email or not password:
            messages.error(request, "All fields are required.")
            return render(request, 'users/register.html')
            
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'users/register.html')
            
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken.")
            return render(request, 'users/register.html')
            
        if User.objects.filter(email=email).exists():
            messages.error(request, "An account with this email already exists.")
            return render(request, 'users/register.html')
            
        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        
        # Log the user in
        login(request, user)
        messages.success(request, "Registration successful! Welcome aboard.")
        return redirect('dashboard')
        
    return render(request, 'users/register.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, "Username and password are required.")
            return render(request, 'users/login.html')
            
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            # Redirect to next if exists
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'users/login.html')
            
    return render(request, 'users/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully. See you next time!")
    return redirect('login')

from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy
from django.contrib.messages.views import SuccessMessageMixin
from resume_parser.models import Resume
from interviews.models import Interview

@login_required
def profile_view(request):
    resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
    
    total_interviews = Interview.objects.filter(user=request.user, status='completed').count()
    
    context = {
        'resume': resume,
        'total_interviews': total_interviews,
    }
    return render(request, 'users/profile.html', context)

class CustomPasswordChangeView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_url = reverse_lazy('dashboard')
    success_message = "Your password has been successfully updated!"
