from django.db import models

class Genre(models.Model):
    title = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.title

# -----------------------------
# Core Thread model
# -----------------------------
class Thread(models.Model):
    thread_id = models.IntegerField(unique=True)
    title = models.CharField(max_length=255)
    creator = models.CharField(max_length=255)
    version = models.CharField(max_length=50, blank=True, null=True)
    views = models.IntegerField()
    likes = models.IntegerField()
    rating = models.FloatField(default=0)
    cover = models.URLField()

    # Dates
    date = models.DateTimeField(null=True, blank=True)

    release_date = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True) 
    ts = models.IntegerField()  # raw API timestamp

    watched = models.BooleanField(default=False)
    ignored = models.BooleanField(default=False)
    new = models.BooleanField(default=True)

    # Relations
    tags = models.ManyToManyField("Tag", related_name="threads", blank=True)
    prefixes = models.ManyToManyField("Prefix", related_name="threads", blank=True)
    overview = models.TextField(blank=True, null=True)
    os = models.ManyToManyField("OS", blank=True)
    language = models.ManyToManyField("Language", blank=True)
    links = models.ManyToManyField("Link", blank=True)
    censored = models.BooleanField(default=False)
    store = models.ManyToManyField("Store", blank=True)
    genres = models.ManyToManyField("Genre", blank=True)
    has_patreon = models.BooleanField(default=False)

    def __str__(self):
        return self.title

# -----------------------------
# Supporting Models
# -----------------------------
class Tag(models.Model):
    tag_id = models.IntegerField(unique=True)

    def __str__(self):
        return str(self.tag_id)


class Prefix(models.Model):
    prefix_id = models.IntegerField(unique=True)

    def __str__(self):
        return str(self.prefix_id)


class Screen(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name="screens")
    url = models.URLField()

    class Meta:
        unique_together = ("thread", "url")

    def __str__(self):
        return self.url


class Review(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name="reviews")
    author = models.CharField(max_length=255)
    description = models.TextField()
    rating = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author} - {self.rating}"


# -----------------------------
# Other ManyToMany support tables
# -----------------------------
class Link(models.Model):
    url = models.URLField()

    def __str__(self):
        return self.url


class Language(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Store(models.Model):
    title = models.CharField(max_length=100)
    store_link = models.URLField()

    def __str__(self):
        return self.title


class OS(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title




