"""Licensed illustrations for fictional stops. People in photos are not identified as hosts."""

from urllib.parse import quote

from .demo_stops import CRAFTS, HOSTS, MEALS

# Commons file, author, licence (CC BY-SA version or CC0), English and Nepali captions.
PHOTOS = {
    "dhikri": ("Dhikri_Tharu_Food.jpg", "Janak Bhatta", "4.0", "Dhikri", "ढिक्री"),
    "milk": (
        "Foxtail_millet_kheer.jpg",
        "Medhi jyoti",
        "4.0",
        "Foxtail millet kheer",
        "कागुनोको खिर",
    ),
    "lokta": (
        "Fabrication_papier_lokta.jpg",
        "Gozitano",
        "4.0",
        "Lokta papermaking",
        "लोक्टा कागज बनाउने काम",
    ),
    "loom": ("Loom_nepal.jpg", "Krish Dulal", "3.0", "A loom in Nepal", "नेपालको तान"),
    "wool": (
        "Winding_of_the_wool_in_Nepal.jpg",
        "Peter van der Sluijs",
        "3.0",
        "Winding wool in Nepal",
        "ऊनको डल्लो बनाउँदै",
    ),
    "apple": (
        "Apple_garden,Mustang,Nepal.jpg",
        "Misan Rai",
        "4.0",
        "Apple orchard, Mustang",
        "स्याउबारी, मुस्ताङ",
    ),
    "apples": (
        "Mustang_Apples.jpg",
        "Pratap Baniya",
        "4.0",
        "Apples from Mustang",
        "मुस्ताङका स्याउ",
    ),
    "batuk": (
        "Batuk_(Nepali_Lentil_Bread_or_Doughnut).jpg",
        "SristiAwasthi21",
        "CC0",
        "Batuk",
        "बटुक",
    ),
    "maize": ("Maize_cob.jpg", "Azorbli", "4.0", "Maize cob", "मकैको घोगा"),
    "banana": (
        "Banana_Plantation_Kolli_hills_JEG3436.jpg",
        "PJeganathan",
        "4.0",
        "Banana plantation, Kolli Hills, India",
        "केराबारी, कोल्ली हिल्स, भारत",
    ),
    "dadeldhura": (
        "View_from_AmarGadi_DadelDhura.jpg",
        "Imsurit",
        "4.0",
        "Amargadhi, Dadeldhura",
        "अमरगढी, डडेलधुरा",
    ),
    "baitadi": (
        "Patan_valley_in_the_Baitadi_district_of_Nepal.jpg",
        "Nirajan pant",
        "4.0",
        "Patan valley, Baitadi",
        "पाटन उपत्यका, बैतडी",
    ),
    "darchula": ("Darchula.jpg", "Dr. Unknown", "4.0", "Darchula", "दार्चुला"),
    "doti": (
        "Dipayal.jpg",
        "Bhaskar Pyakurel",
        "2.0",
        "Seti valley, Dipayal",
        "सेती उपत्यका, दिपायल",
    ),
    "bajhang": (
        "16-09-01_164250_Nepal_Bajhang_Looking_E_Over_Chainpur_Bazaar.jpg",
        "Awasman",
        "4.0",
        "Chainpur, Bajhang",
        "चैनपुर, बझाङ",
    ),
    "achham": (
        "A_view_of_Sanfebagar.jpg",
        "Redpandamoon",
        "4.0",
        "Sanfebagar, Achham",
        "साँफेबगर, अछाम",
    ),
    "bajura": (
        "Badimalika_Temple_4186M,_Bajura,_Nepal.jpg",
        "sigdelsanjog",
        "4.0",
        "Badimalika, Bajura",
        "बडीमालिका, बाजुरा",
    ),
    "lunch": ("Nepali_Dal_Bhat.JPG", "Smnbhattarai", "4.0", "Dal bhat", "दालभात"),
    "breakfast": (
        "Sel_Roti_made_at_Solukhumbu,_Nepal.jpg",
        "Iamsumantmg",
        "4.0",
        "Sel roti, Solukhumbu",
        "सेलरोटी, सोलुखुम्बु",
    ),
    "basket": (
        "Local_Bamboo_basket.jpg",
        "Yeshwanth Dewan",
        "4.0",
        "Bamboo basket",
        "बाँसको टोकरी",
    ),
    "weave": (
        "Dhaka_weaving_machine.JPG",
        "Shree Krishna Dhital",
        "3.0",
        "Dhaka loom",
        "ढाका बुन्ने तान",
    ),
    "stay": (
        "Ghale_gau,_Lamjung.JPG",
        "Gaurab",
        "3.0",
        "Ghale Gaun, Lamjung",
        "घलेगाउँ, लमजुङ",
    ),
    "farm": ("Balthali.jpg", "Gaurav_Dhwaj_Khadka", "4.0", "Balthali", "बल्थली"),
    "park": (
        "Shuklaphanta_Grasslands.jpg",
        "MITESHSTHA",
        "4.0",
        "Shuklaphanta grassland",
        "शुक्लाफाँटाको घाँसे मैदान",
    ),
    "karnali": (
        "Karnali_Bridge_Karnali_River_Chisapani_Kailali_Pradesh_7_Nepal_Rajesh_Dhungana_(41).jpg",
        "Rajesh Dhungana",
        "4.0",
        "Karnali Bridge, Chisapani",
        "कर्णाली पुल, चिसापानी",
    ),
    "fort": (
        "AmarGadi_DadelDhura.jpg",
        "Imsurit",
        "4.0",
        "Amargadhi, Dadeldhura",
        "अमरगढी, डडेलधुरा",
    ),
    "flatlands": (
        "Flatlands_in_the_hills_of_Far_West_Nepal,_Patan,_Baitadi.jpg",
        "Vijaythapa333",
        "4.0",
        "Patan, Baitadi",
        "पाटन, बैतडी",
    ),
    "mountains": (
        "Mountain,_Village,_and_River_Landscape_of_Darchula_in_Api_Nampa_Conservation_Area.jpg",
        "Sunuwargr",
        "4.0",
        "Api Nampa, Darchula",
        "अपि नाम्पा, दार्चुला",
    ),
    "temple": (
        "Shree_Shaileshwori_Temple.jpg",
        "Gaurav Dhwaj Khadka",
        "4.0",
        "Shaileshwori Temple, Silgadhi",
        "शैलेश्वरी मन्दिर, सिलगढी",
    ),
    "valley": (
        "City_Of_Chainpur.jpg",
        "Abhishek Thapa Kshetri",
        "4.0",
        "Chainpur, Bajhang",
        "चैनपुर, बझाङ",
    ),
    "lake": (
        "Ramaroshan,_Achham_,_Nepal.jpg",
        "Aditya Pal",
        "4.0",
        "Ramaroshan, Achham",
        "रामारोशन, अछाम",
    ),
    "hills": (
        "Badimalika_Temple,_Bajura,_Nepal.jpg",
        "sigdelsanjog",
        "4.0",
        "Badimalika, Bajura",
        "बडीमालिका, बाजुरा",
    ),
    "fruit": (
        "Orange_farming_Nepal.jpg",
        "Krish Dulal",
        "3.0",
        "Orange farming in Nepal",
        "सुन्तला खेती",
    ),
    "pottery": (
        "Clay_pot_Bhaktapur.jpg",
        "Gita Dhoj Karki",
        "4.0",
        "Clay pots, Bhaktapur",
        "माटाका भाँडा, भक्तपुर",
    ),
    "ghodaghodi": (
        "Ghoda_ghodi_lake,_Kailali.JPG",
        "Gagan Raj Rai",
        "3.0",
        "Ghodaghodi Lake, Kailali",
        "घोडाघोडी ताल, कैलाली",
    ),
    "dodhara": (
        "Chadani_Dodhara_Suspension_Bridge.JPG",
        "Shivagoutam",
        "3.0",
        "Dodhara Chandani bridge",
        "दोधारा चाँदनी पुल",
    ),
}

MEAL_PICTURES = {dish[0][0]: dish[2] for dish in MEALS.values()}
CRAFT_PICTURES = {
    title[0]: photo for a, b, photo in CRAFTS.values() for title in (a, b)
}
CONTROLLED = {"Reed Valley": "basket", "Orchard Hill": "fruit", "Clay Bend": "pottery"}


def credit(key):
    filename, author, version, en, ne = PHOTOS[key]
    return {
        "key": key,
        "source": "https://commons.wikimedia.org/wiki/File:" + quote(filename),
        "author": author,
        "version": version,
        "en": en,
        "ne": ne,
    }


def community_photo(title):
    key = CONTROLLED.get(title)
    host = HOSTS.get(title.partition(" · ")[0])
    if host:
        key = host.photo
    return credit(key) if key else None


def illustration(item):
    scene = item["community"].get("illustration")
    if not scene or item.get("image"):
        return
    text = item["title"].casefold()
    category = item["category"]
    key = scene["key"]
    if item["title"] in MEAL_PICTURES:
        key = MEAL_PICTURES[item["title"]]
    elif item["title"] in CRAFT_PICTURES:
        key = CRAFT_PICTURES[item["title"]]
    elif category == "meal":
        key = "breakfast" if "breakfast" in text or "sel roti" in text else "lunch"
    elif category == "stay":
        key = "stay"
    elif category == "farm":
        key = (
            "apple"
            if "apple" in text
            else "banana"
            if "banana" in text
            else "fruit"
            if "orchard" in text
            else "farm"
        )
    elif category in ("workshop", "product"):
        if "clay" in text or "potter" in text:
            key = "pottery"
        elif "fruit" in text:
            key = "fruit"
        elif "bamboo" in text or "basket" in text:
            key = "basket"
        else:
            key = "weave"
    elif "wildlife" in text:
        key = "park"
    item["illustration"] = credit(key)
