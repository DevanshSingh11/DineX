"""Deterministic search of all currently available dishes in one restaurant."""

import re
from decimal import Decimal

from .allergens import detected, normalize

WORDS = re.compile(r"[a-z0-9]+|[\u0900-\u097f]+")
FILLER = set(
    """a an the and or is are was can could would what which how i im i'm i'd id
    me my we us you your any this that it something some have has having want like feel feeling
    recommend recommendations suggest suggestive give get find look looking for show tell please
    choose choices food foods ready takes take need serve served serves dish dishes item items menu menus option options only available
    m d ve re ll should goes into there out today match matches all on of to from with in at by does do contain contains list listed
    ingredients ingredient compare sort order find try good best tasty under below less than
    up most maximum max budget within rupees rs inr around go craving vegetarian vegan veg
    non nonveg meat free allergy allergies allergic safe avoid without no exclude excluding
    staff allergy sensitive am i'm got has cannot eat having per person what s t can
    sabse kaunsa konsa inme inmein इनमें सबसे कौन कौनसा kuch koi mera meri mujhe mein hai hain dikhao batao chahiye ke ki ka se ko aur
    मुझे कोई कुछ में है हैं चाहिए दिखाओ का की के से और बताओ मदद""".split()
)
TRANSLATE = {
    "मीठा": "dessert",
    "मिठाई": "dessert",
    "meetha": "dessert",
    "mithai": "dessert",
    "शाकाहारी": "vegetarian",
    "शाकाहार": "vegetarian",
    "शाकाहारी खाना": "vegetarian",
    "वीगन": "vegan",
    "बिरयानी": "biryani",
    "पनीर": "paneer",
    "आलू": "aloo",
    "चावल": "rice",
    "चिकन": "chicken",
    "मशरूम": "mushroom",
    "मसालेदार": "spicy",
    "तीखा": "spicy",
    "teekha": "spicy",
    "तीखी": "spicy",
    "तीखे": "spicy",
    "स्टार्टर": "starter",
    "मिठाइयाँ": "dessert",
    "मिठाइयां": "dessert",
    "डोसा": "dosa",
    "इडली": "idli",
    "सूप": "soup",
    "ठंडा": "cold",
    "शरबत": "cooler",
    "रुपये": "rupees",
    "रुपए": "rupees",
    "पेय": "drink",
}
COURSES = {
    "dessert": ("dessert", "sweet", "cake", "ice cream", "frozen", "mithai"),
    "starter": ("starter", "small plate", "chaat", "appetizer", "appetiser", "snack"),
    "assortment": ("assortment", "platter", "thali", "sharing"),
    "drink": ("drink", "cooler", "beverage", "coffee", "tea bar"),
    "main": ("curries", "mains", "biryani", "entree", "wok"),
    "breakfast": ("breakfast",),
    "soup": ("soup",),
    "salad": ("salad",),
    "bread": ("bread",),
    "side": ("side", "accompaniment"),
}
SYNONYMS = {
    "desserts": "dessert",
    "sweets": "dessert",
    "sweet": "dessert",
    "appetizer": "starter",
    "appetiser": "starter",
    "appetizers": "starter",
    "starters": "starter",
    "platters": "assortment",
    "platter": "assortment",
    "assorted": "assortment",
    "assortments": "assortment",
    "drinks": "drink",
    "beverages": "drink",
    "beverage": "drink",
    "soups": "soup",
    "salads": "salad",
    "breads": "bread",
    "sides": "side",
    "spiced": "spicy",
    "fiery": "spicy",
    "hot": "hot",
    "tart": "tangy",
    "crunchy": "crispy",
    "crisp": "crispy",
    "chilled": "cold",
    "aubergine": "eggplant",
    "prawns": "prawn",
    "noodles": "noodle",
    "mushrooms": "mushroom",
}
PRICE = re.compile(
    r"\b(under|below|less than|cheaper than|up to|at most|within|budget(?: of)?|maximum|max)\s*"
    r"(?:₹|\$|€|£|rs\.?|inr|usd|eur|gbp)?\s*(\d+(?:,\d{2,3})*(?:\.\d{1,2})?)(?!\d|[.,]\d)"
)


def english_text(value):
    value = normalize(value).replace("।", " ").replace("॥", " ")
    for original, replacement in TRANSLATE.items():
        value = value.replace(original, replacement)
    return re.sub(
        r"(?:₹\s*)?(\d+)\s*(?:rupees?\s*)?(?:से कम|se kam|के अंदर|ke andar)",
        r"under \1",
        value,
    )


def tokens(s):
    return {
        SYNONYMS.get(w, w)
        for w in WORDS.findall(s)
        if w not in FILLER and not w.isdecimal()
    }


def price_caps(s):
    return [
        (
            int(Decimal(m[2].replace(",", "")) * 100),
            m[1] not in {"under", "below", "less than", "cheaper than"},
        )
        for m in PRICE.finditer(s)
    ]


DIETS = {"vegan", "vegetarian", "non-vegetarian", "unspecified"}
TIME = re.compile(
    r"\b(under|below|less than|up to|at most|within|in)\s+(\d+)\s*(?:minutes?|mins?|मिनट)\b"
)
ORDINAL = re.compile(
    r"\b(first|1st|second|2nd|third|3rd|fourth|4th|pehla|dusra|teesra)\b|पहला|दूसरा|तीसरा"
)
POSITIONS = (
    dict.fromkeys(("first", "1st", "pehla", "पहला"), 0)
    | dict.fromkeys(("second", "2nd", "dusra", "दूसरा"), 1)
    | dict.fromkeys(("third", "3rd", "teesra", "तीसरा"), 2)
    | {"fourth": 3, "4th": 3}
)
REFER = re.compile(
    r"\b(?:these|those|them|that one|this one|of the above|from that list|inme|inmein)\b|इनमें"
)
CHEAP = re.compile(
    r"\b(?:cheapest|cheaper|least expensive|lowest price|sasta|sasti)\b|सस्ता|सस्ती"
)
QUICK = re.compile(r"\b(?:quickest|fastest|shortest wait|jaldi)\b|जल्दी")
REFINE = re.compile(
    r"^(?:only|just|make (?:it|that)|under|below|within|up to|at most)\s"
)
DETAIL = re.compile(
    r"\b(?:ingredients?|what.s in|what is in|what goes into|tell me about|what about|contains?|how much|how long)\b"
)
FOLLOW_FILLER = {
    "among",
    "these",
    "those",
    "them",
    "ones",
    "one",
    "instead",
    "just",
    "make",
    "keep",
    "then",
    "about",
    "same",
    "cheaper",
    "lowest",
    "fastest",
    "quickest",
    "much",
    "now",
}


def follow_up(question, has_context):
    """Classify references before interpreting a new dish search."""
    q = english_text(question).strip(" .?!")
    positions = list(dict.fromkeys(POSITIONS[m[0]] for m in ORDINAL.finditer(q)))
    compare = bool(re.search(r"\bcompare\b|तुलना", q))
    if compare and re.search(r"\bfirst (?:two|2)\b", q):
        positions = [0, 1]
    refers = bool(REFER.search(q) or positions)
    if compare and (refers or q == "compare"):
        return "compare", positions or [0, 1]
    if CHEAP.search(q) and (
        refers
        or has_context
        and re.fullmatch(
            r"(?:.*?\b(?:something|anything) )?(?:cheaper|cheapest|least expensive|lowest price|sasta|sasti)",
            q,
        )
    ):
        return "price", []
    if QUICK.search(q) and (refers or has_context and QUICK.fullmatch(q)):
        return "time", []
    if positions:
        return "detail", positions[:1]
    if re.match(
        r"^(?:does|can|could|will) (?:it|that|this) (?:contain|include|have)\b", q
    ):
        return "single", []
    if re.fullmatch(
        r"(?:what.s in (?:it|that)|what is in (?:it|that)|tell me about it|ingredients|how much is it|how long does it take)",
        q,
    ) or (DETAIL.search(q) and re.search(r"\b(?:this|that) one\b", q)):
        return "single", []
    if refers or (has_context and REFINE.search(q)):
        return "refine", []
    return "search", []


def search_limits(*queries, previous=None):
    diet = set(previous["diets"]) if previous else DIETS.copy()
    prices = (
        []
        if not previous or previous["price_ceiling"] is None
        else [previous["price_ceiling"]]
    )
    minutes = (
        []
        if not previous or previous["minute_ceiling"] is None
        else [previous["minute_ceiling"]]
    )
    for raw in queries:
        q = english_text(raw)
        if re.search(r"\bnon\s?veg(?:etarian)?\b", q):
            diet &= {"non-vegetarian"}
        elif re.search(r"\bvegan\b", q):
            diet &= {"vegan"}
        elif re.search(r"\bveg(?:etarian)?\b", q):
            diet &= {"vegan", "vegetarian"}
        for match in TIME.finditer(q):
            minutes.append(
                min(601, int(match[2])) - (match[1] in {"under", "below", "less than"})
            )
        for limit, inclusive in price_caps(TIME.sub(" ", q)):
            prices.append(min(100_000_000, limit - (not inclusive)))
    return {
        "diets": sorted(diet),
        "price_ceiling": min(prices, default=None),
        "minute_ceiling": min(minutes, default=None),
    }


def within_limits(row, limits):
    price, minutes = limits["price_ceiling"], limits["minute_ceiling"]
    return (
        row["dietary"] in limits["diets"]
        and (price is None or row["price"] <= price)
        and (minutes is None or 0 < row.get("minutes", 0) <= minutes)
    )


def rank_all(items, question):
    q = english_text(question)
    keywords = QUICK.sub(" ", CHEAP.sub(" ", PRICE.sub(" ", TIME.sub(" ", q))))
    terms = tokens(keywords) - FOLLOW_FILLER
    cheapest = bool(CHEAP.search(q) or terms & {"cheap", "affordable", "budget"})
    quickest = bool(QUICK.search(q))
    if quickest:
        items = [i for i in items if i.get("minutes", 0) > 0]
    terms -= {
        "cheapest",
        "cheap",
        "affordable",
        "first",
        "sasta",
        "sasti",
        "jaldi",
        "price",
    }
    requested = {c for c in COURSES if c in terms}
    categories = {english_text(i["category"]) for i in items}
    known = {
        c for c in requested if any(w in cat for w in COURSES[c] for cat in categories)
    }
    terms -= known
    named = [
        i
        for i in items
        if re.search(r"(?<!\w)" + re.escape(normalize(i["name"])) + r"(?!\w)", q)
    ]
    if named:
        return sorted(named, key=lambda i: (-len(i["name"]), i["id"]))
    scores = []
    for row in items:
        if "seafood" in terms:
            marine = detected(row["ingredients"]) & {"fish", "mollusc", "crustacean"}
            if not marine:
                continue
        category = english_text(row["category"])
        if known and not any(w in category for c in known for w in COURSES[c]):
            continue
        name = tokens(english_text(row["name"]))
        category_words = tokens(category)
        description = tokens(english_text(row["description"]))
        ingredients = tokens(english_text(row["ingredients"]))
        score = (
            8 * len(terms & name)
            + 4 * len(terms & category_words)
            + 2 * len(terms & description)
            + len(terms & ingredients)
        )
        if terms and not score:
            continue
        scores.append((score, row))
    scores.sort(
        key=lambda pair: (
            pair[1]["price"] if cheapest else 0,
            pair[1]["minutes"] if quickest else 0,
            -pair[0],
            not pair[1]["featured"],
            pair[1]["name"],
        )
    )
    return [row for _, row in scores]
