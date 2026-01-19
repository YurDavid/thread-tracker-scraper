from django.contrib import admin

from .models import (Thread, Prefix, Tag, Screen, Store, Language, Link, OS, Review )

admin.site.register(Tag)
admin.site.register(Prefix)
admin.site.register(Screen)
admin.site.register(Link)
admin.site.register(Store)
admin.site.register(Review)
admin.site.register(OS)
admin.site.register(Language)

@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ('title', 'thread_id', 'creator', 'version', 'views', 'likes', 'rating', 'cover', 'date' , 'ts' ,'watched' , 'ignored', 'new')
    search_fields = ('title', 'creator')
