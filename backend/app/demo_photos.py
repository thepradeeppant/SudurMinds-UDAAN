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

# Original catalogue illustrations for the fictional pilot. They do not document
# actual providers, addresses or visitor experiences.
SCENES = {
    "baskets": ("Bamboo market baskets", "बाँसका टोकरी"),
    "tray": ("Flat bamboo tray", "बाँसको नाङ्लो"),
    "pouch": ("Woven pouch", "बुनिएको थैली"),
    "tote": ("Cotton shopping bag", "कपडाको झोला"),
    "journal": ("Handbound notebook", "हातले सिएको कापी"),
    "cards": ("Pressed flower cards", "फूलका कार्ड"),
    "pancakes": ("Banana pancakes with tea", "केराको प्यानकेक र चिया"),
    "kheer": ("Rice kheer with pickle", "खिर र अचार"),
    "cornbread": ("Maize roti and greens", "मकैको रोटी र साग"),
    "room": ("Homestay bedroom", "घरबासको कोठा"),
    "stories": ("Evening storytelling", "साँझको कथाकथन"),
    "bazaar": ("Local produce market", "स्थानीय हाटबजार"),
    "roti": ("Rice flatbread", "चामलको रोटी"),
    "khariya": ("Taro leaf rolls with rice", "खरिया र भात"),
    "dubka": ("Black gram dumplings and rice", "मासको डुब्का र भात"),
    "guldu": ("Buckwheat dumplings and greens", "फापरको गुल्डु र साग"),
    "chips": ("Banana snack box", "केराको खाजा"),
    "dried": ("Dried apple slices", "सुकाएको स्याउ"),
    "mat": ("Woven wool mat", "ऊनको चकटी"),
    "cap": ("Knitted wool cap", "ऊनी टोपी"),
    "bookmark": ("Woven bookmark", "बुनिएको पुस्तकचिनो"),
    "sewing": ("Stitching a cloth bag", "कपडाको झोला सिलाउँदै"),
    "knitting": ("Knitting wool", "ऊन बुनाइ"),
    "garden": ("Kitchen garden", "करेसाबारी"),
    "cup": ("Clay tea cup", "माटोको कप"),
    "fruitbox": ("Seasonal fruit box", "मौसमी फलफूलको बाकस"),
    "dinner": ("Evening meal", "बेलुकाको खाना"),
    "picnic": ("Picnic lunch", "पिकनिक खाना"),
    "hikers": ("Guided walk", "पथप्रदर्शकसँग पैदल यात्रा"),
    "lane": ("Village lane", "गाउँको गल्ली"),
    "paddy": ("Footpath through rice fields", "धानखेतको बाटो"),
    "teashop": ("Roadside breakfast stall", "सडक छेउको खाजा पसल"),
    "crafts": ("Local craft stalls", "स्थानीय हस्तकला पसल"),
    "binding": ("Hand binding a notebook", "हातले कापी सिलाउँदै"),
    "folding": ("Folding handmade paper", "हातेकागज पट्याउँदै"),
    "courtyard": ("Hill homestay courtyard", "पहाडी घरबासको आँगन"),
}

MEAL_PICTURES = {dish[0][0]: dish[2] for dish in MEALS.values()}
PRODUCTS = {
    "tray": "tray", "basket": "baskets", "loom": "pouch", "bag": "tote",
    "paper": "cards", "book": "journal", "fruit": "chips", "apple": "dried",
    "wool": "mat", "knit": "cap", "allo": "bookmark",
}
WORKSHOPS = {
    "knit": "knitting", "bag": "sewing", "paper": "folding",
    "book": "binding", "fruit": "fruitbox",
}
CRAFT_PICTURES = {}
for craft, (workshop, product, photo) in CRAFTS.items():
    CRAFT_PICTURES[workshop[0]] = WORKSHOPS.get(craft, photo)
    CRAFT_PICTURES[product[0]] = PRODUCTS[craft]
CRAFT_PICTURES.update({
    "Bamboo basket": "baskets", "Handmade bag": "tote",
    "Handmade souvenir": "pouch", "Seasonal fruit box": "fruitbox",
    "Clay cup": "cup", "Traditional art studio": "crafts",
})
MEAL_PICTURES.update({"Local dinner": "dinner", "Picnic lunch": "picnic"})
CONTROLLED = {"Reed Valley": "basket", "Orchard Hill": "fruit", "Clay Bend": "pottery"}


def credit(key):
    if key in SCENES:
        en, ne = SCENES[key]
        return {"key": key, "en": en, "ne": ne}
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
        key = "courtyard" if key in {"fort", "doti", "achham", "bajhang", "mountains", "bajura", "lake", "darchula", "valley"} else "room"
    elif category == "culture":
        key = "stories"
    elif category == "guide":
        if "wildlife" in text:
            key = "park"
        elif "breakfast" in text or "kitchens" in text:
            key = "teashop"
        elif "craft" in text:
            key = "crafts"
        elif "fruit stalls" in text:
            key = "fruitbox"
        elif "paddy" in text or "field edges" in text:
            key = "paddy"
        elif "grain" in text:
            key = "maize"
        elif "weavers" in text:
            key = "loom"
        elif any(term in text for term in ("bazaar", "market", "stalls")):
            key = "bazaar"
        elif "bridge" in text:
            key = "karnali"
        elif "orchard" in text:
            key = "banana"
        elif any(term in text for term in ("garden", "farm", "field")):
            key = "garden"
        elif "river" in text:
            key = "mountains"
        elif "lanes" in text or "village" in text or "neighbourhood" in text:
            key = "lane"
        elif key not in {"achham", "doti"}:
            key = "hikers"
    elif category == "farm":
        key = (
            "apple"
            if "apple" in text
            else "banana"
            if "banana" in text
            else "fruit"
            if "orchard" in text
            else "garden"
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
    item["illustration"] = credit(key)
