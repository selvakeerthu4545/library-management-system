from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from django.db.models import Q   # ✅ Needed for search queries

from books.models import Book
from rentals.models import Rental

# Use CustomUser instead of default User
User = get_user_model()

# -------------------------------
# Helper checks
# -------------------------------
def is_admin(user):
    return user.is_authenticated and user.is_admin_user

def is_student(user):
    return user.is_authenticated and not user.is_admin_user

# -------------------------------
# Email Helper
# -------------------------------
def send_notification_email(subject, message, recipient):
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )

# -------------------------------
# Authentication Views
# -------------------------------
def register_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        full_name = request.POST.get("full_name")
        reg_no = request.POST.get("reg_no")
        batch = request.POST.get("batch")
        department = request.POST.get("department")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            full_name=full_name,
            reg_no=reg_no,
            batch=batch,
            department=department,
            is_admin_user=False
        )
        messages.success(request, "Student registered successfully. Please login.")
        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("admin_all_books" if user.is_admin_user else "student_all_books")
        else:
            messages.error(request, "Invalid username or password")
            return redirect("login")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")

# -------------------------------
# Student Dashboard Views
# -------------------------------
@login_required
@user_passes_test(is_student)
def student_all_books(request):
    query = request.GET.get("q")
    books = Book.objects.all()
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))

    return render(request, "accounts/student_all_books.html", {"books": books})


@login_required
@user_passes_test(is_student)
def student_rented_books(request):
    rentals = Rental.objects.filter(student=request.user)
    return render(request, "accounts/student_rented_books.html", {"rentals": rentals})


@login_required
@user_passes_test(is_student)
def student_profile(request):
    return render(request, "accounts/student_profile.html", {"student": request.user})

# -------------------------------
# Admin - Book Management
# -------------------------------
@login_required
@user_passes_test(is_admin)
def admin_all_books(request):
    if request.method == "POST":
        title = request.POST.get("title")
        author = request.POST.get("author")
        isbn = request.POST.get("isbn")
        copies = request.POST.get("copies")

        if Book.objects.filter(isbn=isbn).exists():
            messages.error(request, "A book with this ISBN already exists!")
            return redirect("admin_all_books")

        Book.objects.create(title=title, author=author, isbn=isbn, copies=copies)
        messages.success(request, "Book added successfully!")
        return redirect("admin_all_books")

    query = request.GET.get("q")
    books = Book.objects.all()
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))

    return render(request, "accounts/admin_all_books.html", {"books": books})


@login_required
@user_passes_test(is_admin)
def admin_edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == "POST":
        book.title = request.POST.get("title")
        book.author = request.POST.get("author")
        book.isbn = request.POST.get("isbn")
        book.copies = request.POST.get("copies")
        book.save()
        messages.success(request, "Book updated successfully!")
        return redirect("admin_all_books")
    return render(request, "accounts/admin_edit_book.html", {"book": book})


@login_required
@user_passes_test(is_admin)
def admin_delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    messages.success(request, "Book deleted successfully!")
    return redirect("admin_all_books")

# -------------------------------
# Admin - Student Management
# -------------------------------
@login_required
@user_passes_test(is_admin)
def admin_student_details(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        full_name = request.POST.get("full_name")
        reg_no = request.POST.get("reg_no")
        batch = request.POST.get("batch")
        department = request.POST.get("department")
        role = request.POST.get("role")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        else:
            User.objects.create_user(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                reg_no=reg_no,
                batch=batch,
                department=department,
                is_admin_user=(role == "admin")
            )
            messages.success(request, f"{role.title()} added successfully!")

        return redirect("admin_student_details")

    query = request.GET.get("q")
    students = User.objects.all()
    if query:
        students = students.filter(Q(full_name__icontains=query) | Q(reg_no__icontains=query))

    return render(request, "accounts/admin_student_details.html", {"students": students})


@login_required
@user_passes_test(is_admin)
def admin_edit_student(request, student_id):
    student = get_object_or_404(User, id=student_id)
    if request.method == "POST":
        student.username = request.POST.get("username")
        student.email = request.POST.get("email")
        student.full_name = request.POST.get("full_name")
        student.reg_no = request.POST.get("reg_no")
        student.batch = request.POST.get("batch")
        student.department = request.POST.get("department")

        role = request.POST.get("role")
        student.is_admin_user = (role == "admin")

        password = request.POST.get("password")
        if password:
            student.set_password(password)

        student.save()
        messages.success(request, f"{role.title()} updated successfully!")
        return redirect("admin_student_details")
    return render(request, "accounts/admin_edit_student.html", {"student": student})


@login_required
@user_passes_test(is_admin)
def admin_delete_student(request, student_id):
    student = get_object_or_404(User, id=student_id)
    student.delete()
    messages.success(request, "User deleted successfully!")
    return redirect("admin_student_details")

# -------------------------------
# Admin - Rentals
# -------------------------------
@login_required
@user_passes_test(is_admin)
def admin_rendered_books(request):
    today = timezone.now().date()
    query = request.GET.get("q")

    # Only fetch rentals that are NOT returned
    rentals = Rental.objects.select_related("book", "student").filter(returned=False)

    if query:
        rentals = rentals.filter(
            Q(book__title__icontains=query) |
            Q(book__author__icontains=query) |
            Q(student__full_name__icontains=query) |
            Q(student__reg_no__icontains=query)
        )

    # Calculate fines and send due-date reminders
    for rental in rentals:
        if rental.due_date:
            if rental.due_date == today:
                # Due date reminder email
                subject = "Book Due Today Reminder"
                message = (
                    f"Dear {rental.student.first_name},\n\n"
                    f"The book '{rental.book.title}' you rented is due today ({rental.due_date}).\n"
                    "Please return it on time to avoid fines.\n"
                    "Note: Rs.10 per day fine will be applied if the book is returned late."
                )
                send_notification_email(subject, message, rental.student.email)
            elif rental.due_date < today:
                # Overdue fine calculation
                days_overdue = (today - rental.due_date).days
                rental.current_fine = days_overdue * 10

                # Overdue email reminder
                subject = "Book Overdue Reminder"
                message = (
                    f"Dear {rental.student.first_name},\n\n"
                    f"The book '{rental.book.title}' you rented was due on {rental.due_date}.\n"
                    f"It is now {days_overdue} day(s) overdue.\n"
                    f"Current fine: Rs.{rental.current_fine}\n"
                    "Please return it as soon as possible."
                )
                send_notification_email(subject, message, rental.student.email)
            else:
                rental.current_fine = 0
        else:
            rental.current_fine = 0

    return render(request, "accounts/admin_rendered_books.html", {"rentals": rentals, "query": query})


@login_required
@user_passes_test(is_admin)
def admin_rent_book_form(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    students = User.objects.filter(is_admin_user=False)

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        due_date = request.POST.get("due_date")
        student = get_object_or_404(User, id=student_id)

        if book.copies > 0:
            Rental.objects.create(book=book, student=student, due_date=due_date)
            book.copies -= 1
            book.save()

            send_notification_email(
                subject="Book Rental Confirmation",
                message=f"You have rented '{book.title}'. Due date: {due_date}",
                recipient=student.email
            )

            messages.success(request, "Book rented successfully!")
        else:
            messages.error(request, "Book not available!")

        return redirect("admin_all_books")

    return render(request, "accounts/admin_rent_book_form.html", {"book": book, "students": students})


@login_required
@user_passes_test(is_admin)
def admin_mark_returned(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id)

    if rental.returned:
        messages.warning(request, "This book has already been returned.")
        return redirect("admin_rendered_books")

    now = timezone.now()
    rental.returned = True
    rental.return_date = now

    rental.book.copies += 1
    rental.book.save()

    fine = 0
    days_overdue = 0
    if rental.due_date and now.date() > rental.due_date:
        days_overdue = (now.date() - rental.due_date).days
        fine = days_overdue * 10

    rental.fine = fine
    rental.save()

    subject = "Book Returned"
    if fine > 0:
        message = f"You returned '{rental.book.title}' {days_overdue} day(s) late.\nFine: Rs.{fine}"
    else:
        message = f"You returned '{rental.book.title}' on time.\nNo fine."

    send_notification_email(subject, message, rental.student.email)

    messages.success(request, f"Book marked as returned. Fine: Rs.{fine}")
    return redirect("admin_rendered_books")
