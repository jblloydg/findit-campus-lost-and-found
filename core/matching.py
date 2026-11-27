"""Rule-based "possible match" scoring between a LOST post and existing FOUND posts.

No AI service is used. Each FOUND post gets a score from 0 to 100 built from
four simple rules:

    Title words in common ............ up to 40 points
    Description words in common ...... up to 25 points
    Same item category ............... up to 20 points
    Item dates close together ........ up to 15 points

A FOUND post is only shown when it shares at least one real item word with
the LOST post (colors, sizes and materials alone do not count), its score is
at least MIN_SCORE, and it was not found well before the item was lost.
Location is never used.
"""

import re
from dataclasses import dataclass
from datetime import timedelta

TITLE_POINTS = 40
DESCRIPTION_POINTS = 25
CATEGORY_POINTS = 20
DATE_POINTS = 15

MIN_SCORE = 30
DEFAULT_LIMIT = 5
CANDIDATE_LIMIT = 300
# Dates are approximate, so a found date a few days before the lost date is tolerated.
DATE_SLACK_DAYS = 3

WORD_PATTERN = re.compile(r"[a-z0-9]+")

STOPWORDS = {
    # English filler words
    "a", "an", "and", "any", "are", "as", "at", "be", "been", "but", "by", "can", "could", "did",
    "do", "does", "for", "from", "had", "has", "have", "he", "her", "his", "i", "if", "in", "into",
    "is", "it", "its", "just", "me", "my", "of", "on", "one", "or", "our", "she", "so", "some",
    "that", "the", "their", "them", "then", "there", "these", "they", "this", "those", "to", "too",
    "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", "will", "with",
    "would", "you", "your", "also", "about", "around", "maybe", "only", "not", "no", "yes",
    "should", "may", "might", "please", "thank", "thanks",
    # Words that appear in almost every lost-and-found post
    "lost", "found", "missing", "item", "items", "thing", "things", "someone", "anyone", "owner",
    "left", "dropped", "detail", "details", "description", "describe", "broad", "shown", "show",
    "know", "few", "message", "poster", "privately", "similar", "something", "contact", "return",
    "returned", "claim", "today", "yesterday", "morning", "afternoon", "evening", "night",
    "inside", "outside", "near", "used", "use", "usually", "carry", "look", "looks", "like",
    # Common Filipino filler words
    "ang", "ng", "sa", "na", "mga", "yung", "ung", "ko", "po", "si", "ni", "may", "kay", "ito",
    "iyon", "nawala", "nakita", "naiwan",
}

# Colors, sizes and materials help ranking but are not enough on their own to call two posts related.
DESCRIPTOR_WORDS = {
    "black", "white", "blue", "red", "green", "yellow", "orange", "purple", "violet", "pink",
    "brown", "gray", "grey", "silver", "gold", "navy", "maroon", "beige", "cream", "dark", "light",
    "colored", "color", "colour", "matte", "shiny", "clear", "transparent",
    "small", "big", "large", "medium", "mini", "compact", "long", "short",
    "leather", "plastic", "metal", "cloth", "fabric", "rubber", "denim", "canvas", "steel",
    "new", "old", "brand", "plain", "printed", "design",
}

# Different words people use for the same kind of item (checked before and after plural removal).
SYNONYMS = {
    "backpack": "bag", "knapsack": "bag", "handbag": "bag", "tote": "bag", "sling": "bag", "pouch": "bag",
    "purse": "wallet", "pitaka": "wallet", "coinpurse": "wallet",
    "cellphone": "phone", "cp": "phone", "mobile": "phone", "smartphone": "phone", "iphone": "phone",
    "android": "phone", "cellular": "phone",
    "earphone": "earphones", "earbud": "earphones", "earbuds": "earphones", "headphone": "earphones",
    "headphones": "earphones", "headset": "earphones", "airpod": "earphones", "airpods": "earphones",
    "adapter": "charger", "cable": "charger", "cord": "charger",
    "macbook": "laptop", "chromebook": "laptop",
    "identification": "id", "lanyard": "id",
    "tumbler": "bottle", "flask": "bottle", "aquaflask": "bottle", "hydroflask": "bottle", "jug": "bottle",
    "payong": "umbrella",
    "susi": "key", "keychain": "key", "keyring": "key",
    "glasses": "eyeglass", "eyeglasses": "eyeglass", "spectacles": "eyeglass", "specs": "eyeglass",
    "hoodie": "jacket", "sweater": "jacket", "coat": "jacket", "windbreaker": "jacket",
    "smartwatch": "watch", "watches": "watch",
    "ballpen": "pen", "ballpoint": "pen",
}


def _normalize(word):
    if word in SYNONYMS:
        return SYNONYMS[word]
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 4 and word.endswith(("ches", "shes", "xes")):
        word = word[:-2]
    elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return SYNONYMS.get(word, word)


def keywords(text):
    """Lower-case meaningful words from free text, with plurals and synonyms folded together."""
    words = set()
    for raw in WORD_PATTERN.findall((text or "").lower()):
        if raw in STOPWORDS or raw.isdigit() or len(raw) < 2:
            continue
        word = _normalize(raw)
        if word and word not in STOPWORDS:
            words.add(word)
    return words


def _dice(first, second):
    if not first or not second:
        return 0.0
    return 2 * len(first & second) / (len(first) + len(second))


@dataclass
class MatchResult:
    post: object
    score: int
    label: str
    reasons: list

    @property
    def level(self):
        return self.label.split()[0].lower()


def label_for(score):
    if score >= 70:
        return "Strong match"
    if score >= 50:
        return "Good match"
    return "Possible match"


def score_pair(lost, found, lost_date=None, found_date=None):
    """Score how likely `found` is the item described by `lost`.

    `lost` and `found` need `title`, `description` and `category` attributes.
    Dates are passed separately so this function works without a database.
    Returns a MatchResult, or None when the posts are not related enough to show.
    """
    other = "OTHER"
    if lost_date and found_date and (found_date - lost_date).days < -DATE_SLACK_DAYS:
        return None  # Found well before it was lost.

    lost_title, found_title = keywords(lost.title), keywords(found.title)
    lost_desc, found_desc = keywords(lost.description), keywords(found.description)

    shared_items = ((lost_title | lost_desc) & (found_title | found_desc)) - DESCRIPTOR_WORDS
    if not shared_items:
        return None

    reasons = []
    title_score = TITLE_POINTS * _dice(lost_title, found_title)
    if lost_title & found_title:
        reasons.append("Similar title")

    description_score = DESCRIPTION_POINTS * min(1.0, 2 * _dice(lost_desc, found_desc))
    if lost_desc & found_desc:
        reasons.append("Similar description")

    category_score = 0
    if lost.category == found.category:
        if lost.category != other:
            category_score = CATEGORY_POINTS
            reasons.append("Same category")
        else:
            category_score = CATEGORY_POINTS * 0.4

    date_score = 0
    if lost_date and found_date:
        gap = abs((found_date - lost_date).days)
        if gap <= 3:
            date_score = DATE_POINTS
            reasons.append("Close dates")
        elif gap <= 7:
            date_score = DATE_POINTS * 0.7
            reasons.append("Within a week")
        elif gap <= 14:
            date_score = DATE_POINTS * 0.45
        elif gap <= 30:
            date_score = DATE_POINTS * 0.25

    score = round(title_score + description_score + category_score + date_score)
    if score < MIN_SCORE:
        return None
    return MatchResult(post=found, score=min(score, 100), label=label_for(score), reasons=reasons)


def item_date(post):
    """The poster's approximate date, or the local day the post was created."""
    if post.approximate_date:
        return post.approximate_date
    from django.utils import timezone
    return timezone.localdate(post.created_at)


def find_possible_matches(lost_post, limit=DEFAULT_LIMIT):
    """Return FOUND posts that may be the item in `lost_post`, best match first."""
    from django.db.models.functions import Coalesce, TruncDate

    from .models import ItemPost

    if lost_post.post_type != ItemPost.Type.LOST:
        return []

    lost_date = item_date(lost_post)
    candidates = (
        ItemPost.objects.filter(
            post_type=ItemPost.Type.FOUND,
            is_archived=False,
            status__in=[
                ItemPost.Status.OPEN,
                ItemPost.Status.CLAIM_IN_PROGRESS,
                ItemPost.Status.TURNED_OVER,
            ],
        )
        .exclude(author_id=lost_post.author_id)
        .annotate(item_date=Coalesce("approximate_date", TruncDate("created_at")))
        .filter(item_date__gte=lost_date - timedelta(days=DATE_SLACK_DAYS))
        .select_related("author")
        .order_by("-created_at")[:CANDIDATE_LIMIT]
    )

    results = []
    for found in candidates:
        result = score_pair(lost_post, found, lost_date=lost_date, found_date=found.item_date)
        if result:
            results.append(result)
    results.sort(key=lambda match: (match.score, match.post.created_at), reverse=True)
    return results[:limit]
