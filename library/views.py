from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import Book, Author, Category, Member, BorrowRecord
from .forms import BookForm, MemberRegistrationForm, BorrowBookForm, SearchForm

def home(request):
    total_books = Book.objects.count()
    total_members = Member.objects.count()
    books_borrowed = BorrowRecord.objects.filter(is_returned=False).count()
    recent_books = Book.objects.order_by('-created_at')[:5]
    
    context = {
        'total_books': total_books,
        'total_members': total_members,
        'books_borrowed': books_borrowed,
        'recent_books': recent_books,
    }
    return render(request, 'library/home.html', context)

def book_list(request):
    books = Book.objects.all().order_by('title')
    search_form = SearchForm()
    
    if request.GET.get('query'):
        query = request.GET.get('query')
        books = books.filter(
            Q(title__icontains=query) | 
            Q(authors__name__icontains=query) | 
            Q(isbn__icontains=query)
        ).distinct()
        search_form = SearchForm(initial={'query': query})
    
    context = {
        'books': books,
        'search_form': search_form,
    }
    return render(request, 'library/book_list.html', context)

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'library/book_detail.html', {'book': book})

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/add_book.html', {'form': form})

def register_member(request):
    if request.method == 'POST':
        form = MemberRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            member = Member.objects.create(
                user=user,
                member_id=f"MEM{user.id:04d}",
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address']
            )
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = MemberRegistrationForm()
    return render(request, 'library/register.html', {'form': form})

@login_required
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    if not book.is_available:
        messages.error(request, 'This book is not available for borrowing.')
        return redirect('book_detail', pk=book_id)
    
    try:
        member = Member.objects.get(user=request.user)
    except Member.DoesNotExist:
        messages.error(request, 'You need to be a registered member to borrow books.')
        return redirect('register_member')
    
    # Check if user already has this book
    existing_borrow = BorrowRecord.objects.filter(
        book=book, member=member, is_returned=False
    ).exists()
    
    if existing_borrow:
        messages.error(request, 'You have already borrowed this book.')
        return redirect('book_detail', pk=book_id)
    
    # Create borrow record
    BorrowRecord.objects.create(book=book, member=member)
    book.available_copies -= 1
    book.save()
    
    messages.success(request, f'You have successfully borrowed "{book.title}".')
    return redirect('my_books')

@login_required
def return_book(request, borrow_id):
    borrow_record = get_object_or_404(BorrowRecord, id=borrow_id, member__user=request.user)
    
    if borrow_record.is_returned:
        messages.error(request, 'This book has already been returned.')
        return redirect('my_books')
    
    borrow_record.is_returned = True
    borrow_record.return_date = timezone.now()
    borrow_record.save()
    
    book = borrow_record.book
    book.available_copies += 1
    book.save()
    
    messages.success(request, f'You have successfully returned "{book.title}".')
    return redirect('my_books')

@login_required
def my_books(request):
    try:
        member = Member.objects.get(user=request.user)
        borrowed_books = BorrowRecord.objects.filter(member=member, is_returned=False)
        book_history = BorrowRecord.objects.filter(member=member, is_returned=True).order_by('-return_date')
    except Member.DoesNotExist:
        borrowed_books = []
        book_history = []
    
    context = {
        'borrowed_books': borrowed_books,
        'book_history': book_history,
    }
    return render(request, 'library/my_books.html', context)
