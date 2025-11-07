from django.contrib import admin
from .models import Author, Category, Book, Member, BorrowRecord

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'birth_date')
    search_fields = ('name',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'isbn', 'category', 'available_copies', 'total_copies')
    list_filter = ('category', 'publication_date')
    search_fields = ('title', 'isbn')
    filter_horizontal = ('authors',)

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('user', 'member_id', 'phone', 'is_active', 'date_joined')
    list_filter = ('is_active', 'date_joined')
    search_fields = ('user__username', 'member_id', 'user__email')

@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ('book', 'member', 'borrow_date', 'due_date', 'is_returned', 'fine_amount')
    list_filter = ('is_returned', 'borrow_date', 'due_date')
    search_fields = ('book__title', 'member__user__username')
