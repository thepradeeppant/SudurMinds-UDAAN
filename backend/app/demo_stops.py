"""Fictional host groups and sample menus. The separate guide contains public references."""

from typing import NamedTuple

Pair = tuple[str, str]


class Host(NamedTuple):
    group: Pair
    reading: Pair
    meals: Pair
    craft: str
    photo: str
    walk: Pair
    intro: Pair


HOSTS = {
    "Dhangadhi": Host(
        ("Mohana Market Circle", "मोहना बजार समूह"),
        ("mohana", "tharu"),
        ("sel", "dhikri"),
        "loom",
        "bazaar",
        ("Morning bazaar", "बिहानी बजार"),
        (
            "Browse the morning market and try dhikri with seasonal greens.",
            "बिहानी बजार घुम्नुहोस् र मौसमी सागसँग ढिक्री चाख्नुहोस्।",
        ),
    ),
    "Attariya": Host(
        ("Chure Garden Collective", "चुरे बगैँचा समूह"),
        ("mohana", "lake"),
        ("anadi", "dal"),
        "basket",
        "garden",
        ("Garden lanes", "बगैँचाका गल्ली"),
        (
            "Meet a vegetable grower and collect a handwoven basket on the way out.",
            "तरकारी किसान भेट्नुहोस् र फर्कँदा हातले बुनेको टोकरी लिनुहोस्।",
        ),
    ),
    "Chaumala": Host(
        ("Bamboo Weavers", "बाँसका शिल्पी"),
        ("tharu", "lake"),
        ("sel", "dhikri"),
        "tray",
        "basket",
        ("Craft lanes", "शिल्प बस्ती"),
        (
            "Weave the rim of a bamboo tray with a maker before lunch.",
            "खानाअघि शिल्पीसँग बाँसको नाङ्लोको बिट बुन्न सिक्नुहोस्।",
        ),
    ),
    "Masuriya": Host(
        ("Wetland Kitchen", "सिमसार भान्सा"),
        ("lake", "tharu"),
        ("anadi", "taro"),
        "loom",
        "khariya",
        ("Vegetable gardens", "तरकारी बारी"),
        (
            "Compare rice varieties in the kitchen and visit the vegetable beds.",
            "भान्सामा चामलका प्रकार चिन्नुहोस् र तरकारीका क्यारी हेर्नुहोस्।",
        ),
    ),
    "Lamki Chuha": Host(
        ("Karnali Breakfast Club", "कर्णाली नास्ता समूह"),
        ("banana", "lake"),
        ("sel", "dal"),
        "bag",
        "breakfast",
        ("Breakfast stalls", "नास्ता पसल"),
        (
            "Share sel roti and tea before the drive towards Tikapur.",
            "टीकापुरतिर लाग्नुअघि सेलरोटी र चिया खानुहोस्।",
        ),
    ),
    "Tikapur": Host(
        ("Banana Growers", "केरा किसान समूह"),
        ("banana", "tharu"),
        ("banana", "dhikri"),
        "fruit",
        "banana",
        ("Orchard paths", "फलफूल बारी"),
        (
            "Taste a banana breakfast and learn to pack fruit for the journey home.",
            "केराको नास्ता चाख्नुहोस् र यात्राका लागि फलफूल प्याक गर्न सिक्नुहोस्।",
        ),
    ),
    "Chisapani": Host(
        ("Bridge View Kitchen", "पुलछेउ भान्सा"),
        ("banana", "lake"),
        ("anadi", "dal"),
        "tray",
        "karnali",
        ("Bridge viewpoints", "पुल देखिने ठाउँ"),
        (
            "Sketch the Karnali bridge from the town side and stop for a rice flatbread.",
            "बजारबाट कर्णाली पुलको चित्र बनाउनुहोस् र अनदीको रोटी खान रोक्नुहोस्।",
        ),
    ),
    "Godawari": Host(
        ("Chure Foothill Hosts", "चुरे फेदी आतिथ्य समूह"),
        ("mohana", "tharu"),
        ("sel", "taro"),
        "basket",
        "garden",
        ("Foothill paths", "फेदीका बाटा"),
        (
            "Walk among small gardens and try wrapping a bamboo handle.",
            "साना बारी घुम्नुहोस् र बाँसको टोकरीमा समाउने बिँड लगाउन सिक्नुहोस्।",
        ),
    ),
    "Mahendranagar": Host(
        ("Mahakali Makers", "महाकाली शिल्प समूह"),
        ("bridge", "park"),
        ("sel", "dhikri"),
        "loom",
        "dodhara",
        ("Market lanes", "बजारका गल्ली"),
        (
            "Learn a thread pattern and hear how the bridge changed local journeys.",
            "धागोको बुट्टा बुन्न सिक्नुहोस् र पुलले स्थानीय यात्रामा ल्याएको परिवर्तन सुन्नुहोस्।",
        ),
    ),
    "Daiji": Host(
        ("Grassland Kitchen", "फाँटको भान्सा"),
        ("park", "tharu"),
        ("anadi", "taro"),
        "tray",
        "park",
        ("Field edges", "खेतका डिल"),
        (
            "Meet a grower at the edge of the fields and try a taro-leaf lunch.",
            "खेतको डिलमा किसान भेट्नुहोस् र पिँडालुको पातको परिकार चाख्नुहोस्।",
        ),
    ),
    "Beldadi": Host(
        ("Rice Growers Circle", "धान किसान समूह"),
        ("tharu", "park"),
        ("anadi", "dhikri"),
        "basket",
        "dhikri",
        ("Paddy lanes", "धानखेतको बाटो"),
        (
            "Follow rice from the grain store to a plate of steamed dhikri.",
            "भकारीको धानबाट बाफमा पकाएको ढिक्रीसम्मको कथा बुझ्नुहोस्।",
        ),
    ),
    "Kaluwapur": Host(
        ("Market Garden Hosts", "हाटबजार बारी समूह"),
        ("park", "bridge"),
        ("sel", "dal"),
        "bag",
        "bazaar",
        ("Produce stalls", "तरकारी बजार"),
        (
            "Join a market walk and pick up a cloth bag sewn by a local maker.",
            "हाट घुम्नुहोस् र स्थानीयले सिएको कपडाको झोला लिनुहोस्।",
        ),
    ),
    "Amargadhi": Host(
        ("Fort Lane Collective", "किल्ला गल्ली समूह"),
        ("fort", "ugra"),
        ("rice", "dubka"),
        "book",
        "fort",
        ("Old bazaar", "पुरानो बजार"),
        (
            "Explore the old bazaar and bind a pocket journal for sketches of the hills.",
            "पुरानो बजार घुम्नुहोस् र पहाडको चित्र कोर्न सानो डायरी बनाउन सिक्नुहोस्।",
        ),
    ),
    "Syauli": Host(
        ("Hill Road Kitchen", "पहाडी बाटो भान्सा"),
        ("rice", "fort"),
        ("rice", "dal"),
        "basket",
        "kheer",
        ("Hillside gardens", "पाखाका बारी"),
        (
            "Break the drive for rice pudding and a walk among hillside gardens.",
            "यात्रामा खिर खान रोक्नुहोस् र पाखाका बारी घुम्नुहोस्।",
        ),
    ),
    "Jogbudha": Host(
        ("Valley Craft Circle", "उपत्यका शिल्प समूह"),
        ("ugra", "fort"),
        ("sel", "dubka"),
        "tray",
        "basket",
        ("Valley farms", "उपत्यकाका खेत"),
        (
            "Spend the morning with basket makers and learn how a tray takes shape.",
            "बिहान बाँसका शिल्पी भेट्नुहोस् र नाङ्लो बनाउने तरिका बुझ्नुहोस्।",
        ),
    ),
    "Sahukharka Dadeldhura": Host(
        ("Bhimdatta Kheer Kitchen", "भीमदत्त खिर भान्सा"),
        ("rice", "ugra"),
        ("rice", "dubka"),
        "bag",
        "kheer",
        ("Roadside kitchens", "सडकछेउका भान्सा"),
        (
            "Try sweet rice pudding with radish pickle on a slow morning stop.",
            "बिहान फुर्सदले मुलाको अचारसँग गुलियो खिर चाख्नुहोस्।",
        ),
    ),
    "Dasharathchand": Host(
        ("Hillside Paper Makers", "पहाडी कागज शिल्पी"),
        ("tripura", "paper"),
        ("batuk", "corn"),
        "book",
        "journal",
        ("Bazaar steps", "बजारका सिँढी"),
        (
            "Climb the bazaar steps and learn to stitch handmade paper into a notebook.",
            "बजारका सिँढी चढ्नुहोस् र हातेकागजको कापी सिउन सिक्नुहोस्।",
        ),
    ),
    "Patan": Host(
        ("Valley Grain Kitchen", "पाटन अन्न भान्सा"),
        ("maize", "tripura"),
        ("batuk", "corn"),
        "loom",
        "baitadi",
        ("Valley fields", "उपत्यकाका खेत"),
        (
            "Meet a host in the valley for batuk, maize roti and a walk between fields.",
            "उपत्यकामा स्थानीयसँग बटुक र मकैको रोटी चाख्नुहोस् अनि खेत घुम्नुहोस्।",
        ),
    ),
    "Satbanjh": Host(
        ("Ridge Paper Studio", "डाँडा कागज समूह"),
        ("paper", "maize"),
        ("batuk", "dubka"),
        "paper",
        "lokta",
        ("Ridge market", "डाँडाको बजार"),
        (
            "Fold a set of paper cards and try a bowl of black gram dubka.",
            "हातेकागजका कार्ड बनाउन सिक्नुहोस् र मासको डुब्का चाख्नुहोस्।",
        ),
    ),
    "Khodpe": Host(
        ("Hill Market Hosts", "लेकाली बजार समूह"),
        ("maize", "tripura"),
        ("sel", "corn"),
        "basket",
        "maize",
        ("Grain market", "अन्न बजार"),
        (
            "Compare grain at the market, then sit down for maize roti with greens.",
            "बजारमा अन्नका किसिम हेर्नुहोस् र सागसँग मकैको रोटी खानुहोस्।",
        ),
    ),
    "Darchula Khalanga": Host(
        ("Mahakali Wool Weavers", "महाकाली ऊन बुनकर"),
        ("wool", "api"),
        ("sel", "dubka"),
        "wool",
        "darchula",
        ("Riverside market", "नदी किनारको बजार"),
        (
            "Learn the first rows of a wool pattern and hear stories of mountain trade.",
            "ऊनको बुट्टा बुन्न सुरु गर्नुहोस् र हिमाली व्यापारका कथा सुन्नुहोस्।",
        ),
    ),
    "Gokuleshwar": Host(
        ("Chameliya Fibre Circle", "चमेलिया रेशा समूह"),
        ("cham", "allo"),
        ("batuk", "dal"),
        "allo",
        "mountains",
        ("Bridge market", "पुलछेउको बजार"),
        (
            "Compare spun allo and cotton threads at a small weaving table.",
            "सानो तानमा अल्लो र कपासका धागोको फरक बुझ्नुहोस्।",
        ),
    ),
    "Dattu": Host(
        ("River Loom Collective", "नदीकिनार तान समूह"),
        ("allo", "wool"),
        ("sel", "guldu"),
        "allo",
        "loom",
        ("River lanes", "नदीछेउका गल्ली"),
        (
            "Practise weaving a narrow band with plant fibre and take home a bookmark.",
            "वनस्पतिको रेशाबाट सानो पट्टी बुन्नुहोस् र पुस्तकचिनो लिनुहोस्।",
        ),
    ),
    "Dethala": Host(
        ("Hillside Knitters", "पहाडी बुनकर"),
        ("wool", "cham"),
        ("batuk", "dubka"),
        "knit",
        "knitting",
        ("Village paths", "गाउँका बाटा"),
        (
            "Wind wool into a ball and learn a few stitches from a knitter.",
            "ऊनको डल्लो बनाउनुहोस् र बुनकरसँग केही फन्दा बुन्न सिक्नुहोस्।",
        ),
    ),
    "Dipayal": Host(
        ("Seti Millet Kitchen", "सेती कागुनो भान्सा"),
        ("seti", "millet"),
        ("millet", "dubka"),
        "loom",
        "doti",
        ("Seti valley", "सेती उपत्यका"),
        (
            "Taste foxtail millet kheer and hear how families cook the grain.",
            "कागुनोको खिर चाख्नुहोस् र घरमा कागुनो पकाउने तरिका सुन्नुहोस्।",
        ),
    ),
    "Silgadhi": Host(
        ("Shaileshwari Bazaar Hosts", "शैलेश्वरी बजार समूह"),
        ("shail", "millet"),
        ("millet", "corn"),
        "bag",
        "temple",
        ("Hill bazaar", "पहाडी बजार"),
        (
            "Walk the hill bazaar and visit a stitching circle before lunch.",
            "पहाडी बजार घुम्नुहोस् र खानाअघि सिलाइ समूह भेट्नुहोस्।",
        ),
    ),
    "Jhigrana": Host(
        ("Trailhead Kitchen", "पदयात्रा भान्सा"),
        ("khap", "millet"),
        ("millet", "dal"),
        "knit",
        "milk",
        ("Trailhead village", "पदयात्रा बस्ती"),
        (
            "Stop for warm millet pudding and a short village walk before the trail.",
            "पदयात्राअघि तातो कागुनोको खिर खानुहोस् र बस्ती घुम्नुहोस्।",
        ),
    ),
    "BP Nagar": Host(
        ("Seti Garden Circle", "सेती बारी समूह"),
        ("seti", "grains"),
        ("sel", "dubka"),
        "basket",
        "garden",
        ("Kitchen gardens", "करेसाबारी"),
        (
            "See a kitchen garden, then try black gram dumplings with rice.",
            "करेसाबारी घुमेर भातसँग मासको डुब्का चाख्नुहोस्।",
        ),
    ),
    "Chainpur": Host(
        ("Seti Paper Collective", "सेती कागज समूह"),
        ("spring", "paper"),
        ("batuk", "dubka"),
        "paper",
        "bajhang",
        ("Town lanes", "बस्तीका गल्ली"),
        (
            "Make a handwritten postcard and listen to stories about the Seti valley.",
            "पोस्टकार्ड बनाएर हातले लेख्नुहोस् र सेती उपत्यकाका कथा सुन्नुहोस्।",
        ),
    ),
    "Sunkuda": Host(
        ("Hillside Growers", "पाखाबारी किसान समूह"),
        ("spring", "grains"),
        ("sel", "guldu"),
        "tray",
        "garden",
        ("Farm lanes", "खेतबारीका बाटा"),
        (
            "Walk the vegetable plots and ask how buckwheat is turned into guldu.",
            "तरकारी बारी घुम्नुहोस् र फापरको गुल्डु कसरी बन्छ बुझ्नुहोस्।",
        ),
    ),
    "Deura": Host(
        ("River Market Makers", "नदी बजार शिल्पी"),
        ("paper", "spring"),
        ("batuk", "dal"),
        "book",
        "journal",
        ("Craft stalls", "शिल्प पसल"),
        (
            "Browse the stalls and bind a small journal with a paper cover.",
            "पसल घुम्नुहोस् र कागजको गाता भएको सानो डायरी बनाउन सिक्नुहोस्।",
        ),
    ),
    "Jhota": Host(
        ("Valley Loom House", "उपत्यका तानघर"),
        ("grains", "spring"),
        ("sel", "dubka"),
        "wool",
        "wool",
        ("Weavers’ lanes", "बुनकर बस्ती"),
        (
            "Sit with a weaver to practise a wool border before stopping for lunch.",
            "खानाअघि बुनकरसँग ऊनको किनारा बुन्न सिक्नुहोस्।",
        ),
    ),
    "Mangalsen": Host(
        ("Ramaroshan Story Circle", "रामारोशन कथा समूह"),
        ("rama", "paper"),
        ("batuk", "dubka"),
        "book",
        "lake",
        ("Hillside lanes", "पहाडी बस्ती"),
        (
            "Bind a travel journal and listen to stories of lakes and meadows.",
            "यात्रा डायरी बनाउनुहोस् र ताल तथा पाटनका कथा सुन्नुहोस्।",
        ),
    ),
    "Sanfebagar": Host(
        ("Budhi Ganga Hosts", "बूढीगङ्गा आतिथ्य समूह"),
        ("baid", "rama"),
        ("sel", "dal"),
        "bag",
        "achham",
        ("Valley paths", "उपत्यकाका बाटा"),
        (
            "Take a guided valley walk and pause for a home-style lunch.",
            "पथप्रदर्शकसँग उपत्यका घुमेर घरको जस्तै खाना खानुहोस्।",
        ),
    ),
    "Bayalpata": Host(
        ("Community Paper Studio", "सामुदायिक कागज समूह"),
        ("paper", "baid"),
        ("batuk", "corn"),
        "paper",
        "lokta",
        ("Neighbourhood paths", "टोलका बाटा"),
        (
            "Make paper cards with a host and stop for warm maize flatbread.",
            "आयोजकसँग कागजका कार्ड बनाउनुहोस् र तातो मकैको रोटी चाख्नुहोस्।",
        ),
    ),
    "Binayak Bazar": Host(
        ("Hill Bazaar Weavers", "पहाडी हाट बुनकर"),
        ("rama", "grains"),
        ("sel", "guldu"),
        "loom",
        "weave",
        ("Market courtyards", "बजारका आँगन"),
        (
            "Walk through market courtyards and try a small loom at the craft table.",
            "बजारका आँगन घुम्नुहोस् र सानो तानमा बुन्न सिक्नुहोस्।",
        ),
    ),
    "Martadi": Host(
        ("Badimalika Wool Circle", "बडीमालिका ऊन समूह"),
        ("badi", "apple"),
        ("sel", "guldu"),
        "wool",
        "bajura",
        ("Hill market", "पहाडी बजार"),
        (
            "Meet wool workers and hear stories of journeys across the high meadows.",
            "ऊनका शिल्पी भेट्नुहोस् र अग्ला पाटनको यात्राका कथा सुन्नुहोस्।",
        ),
    ),
    "Dhulachaur": Host(
        ("Valley Basket Makers", "उपत्यका टोकरी समूह"),
        ("apple", "grains"),
        ("batuk", "dal"),
        "basket",
        "baskets",
        ("Village gardens", "गाउँका बारी"),
        (
            "Walk the village gardens and weave a basket handle with a local maker.",
            "गाउँका बारी घुम्नुहोस् र शिल्पीसँग टोकरीको बिँड बुन्नुहोस्।",
        ),
    ),
    "Kolti": Host(
        ("Budhinanda Orchard Circle", "बूढीनन्दा फलफूल समूह"),
        ("apple", "badi"),
        ("sel", "dubka"),
        "apple",
        "apples",
        ("Fruit stalls", "फलफूल पसल"),
        (
            "Learn how growers sort apples and prepare them for the road to market.",
            "किसानले स्याउ छानेर बजार पठाउन कसरी तयारी गर्छन् हेर्नुहोस्।",
        ),
    ),
    "Pandusen": Host(
        ("Mountain Paper Makers", "लेकाली कागज शिल्पी"),
        ("paper", "apple"),
        ("batuk", "guldu"),
        "book",
        "lokta",
        ("Hill gardens", "लेकाली बारी"),
        (
            "Make a small field journal and ask about the apple harvest over lunch.",
            "सानो टिपोट पुस्तिका बनाउनुहोस् र खाना खाँदै स्याउ टिप्ने समयबारे सोध्नुहोस्।",
        ),
    ),
}

# Names, description and illustrative picture. These menus and prices are examples.
MEALS = {
    "sel": (
        ("Sel roti and tea", "सेलरोटी र चिया"),
        ("A ring of rice bread with tea.", "चियासँग चामलको सेलरोटी।"),
        "breakfast",
    ),
    "anadi": (
        ("Anadi rice roti", "अनदीको रोटी"),
        ("Soft flatbread made with Anadi rice.", "अनदीको चामलबाट बनेको नरम रोटी।"),
        "roti",
    ),
    "dhikri": (
        ("Dhikri and greens", "ढिक्री र साग"),
        (
            "Steamed rice flour dumplings with seasonal greens.",
            "बाफमा पकाएको ढिक्री र मौसमी साग।",
        ),
        "dhikri",
    ),
    "dal": (
        ("Dal bhat and seasonal vegetables", "दालभात र मौसमी तरकारी"),
        ("Rice with lentils, vegetables and pickle.", "भात, दाल, तरकारी र अचार।"),
        "lunch",
    ),
    "taro": (
        ("Khariya with rice", "खरिया र भात"),
        ("Taro leaf rolls served with rice.", "पिँडालुको पातबाट बनेको परिकार र भात।"),
        "khariya",
    ),
    "banana": (
        ("Banana pancakes and tea", "केराको प्यानकेक र चिया"),
        ("Banana pancakes with a cup of tea.", "केराको प्यानकेकसँग एक कप चिया।"),
        "pancakes",
    ),
    "rice": (
        ("Rice kheer and radish pickle", "खिर र मुलाको अचार"),
        ("Warm rice pudding with a side of radish pickle.", "तातो खिरसँग मुलाको अचार।"),
        "kheer",
    ),
    "dubka": (
        ("Black gram dubka with rice", "मासको डुब्का र भात"),
        (
            "Black gram dumplings in gravy, served with rice.",
            "झोलमा पकाएको मासको डुब्का र भात।",
        ),
        "dubka",
    ),
    "corn": (
        ("Maize roti and greens", "मकैको रोटी र साग"),
        ("Maize flatbread and seasonal greens.", "मकैको पिठोको रोटी र मौसमी साग।"),
        "cornbread",
    ),
    "batuk": (
        ("Batuk with chutney", "बटुक र चटनी"),
        ("Black gram fritters with chutney.", "मासको दालबाट बनेको बटुक र चटनी।"),
        "batuk",
    ),
    "millet": (
        ("Foxtail millet kheer", "कागुनोको खिर"),
        (
            "Sweet pudding made with foxtail millet and milk.",
            "कागुनो र दूधबाट बनेको गुलियो खिर।",
        ),
        "milk",
    ),
    "guldu": (
        ("Buckwheat guldu and greens", "फापरको गुल्डु र साग"),
        ("Buckwheat dumplings with a side of greens.", "फापरबाट बनाएको गुल्डु र साग।"),
        "guldu",
    ),
}

# Workshop, pickup product and photo
CRAFTS = {
    "tray": (
        ("Bamboo tray weaving", "नाङ्लो बुनाइ"),
        ("Small bamboo tray", "सानो नाङ्लो"),
        "basket",
    ),
    "basket": (
        ("Basket handle weaving", "टोकरीको बिँड बुनाइ"),
        ("Bamboo market basket", "बाँसको टोकरी"),
        "basket",
    ),
    "loom": (
        ("Loom patterns", "तानमा बुट्टा बुनाइ"),
        ("Handwoven pouch", "बुनिएको थैली"),
        "weave",
    ),
    "bag": (
        ("Cloth bag stitching", "झोला सिलाइ"),
        ("Cloth shopping bag", "कपडाको झोला"),
        "loom",
    ),
    "paper": (
        ("Handmade paper folding", "हातेकागजका कार्ड बनाउने कक्षा"),
        ("Handmade card set", "हातेकागजका कार्डको सेट"),
        "lokta",
    ),
    "book": (
        ("Journal binding", "डायरी बनाउने कक्षा"),
        ("Handbound notebook", "हातले सिएको कापी"),
        "lokta",
    ),
    "fruit": (
        ("Fruit sorting and packing", "फलफूल छान्ने र प्याक गर्ने कक्षा"),
        ("Banana snack box", "केराको खाजाको बाकस"),
        "banana",
    ),
    "apple": (
        ("Apple grading and packing", "स्याउ छान्ने र प्याक गर्ने कक्षा"),
        ("Dried apple box", "सुकाएको स्याउको बाकस"),
        "apples",
    ),
    "wool": (
        ("Wool pattern weaving", "ऊनको बुट्टा बुनाइ"),
        ("Woven wool mat", "ऊनको सानो चकटी"),
        "wool",
    ),
    "knit": (
        ("First knitting stitches", "सुरुआती फन्दा बुनाइ"),
        ("Handknit cap", "हातले बुनेको टोपी"),
        "wool",
    ),
    "allo": (
        ("Allo fibre weaving", "अल्लोको बुनाइ"),
        ("Allo bookmark", "अल्लोको पुस्तकचिनो"),
        "loom",
    ),
}


def names(stop):
    host = HOSTS[stop["name_en"]]
    return tuple(
        f"{stop['name_' + lang]} · {group}"
        for lang, group in zip(("en", "ne"), host.group, strict=True)
    )


def desk(stop):
    return stop["name_en"] + " Community Hall", stop["name_ne"] + " सामुदायिक भवन"


# Illustrative NPR rates for the regional demo, independent of the fixed
# booking and accounting exercises. Craft pairs are per class and per item.
MEAL_RATES = {
    "sel": 80, "anadi": 90, "dhikri": 150, "dal": 200,
    "taro": 170, "banana": 120, "rice": 120, "dubka": 180,
    "corn": 120, "batuk": 90, "millet": 120, "guldu": 150,
}
CRAFT_RATES = {
    "tray": (200, 220), "basket": (250, 350), "loom": (250, 180),
    "bag": (220, 250), "paper": (150, 120), "book": (250, 220),
    "fruit": (120, 100), "apple": (150, 180), "wool": (250, 400),
    "knit": (200, 300), "allo": (220, 100),
}


def local_offer(row, stop):
    category, name, ne, unit, price, start, duration = row
    host = HOSTS[stop["name_en"]]
    if category == "meal":
        dish = host.meals[0 if start < 720 else 1]
        name, ne = MEALS[dish][0]
        price = MEAL_RATES[dish]
    elif category in ("workshop", "product"):
        name, ne = CRAFTS[host.craft][int(category == "product")]
        price = CRAFT_RATES[host.craft][int(category == "product")]
    elif category == "guide":
        name, ne = host.walk[0] + " walk", host.walk[1] + " भ्रमण"
    elif category == "farm" and host.craft in ("fruit", "apple"):
        name, ne = (
            ("Banana garden visit", "केरा बगैँचा भ्रमण")
            if host.craft == "fruit"
            else ("Apple orchard visit", "स्याउबारी भ्रमण")
        )
    elif category == "culture":
        name, ne = (
            stop["name_en"] + " evening stories",
            stop["name_ne"] + "का साँझका कथा",
        )
    elif category == "stay":
        name, ne = stop["name_en"] + " family stay", stop["name_ne"] + " घरबास"
    return category, name, ne, unit, price, start, duration
