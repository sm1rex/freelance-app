from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse, HttpResponseForbidden
from .forms import RegisterForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Job
from .models import Message, User
from django.utils import timezone
from django.contrib import messages as django_messages


def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html')


@login_required
def job_create(request):
    from .forms import JobForm

    # тільки клієнт має право створювати замовлення
    if request.user.role != 'client':
        return HttpResponseForbidden('Лише клієнти можуть створювати замовлення.')

    if request.method == 'POST':
        form = JobForm(request.POST, request.FILES or None)
        if form.is_valid():
            job = form.save(commit=False)   # ← не пишемо одразу в БД
            job.client = request.user       # ← ВАЖЛИВО: заповнюємо foreign key
            job.save()                      # ← тепер можна зберігати
            messages.success(request, 'Замовлення створено.')
            return redirect('job_detail', job_id=job.id)
    else:
        form = JobForm()

    return render(request, 'core/job_create.html', {'form': form})


@login_required
def messages_view(request):
    pass

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if job.status == 'claimed':
        if request.user != job.client and request.user != job.freelancer:
            return HttpResponse("You Can't accses it!")
    return render(request, 'core/job_detail.html', {'job': job})


@login_required
def mark_paid(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.user != job.freelancer:
        return HttpResponseForbidden("Тільки клієнт може підтвердити оплату.")

    job.paid = True
    job.status = 'paid'
    job.save()
    return redirect('job_detail', job_id=job.id)


@login_required
def mark_delivered(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.user != job.client:
        return HttpResponseForbidden("Тільки фрілансер може відмітити доставку.")

    job.status = 'delivered'
    job.save()
    return redirect('job_detail', job_id=job.id)


@login_required
def mark_received(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.user != job.freelancer:
        return HttpResponseForbidden("Тільки клієнт може підтвердити отримання.")

    job.received = True   # перевір правильність назви поля (у тебе typo: `recieved`)
    job.status = 'completed'
    job.archived = True
    job.save()
    return redirect('job_detail', job_id=job.id)


@login_required
def job_list(request):
    jobs = Job.objects.all().order_by('-created_at')

    if request.method == "POST":
        if request.user.role != 'freelancer':
            return HttpResponseForbidden("Only freelancers can apply for jobs.")

        # Check if freelancer already has an active job
        active_job_exists = Job.objects.filter(
            freelancer=request.user,
            status__in=['claimed', 'in_progress', 'delivered']
        ).exists()
        if active_job_exists:
            messages.error(request, "You already have an active job. Complete it before claiming another.")
            return redirect('job_list')

        job_id = request.POST.get('job_id')
        job = get_object_or_404(Job, id=job_id)

        if job.status == 'open' and job.freelancer is None:
            job.freelancer = request.user
            job.status = 'claimed'
            job.save()
            messages.success(request, f"You have successfully applied for the job: {job.title}")
            return redirect('conversation_with_client', job_id=job.id)  # go to chat directly
        else:
            messages.error(request, "This job is no longer available.")

        return redirect('job_detail', job_id=job.id)

    return render(request, 'core/job_list.html', {'jobs': jobs})



@login_required
def conversation_list(request):
    active_jobs = Job.objects.filter(archived=False)

    sent_to = Message.objects.filter(sender=request.user).values_list('reciever', flat=True)
    received_from = Message.objects.filter(reciever=request.user).values_list('sender', flat=True)
    user_ids = set(sent_to) | set(received_from)

    # Only keep users with whom there's an active job
    active_user_ids = set()
    for job in active_jobs:
        active_user_ids.add(job.client.id)
        if job.freelancer:
            active_user_ids.add(job.freelancer.id)

    users = User.objects.filter(id__in=(user_ids & active_user_ids))

    return render(request, 'core/conversation_list.html', {'users': users})



@login_required
def conversation_detail(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    # Check if they share an active job
    active_job = Job.objects.filter(
        archived=False,
        status__in=['claimed', 'in_progress', 'delivered'],
        freelancer__in=[request.user, other_user],
        client__in=[request.user, other_user]
    ).first()

    if not active_job:
        messages.error(request, "No active conversation with this user.")
        return redirect('conversation_list')

    messages_qs = Message.objects.filter(
        sender__in=[request.user, other_user],
        reciever__in=[request.user, other_user]
    ).order_by('timestamp')

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=request.user,
                reciever=other_user,
                content=content,
                timestamp=timezone.now()
            )
            django_messages.success(request, "Message sent.")
            return redirect('conversation_detail', user_id=other_user.id)
        else:
            django_messages.error(request, "Message cannot be empty.")

    return render(request, 'core/conversation_detail.html', {
        'other_user': other_user,
        'messages': messages_qs
    })



@login_required
def conversation_with_client(request, job_id):
    job = get_object_or_404(Job, id=job_id, freelancer=request.user)
    client = job.client

    # Redirect to normal conversation_detail
    return redirect('conversation_detail', user_id=client.id)

