"""Manually reviewed India buyer notes for the Nord 4-style rollout.

Only named, source-checked models opt in. No price, stock, scoring or
recommendation-engine claims are generated from these editorial cards.
"""
from __future__ import annotations

from html import escape

ONEPLUS = "https://www.oneplus.in/13r/specs"
SAMSUNG = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-white-128gb-sm-a366ezajins/"
SAMSUNG_VARIANTS = "https://www.samsung.com/in/smartphones/galaxy-a36/buy/"
NOTHING = "https://nothing.community/d/27793/5"
NOTHING_3A_PRO = "https://in.nothing.tech/products/phone-3a-pro"
NOTHING_SPECS = "https://in.nothing.tech/products/phone-3a"
IQOO = "https://www.iqoo.com/in/product/productDetails?id=64"
IQOO_PARAMS = "https://www.iqoo.com/in/products/param/neo10"

PIXEL_10 = "https://store.google.com/in/product/pixel_10_specs?hl=en-IN"
PIXEL_10A = "https://store.google.com/in/product/pixel_10a_specs?hl=en-IN"
PIXEL_9A = "https://store.google.com/in/product/pixel_9a_specs?hl=en-IN"
PIXEL_10_PRO = "https://store.google.com/in/product/pixel_10_pro_specs?hl=en-IN"

IPHONE_16 = "https://support.apple.com/en-in/121029"
IPHONE_16_PRO = "https://support.apple.com/en-in/121031"
IPHONE_17_PRO_MAX = "https://support.apple.com/en-in/125091"
IPHONE_17_PRO = "https://support.apple.com/en-in/125090"
IPHONE_17 = "https://www.apple.com/in/iphone-17/"

N6_LITE = "https://www.oneplus.in/n6-lite/specs"
N6_LITE_FEATURES = "https://www.oneplus.in/n6-lite"
IQOO_Z10_LITE = "https://www.iqoo.com/in/products/param/z10-lite"

SAMSUNG_A55 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a55-5g-awesome-iceblue-256gb-sm-a556elbgins/"
SAMSUNG_A55_12 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a55-5g-awesome-lilac-256gb-sm-a556elvhins/"
SAMSUNG_A55_INDIA = "https://news.samsung.com/in/samsung-launches-galaxy-a55-5g-and-galaxy-a35-5g-with-flagship-like-camera-innovations-and-samsung-knox-vault-protection"
SAMSUNG_A56 = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"

REDMI_NOTE14 = "https://www.mi.com/in/product/redmi-note-14-5g/specs/"
REDMI_NOTE14_PRO = "https://www.mi.com/in/product/redmi-note-14-pro-5g/specs/"

SAMSUNG_F36 = "https://news.samsung.com/in/samsung-launches-galaxy-f36-5g-with-premium-leather-finish-segment-leading-camera-and-ai-innovations-in-india"
SAMSUNG_F36_SPEC = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f36-5g-onyx-black-128gb-sm-e366bzkbins/"
SAMSUNG_F70E = "https://www.samsung.com/in/multistore/in_plus_store/feature.SM-E076BLGBINS/"

SAMSUNG_F70E_LAUNCH = "https://news.samsung.com/in/samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish"

VIVO_T4X = "https://www.vivo.com/in/products/param/t4x-5g"
VIVO_T4X_FEATURES = "https://www.vivo.com/in/products/t4x-5g"

POCO_X7_PRO = "https://www.mi.com/global/support/faq/details/KA-522489/"
POCO_X7_PRO_BATTERY = "https://www.mi.com/global/support/faq/details/KA-528010/"
POCO_X7_PRO_8 = "https://www.flipkart.com/poco-x7-pro-5g/p/itm83a82908d7dbb"
POCO_X7_PRO_12 = "https://www.flipkart.com/poco-x7-pro-5g/p/itm8fdd9bc638443"

SAMSUNG_F70PRO = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-pro-5g-alpha-black-128gb-sm-e476bzkbins/"
SAMSUNG_F70PRO_8 = "https://www.samsung.com/in/multistore/in_family/feature.SM-E476BZKDINS/"
SAMSUNG_F70PRO_256 = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70-pro-5g-alpha-black-256gb-sm-e476bzkgins/"

M17_INDIA = "https://news.samsung.com/in/samsung-launches-galaxy-m17-5g-with-segment-first-ois-camera-enhanced-durability-ai-features-in-india"
M17_SPEC = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m17-5g-moonlight-silver-128gb-sm-m176bzsbins/"
M17E_INDIA = "https://news.samsung.com/in/samsung-launches-galaxy-m17e-5g-redefining-the-smartphone-experience-for-indias-young-on-the-go-generation"

M17E_SPEC = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m17e-5g-blitz-blue-128gb-sm-m076blbbins/"

A35_SPEC = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a35-5g-awesome-navy-128gb-sm-a356ezkjins/"
A35_LAUNCH = "https://news.samsung.com/in/samsung-launches-galaxy-a55-5g-and-galaxy-a35-5g-with-flagship-like-camera-innovations-and-samsung-knox-vault-protection"
A36_INDIA_LAUNCH = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"

A27_SPEC = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a27-5g-light-green-128gb-sm-a276blggins/"
A27_LAUNCH = "https://news.samsung.com/in/samsung-galaxy-a27-5g-launches-in-india-at-inr-28999-with-cashback-and-zero-down-payment-emi-schemes"
A27_SUPPORT = "https://news.samsung.com/in/samsung-galaxy-a27-5g-brings-an-immersive-display-and-awesome-intelligence-to-more-users"

A37_SPEC = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a37-5g-awesome-charcoal-128gb-sm-a376ezadins/"
A37_INDIA = "https://news.samsung.com/in/galaxy-a57-5g-and-a37-5g-give-young-users-ai-tools-for-photo-editing-productivity-and-social-media"

A57_SPEC = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a57-5g-awesome-navy-256gb-sm-a576bdbgins/"
A57_8GB = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a57-5g-awesome-lilac-256gb-sm-a576bzvfins/"

REALME_P4_LITE_5G = "https://www.realme.com/in/realme-p4-lite-5g/specs"

IQOO13_SPEC = "https://www.iqoo.com/in/products/param/iqoo13"
IQOO13_FEATURES = "https://www.iqoo.com/in/product/productDetails?id=56"
IQOO13_INDIA_SKUS = "https://shop.iqoo.com/in/product/2052"

MOTO60_INDIA = "https://www.motorola.in/smartphones-motorola-edge-60-fusion/p?skuId=500"
MOTO60_SUPPORT = "https://en-in.support.motorola.com/app/answers/detail/a_id/187360"
MOTO60_CARD = "https://en-in.support.motorola.com/app/answers/detail/a_id/184827"

MOTOSIG_SUPPORT = "https://en-in.support.motorola.com/app/answers/detail/a_id/191001"
MOTOSIG_INDIA = "https://www.motorola.in/smartphones/"
MOTOSIG27_INDIA = "https://www.motorola.in/smartphones-motorola-signature-27/p"

VIVO_T5_PRO_INDIA = "https://www.vivo.com/in/products/param/t5-pro-5g?id=829"
VIVO_T5X_INDIA = "https://www.vivo.com/in/products/param/t5x?id=819"

VIVO_V60_INDIA = "https://www.vivo.com/in/products/param/v60"
VIVO_V80_INDIA = "https://www.vivo.com/in/products/param/v80"

M47_IN = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m47-5g-rogue-red-128gb-sm-m476bzrdins/"
M47_IN_6 = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m47-5g-rogue-red-128gb-sm-m476bzrbins/"
M47_IN_256 = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m47-5g-rogue-red-256gb-sm-m476bzrgins/"
M36_IN = "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m36-5g-velvet-black-128gb-sm-m366bzkbins/"

S25_FE_IN = "https://news.samsung.com/in/meet-samsung-galaxy-s25-fe-the-gateway-to-the-galaxy-ai-and-flagship-essentials"
S25_FE_SKUS = "https://news.samsung.com/in/samsung-launches-galaxy-s25-fe-with-special-storage-upgrade-offer-in-india"
S24_IN_HANDSET = "https://www.samsung.com/in/business/smartphones/galaxy-s/galaxy-s24-sm-s921bzycins/"

X200_PRO_IN = "https://www.vivo.com/in/products/param/x200-pro"
X200_PRO_LAUNCH_IN = "https://www.vivo.com/in/activity/x200-series-launch"
X500_PRO_IN = "https://www.vivo.com/in/products/param/x500-pro"

BUYER_NOTES = {
    "vivo|x200 pro": {
        "fit": "Consider the vivo X200 Pro for a dedicated 200 MP stabilized telephoto with 3.7× optical zoom, which gives you a tighter view of distant subjects.",
        "tradeoff": "The 6.78-inch display comes on a phone weighing 223 g in Cosmos Black or 228 g in Titanium Gray, without protective films. Compare the compact X500 Pro if size matters.",
        "source": X200_PRO_IN, "variants_source": X200_PRO_IN,
        "variants": (("16 GB + 512 GB", "The India pairing listed by vivo. Check colour, seller and local stock before buying."),),
        "facts": (("x200_pro_battery_typical_rated", "Typical and rated battery", "6,000 mAh typical and 5,865 mAh rated on the India X200 Pro.", X200_PRO_LAUNCH_IN),),
        "faq": ("Does the vivo X200 Pro support wireless charging?", "Yes. vivo India lists up to 30 W Wireless FlashCharge and up to 90 W wired charging. Supported power is not a recharge-time estimate.", X200_PRO_IN),
    },
    "samsung|galaxy s25 fe": {
        "fit": "Consider the Galaxy S25 FE for the 6.7-inch AMOLED screen, the stabilized 3× telephoto and Samsung's stated seven generations of OS upgrades and seven years of security updates from global launch.",
        "tradeoff": "At 190 g, the S25 FE is heavier than the 167 g S24 listed by Samsung India. The 45 W adapter is sold separately.",
        "source": S25_FE_IN, "variants_source": S25_FE_SKUS,
        "variants": (("8 GB + 128 GB", "Choose this if you mostly stream and keep few large games."),
                     ("8 GB + 256 GB", "Double the 128 GB model’s storage while physical RAM remains at 8 GB."),
                     ("8 GB + 512 GB", "The largest India launch storage option; current stock is not implied.")),
        "facts": (),
        "faq": ("Does Samsung include the 45 W power adapter?", "No. Samsung's specifications state that the 45 W power adapter is sold separately.", S25_FE_IN),
    },
    "samsung|galaxy m47 5g": {
        "fit": "Consider the Galaxy M47 5G for a 6,000 mAh typical battery, up to 45 W charging and a stabilized 50 MP main camera.",
        "tradeoff": "Its 206 g weight is higher than the 197 g Samsung lists for the reviewed Galaxy M36 5G. If you carry the phone all day, compare the difference before buying.",
        "source": M47_IN, "variants_source": M47_IN,
        "variants": (("6 GB + 128 GB", "The India entry configuration if 128 GB meets your storage needs. A microSD card can replace the second SIM, not run alongside it."),
                     ("8 GB + 128 GB", "More physical RAM with the same amount of storage."),
                     ("8 GB + 256 GB", "More internal space for offline media and apps.")),
        "facts": (("m47_india_6_128", "India 6 GB / 128 GB variant", "Rogue Red, model SM-M476BZRBINS.", M47_IN_6),
                  ("m47_india_8_256", "India 8 GB / 256 GB variant", "Rogue Red, model SM-M476BZRGINS.", M47_IN_256)),
        "faq": ("Is the battery 6,000 mAh or 5,882 mAh?", "6,000 mAh is typical and 5,882 mAh is Samsung's rated minimum on the reviewed India model. Neither is a runtime measurement.", M47_IN),
    },
    "vivo|v60": {
        "fit": "Consider the vivo V60 if you want a dedicated 50 MP stabilized telephoto for tighter framing, 90 W charging and a 6,500 mAh typical battery.",
        "tradeoff": "The V80 lists UFS 3.1 and a larger battery. The V60 lists UFS 2.2 and no microSD expansion.",
        "source": VIVO_V60_INDIA, "variants_source": VIVO_V60_INDIA,
        "variants": (("8 GB + 128 GB", "The entry option if you mostly stream."),
                     ("8 GB + 256 GB", "More local photo and video storage at the same RAM."),
                     ("12 GB + 256 GB", "The same storage with more physical RAM for switching between apps."),
                     ("16 GB + 512 GB", "The largest maker-listed pairing; not a current stock claim.")),
        "facts": (),
        "faq": ("How much does the vivo V60 weigh?", "vivo lists Mist Gray at 192 g, Auspicious Gold at 200 g and Moonlit Blue at 201 g.", VIVO_V60_INDIA),
    },
    "vivo|t5x 5g": {
        "fit": "Choose the vivo T5x 5G if you want a large 7,200 mAh battery and fast UFS 3.1 storage without needing an AMOLED screen.",
        "tradeoff": "At 219 g it is a substantial phone to carry. Its 120 Hz display is LCD, and the India specifications list no storage expansion.",
        "source": VIVO_T5X_INDIA, "variants_source": VIVO_T5X_INDIA,
        "variants": (
            ("6 GB + 128 GB", "The entry configuration if you stream most of your media."),
            ("8 GB + 128 GB", "The same storage, with more physical RAM for switching apps."),
            ("8 GB + 256 GB", "More room for offline video and games; you cannot add microSD later."),
        ),
        "facts": (("t5x_display_type", "Display type", "Full HD+ LCD with refresh up to 120 Hz, not an AMOLED panel.", VIVO_T5X_INDIA),),
        "faq": ("Does the T5x charge at the same speed as the T5 Pro?", "No. Vivo lists 44 W for the T5x and 90 W for the T5 Pro; these are supported charging figures, not time-to-full estimates.", VIVO_T5X_INDIA),
    },
    "vivo|t5 pro 5g": {
        "fit": "Choose the vivo T5 Pro 5G if battery capacity and charging matter more than camera versatility. Its 9,020 mAh battery and 90 W charging are the clearest reasons to consider it.",
        "tradeoff": "It weighs 213 g, has no microSD expansion, and vivo lists a 50 MP main camera and a 2 MP bokeh camera rather than a dedicated ultrawide.",
        "source": VIVO_T5_PRO_INDIA, "variants_source": VIVO_T5_PRO_INDIA,
        "variants": (
            ("8 GB + 128 GB", "Start here if you mostly stream and keep few large offline files."),
            ("8 GB + 256 GB", "Double the space for downloads and video, with the same amount of physical RAM."),
            ("12 GB + 256 GB", "Choose this if you want more physical RAM for multitasking; storage is unchanged."),
        ),
        "facts": (("display_refresh_t5pro", "Display refresh rate", "The AMOLED panel supports up to 144 Hz; this is not a promise of 144 fps in games.", VIVO_T5_PRO_INDIA),),
        "faq": ("Can I add storage later with microSD?", "No. Pick the 256 GB version if you expect to keep large games or offline video on the phone.", VIVO_T5_PRO_INDIA),
    },
    "motorola|signature": {
        "fit": "Consider the Motorola Signature if you want a dedicated 3× optical periscope camera and 50 W wireless charging in a phone Motorola lists at 186 g.",
        "tradeoff": "The 100× zoom number is not optical. To reach the listed 50 W wireless charging rate, use compatible Motorola TurboPower equipment.",
        "source": MOTOSIG_SUPPORT, "variants_source": MOTOSIG_INDIA,
        "variants": (("12 GB + 256 GB", "Choose this if your apps and video library fit within 256 GB."),
                     ("16 GB + 512 GB", "More physical RAM and storage for larger games or regular high-resolution video."),
                     ("16 GB + 1 TB", "The largest built-in storage option listed in Motorola India’s catalog; check the exact listing separately.")),
        "facts": (),
        "faq": ("Is 100× the optical zoom range?", "No. Motorola lists a 3× optical periscope camera and calls 100× its Super Zoom Pro mode.", MOTOSIG_SUPPORT),
    },
    "motorola|edge 60 fusion": {
        "fit": "Choose the India Edge 60 Fusion if you want a 2712 × 1220 curved pOLED screen, a microSD card for offline media and 68 W wired charging.",
        "tradeoff": "The India model does not support NFC, and UFS 2.2 is slower than newer storage standards. It launched with Android 15; Motorola lists three OS upgrades and four years of security updates, so buyers prioritising the longest remaining support window should compare newer releases. Consider another phone if you prefer a flat display.",
        "source": MOTO60_SUPPORT, "variants_source": MOTO60_INDIA,
        "variants": (("8 GB + 256 GB", "The standard RAM tier with 256 GB of internal storage. Motorola calls virtual memory RAM Boost; it does not increase physical RAM."),
                     ("12 GB + 256 GB", "Choose the explicitly labelled 12/256 retail variant if you need more physical RAM, not more storage.")),
        "facts": (),
        "faq": ("Can I install apps on the microSD card?", "Motorola describes it as portable storage for media files, not a destination for installing apps. It lists up to 1 TB.", MOTO60_CARD),
    },
    "iqoo|13": {
        "fit": "Consider the iQOO 13 if you want a 3168 × 1440 AMOLED display and a dedicated 2× telephoto camera for portraits.",
        "tradeoff": "It weighs 213 g in the India specification, and the optical telephoto is 2×. The display’s 144 Hz maximum does not mean that every game renders at 144 frames per second.",
        "source": IQOO13_SPEC, "variants_source": IQOO13_INDIA_SKUS,
        "variants": (("12 GB + 256 GB", "Choose it if 256 GB is enough for your apps and offline files."),
                     ("16 GB + 512 GB", "Choose it for more room for large game installs or offline videos; it also comes with 16 GB physical RAM.")),
        "facts": (),
        "faq": ("Is the India battery the same as the overseas specification?", "Use iQOO India’s 6,000 mAh typical figure for this page. The brand’s overseas specification explicitly excludes India.", IQOO13_SPEC),
    },
    "realme|p4 lite 5g": {
        "fit": "Consider the realme P4 Lite 5G if you want 5G, a 7,000 mAh typical battery and an HD+ screen rated up to 144 Hz.",
        "tradeoff": "Charging is 15 W. It uses eMMC 5.1 storage and has a single 13 MP rear camera, so compare alternatives if camera flexibility is more important.",
        "source": REALME_P4_LITE_5G, "variants_source": REALME_P4_LITE_5G,
        "variants": (("4 GB + 64 GB", "For lighter app use and fewer local downloads."),
                     ("4 GB + 128 GB", "Double the built-in storage without changing physical RAM."),
                     ("6 GB + 128 GB", "The highest listed physical RAM option. Storage capacity is the same as the 4 GB + 128 GB version.")),
        "facts": (),
        "faq": ("Is 7,000 mAh the rated battery capacity?", "No. It is the typical capacity. realme lists 6,820 mAh rated for the India 5G model.", REALME_P4_LITE_5G),
    },
    "samsung|galaxy a57 5g": {
        "fit": "Consider the Galaxy A57 5G if you want a 179 g phone with a 12 MP ultrawide and a 120 Hz Super AMOLED Plus screen.",
        "tradeoff": "There is no dedicated telephoto lens. Both confirmed India variants have 256 GB of storage, so paying for more RAM does not buy more space.",
        "source": A57_SPEC, "variants_source": A37_INDIA,
        "variants": (("8 GB + 256 GB", "Choose it if the standard physical RAM tier is enough. It has the same storage and camera configuration as the 12 GB tier."),
                     ("12 GB + 256 GB", "Choose it if you routinely keep more large apps open. Internal storage is still 256 GB.")),
        "facts": (),
        "faq": ("Does the higher India RAM option have more storage?", "No. Samsung India lists 256 GB for both the 8 GB and 12 GB configurations reviewed here.", A37_INDIA),
    },
    "samsung|galaxy a37 5g": {
        "fit": "Choose the Galaxy A37 5G if you want its IP68-rated build, a 50 MP optically stabilised main camera and 45 W wired charging.",
        "tradeoff": "The rear ultrawide is 8 MP and there is no dedicated telephoto, so compare camera samples if reach is the priority.",
        "source": A37_SPEC, "variants_source": A37_INDIA,
        "variants": (("8 GB + 128 GB", "For the same 8 GB of RAM with less internal storage."),
                     ("8 GB + 256 GB", "For more room for offline videos and large apps without paying for more RAM."),
                     ("12 GB + 256 GB", "For more physical RAM at the same storage capacity.")),
        "facts": (),
        "faq": ("Is the IP68 rating a reason to take it swimming?", "No. Samsung’s rating is for controlled freshwater test conditions, not routine swimming or beach use.", A37_SPEC),
    },
    "samsung|galaxy a27 5g": {
        "fit": "Consider the Galaxy A27 5G if you want a 120 Hz Full HD+ AMOLED screen, a memory card for offline media, and long software support.",
        "tradeoff": "The 5 MP ultrawide has lower resolution than the A36’s 8 MP ultrawide. IP64 is for dust and splashes, not immersion.",
        "source": A27_SPEC, "variants_source": A27_LAUNCH,
        "variants": (("6 GB + 128 GB", "The base India launch variant; pick it for lighter app use."),
                     ("8 GB + 128 GB", "More physical RAM with the same internal storage."),
                     ("8 GB + 256 GB", "More internal storage with the same 8 GB RAM; useful if you want both SIM slots for SIMs.")),
        "facts": (
            ("a27_hybrid_expansion", "Expandable storage", "MicroSD up to 2 TB, sharing the second SIM slot.", A27_SPEC),
            ("a27_os_upgrade", "Software support", "Up to six Android OS upgrades and up to six years of security updates from the initial global launch.", A27_SUPPORT),
            ("a27_battery_minimum", "Rated battery capacity", "4,860 mAh rated minimum; Samsung lists 5,000 mAh typical.", A27_SPEC),
        ),
        "faq": ("Can I use a microSD and two SIMs?", "No. Samsung lists a hybrid second slot; choose a second nano-SIM or a memory card.", A27_SPEC),
    },
    "samsung|galaxy a35 5g": {
        "fit": "Consider the Galaxy A35 5G if you want expandable storage for offline media alongside a 50 MP optically stabilised main camera.",
        "tradeoff": "Charging is up to 25 W and the compatible wall adapter is sold separately. Samsung promised up to four Android upgrades and five years of security updates from launch, not from the day you buy it.",
        "source": A35_SPEC, "variants_source": A35_LAUNCH,
        "variants": (("8 GB + 128 GB", "Same RAM as the 256 GB version; use microSD if most of what you add is media."),
                     ("8 GB + 256 GB", "Choose this for more internal space for large apps and offline files without needing a card.")),
        "facts": (("a35_hybrid_expansion", "Expandable storage", "MicroSD up to 1 TB. The second SIM position is shared with the card.", A35_SPEC),),
        "faq": ("Can I use two SIMs and a microSD at once?", "No. The hybrid slot takes a second SIM or a microSD card.", A35_SPEC),
    },
    "samsung|galaxy m17e 5g": {
        "fit": "Consider the Galaxy M17e 5G if you want a 6,000 mAh typical battery and 120 Hz scrolling.",
        "tradeoff": "It uses an HD+ PLS LCD rather than Full HD+ AMOLED. Samsung lists no optical stabilisation for its rear camera.",
        "source": M17E_SPEC, "variants_source": M17E_INDIA,
        "variants": (("4 GB + 128 GB", "The base launch configuration for calls, messaging and light app use."),
                     ("6 GB + 128 GB", "More physical RAM for switching apps, with the same storage.")),
        "facts": (("rear_camera_ois_m17e", "Rear camera stabilisation", "No optical image stabilisation, per Samsung India.", M17E_SPEC),),
        "faq": ("Does 120 Hz mean this is an AMOLED screen?", "No. 120 Hz is the maximum refresh rate; the panel is an HD+ PLS LCD.", M17E_SPEC),
    },
    "samsung|galaxy m17 5g": {
        "fit": "Choose the Galaxy M17 5G if you want optical stabilisation on the 50 MP main camera and a Full HD+ Super AMOLED screen.",
        "tradeoff": "The display tops out at 90 Hz, and Samsung lists no stereo support. Consider the M17e if 120 Hz scrolling matters more than the camera setup.",
        "source": M17_SPEC, "variants_source": M17_INDIA,
        "variants": (
            ("4 GB + 128 GB", "For basic calling, messaging and browsing."),
            ("6 GB + 128 GB", "More room for apps to stay open, with the same internal storage."),
            ("8 GB + 128 GB", "The higher physical RAM option at launch, not an increase in internal storage."),
        ),
        "facts": (
            ("os_upgrade_generations", "OS upgrades", "Six generations of OS upgrades from launch, per Samsung India.", M17_INDIA),
            ("rear_ultrawide_mp", "Ultra-wide camera", "5 MP (f/2.2); the 2 MP macro is separate.", M17_SPEC),
            ("storage_expansion_hybrid_m17", "Expandable storage", "MicroSD up to 2 TB. A memory card takes the second SIM slot.", M17_SPEC),
        ),
        "faq": ("Does Samsung give a security support end date?", "Yes. Its India specification for the 6 GB + 128 GB model lists 30 September 2031.", M17_SPEC),
    },
    "samsung|galaxy f70 pro 5g": {
        "fit": "Consider the Galaxy F70 Pro 5G if you want Samsung’s 6,000 mAh typical battery and 45 W wired charging in the same phone.",
        "tradeoff": "Samsung’s reviewed India SKU lists a 50 MP + 5 MP + 2 MP rear array; the 50 MP figure does not apply to every camera. We do not assign an IP rating without stronger India model evidence.",
        "source": SAMSUNG_F70PRO, "variants_source": SAMSUNG_F70PRO,
        "variants": (
            ("6 GB or 8 GB + 128 GB", "Samsung India documents both RAM choices; the 8 GB listing is linked below."),
            ("8 GB + 256 GB", "Choose more storage for offline media. Samsung India lists this capacity, but that does not establish current stock."),
        ),
        "facts": (("rated_battery_f70pro_buyer", "Rated battery capacity", "5,830 mAh rated (minimum), separately from Samsung’s 6,000 mAh typical figure.", SAMSUNG_F70PRO),),
        "faq": ("Is the 5 MP camera also 50 MP?", "No. Samsung’s India SKU gives the rear camera resolutions separately: 50 MP, 5 MP and 2 MP.", SAMSUNG_F70PRO),
    },
    "poco|x7 pro": {
        "fit": "Consider the India POCO X7 Pro if you want a Dimensity 8400-Ultra, a 6,550 mAh typical battery and 90 W wired charging.",
        "tradeoff": "Check the region before buying. Xiaomi lists a different battery for the global version. The India specification is also not a measured battery-life or gaming result.",
        "source": POCO_X7_PRO, "variants_source": POCO_X7_PRO_8, "source_label": "Exact India retail listing",
        "variants": (
            ("8 GB + 256 GB", "The reviewed Obsidian Black India Flipkart listing. No stock or checkout price is assumed."),
            ("12 GB + 256 GB", "The reviewed Nebula Green adds physical RAM, not more storage. Its exact listing is linked in the FAQ."),
        ),
        "facts": (),
        "faq": ("Does the India phone have a 6,000 mAh battery?", "Xiaomi lists 6,550 mAh typical and 6,410 mAh rated for India. The 6,000 mAh typical figure is for the global variant.", POCO_X7_PRO_BATTERY),
    },
    "vivo|t4x 5g": {
        "fit": "Consider the vivo T4x 5G if you want a 6,500 mAh typical battery, 44 W charging and support for rear 4K recording at 30 fps.",
        "tradeoff": "The screen is LCD, not AMOLED. The 50 MP main camera is paired with a 2 MP bokeh camera, not an ultrawide or a telephoto.",
        "source": VIVO_T4X, "variants_source": VIVO_T4X,
        "variants": (
            ("6 GB or 8 GB + 128 GB", "Two physical RAM choices with the same storage. Check the retailer’s exact model listing."),
            ("8 GB + 256 GB", "Choose more space if you regularly keep 4K video clips on the phone."),
        ),
        "facts": (("india_battery_typical_rated_t4x", "Typical and rated capacity", "6,500 mAh typical and 6,360 mAh rated; vivo India documents both.", VIVO_T4X),),
        "faq": ("Which India versions can record in 4K?", "vivo lists rear 4K at 30 fps for the 6 GB and 8 GB RAM editions.", VIVO_T4X_FEATURES),
    },
    "samsung|galaxy f70e 5g": {
        "fit": "Consider the Galaxy F70e 5G if you want Samsung’s 6,000 mAh typical battery figure and a display that goes up to 120 Hz.",
        "tradeoff": "Samsung lists IP54 splash protection, not immersion. If you need a stabilised main camera, compare the Galaxy F36 5G’s documented OIS.",
        "source": SAMSUNG_F70E, "variants_source": SAMSUNG_F70E_LAUNCH,
        "variants": (
            ("4 GB + 128 GB", "A starting point if you mainly browse, call or stream."),
            ("6 GB + 128 GB", "More physical RAM, not more storage. Check current availability before paying."),
        ),
        "facts": (("ip54_f70e_buyer", "Dust and water resistance", "IP54 under Samsung’s specified test conditions; not protection for underwater use.", SAMSUNG_F70E),),
        "faq": ("Does the 6 GB version add storage?", "No. Samsung’s India launch lists 128 GB on both; the RAM changes from 4 GB to 6 GB.", SAMSUNG_F70E_LAUNCH),
    },
    "samsung|galaxy f36 5g": {
        "fit": "Consider the Galaxy F36 5G if you want a stabilised 50 MP main camera and a 120 Hz Super AMOLED display.",
        "tradeoff": "It supports 25 W wired charging. Compare the Galaxy A36 5G if you want 45 W; charging specifications do not give a full charge-time comparison.",
        "source": SAMSUNG_F36, "variants_source": SAMSUNG_F36,
        "variants": (
            ("6 GB or 8 GB + 128 GB", "Samsung lists two RAM choices at 128 GB; pick the one that fits how many apps you keep open."),
            ("8 GB + 256 GB", "Choose more internal space if you keep large video clips or offline files. Launch options do not confirm current retailer stock."),
        ),
        "facts": (("rear_ois_f36_buyer", "Main camera stabilisation", "The 50 MP main camera has optical image stabilisation. The 8 MP ultrawide and 2 MP camera are separate.", SAMSUNG_F36_SPEC),),
        "faq": ("Which rear camera has OIS?", "Samsung highlights OIS on the 50 MP main camera; do not assume it applies to the ultrawide.", SAMSUNG_F36),
    },
    "redmi|note 14 5g": {
        "fit": "Consider the Redmi Note 14 5G if you want a 120 Hz AMOLED display and a 50 MP Sony LYT-600 main camera with optical stabilisation.",
        "tradeoff": "Its 2× framing uses the main sensor; there is no separate telephoto lens. The IP64 rating covers splashes, not immersion.",
        "source": REDMI_NOTE14, "variants_source": REDMI_NOTE14,
        "variants": (
            ("8 GB + 128 GB", "One configuration on the Xiaomi India specification page; useful if you mainly stream or regularly back up photos."),
            ("8 GB + 256 GB", "Another Xiaomi-listed configuration. Choose more internal space if you keep large games or offline video."),
        ),
        "facts": (("main_camera_crop_note14", "Main camera zoom", "The 2× mode uses in-sensor zoom from the 50 MP Sony LYT-600 main camera, not a dedicated telephoto lens.", REDMI_NOTE14),),
        "faq": ("Is there a separate 2× camera?", "No. Xiaomi lists 2× in-sensor zoom on the main camera. The other rear cameras are ultrawide and macro.", REDMI_NOTE14),
    },
    "samsung|galaxy a55 5g": {
        "fit": "Choose the Galaxy A55 5G if you want removable storage. Samsung India lists a microSD card slot for cards up to 1 TB.",
        "tradeoff": "The second physical slot is shared: choose a second nano-SIM or a microSD card. At 213 g, compare it in hand before buying if you prefer a lighter phone.",
        "source": SAMSUNG_A55, "variants_source": SAMSUNG_A55_INDIA,
        "variants": (
            ("8 GB + 128 GB", "A starting point if you keep fewer large apps on the phone."),
            ("8 GB or 12 GB + 256 GB", "Choose 256 GB if you keep many large apps internally. Samsung lists separate 8 GB and 12 GB RAM options for this storage capacity."),
        ),
        "facts": (("hybrid_sim_micro_sd_a55", "Hybrid second slot", "The second physical slot takes a SIM or microSD card, not both at once. Samsung lists microSD support up to 1 TB.", SAMSUNG_A55),),
        "faq": ("Can I use two physical SIMs plus a microSD card?", "No. The second physical slot is shared by SIM and microSD. The reviewed India SKU also lists eSIM; confirm your carrier and plan.", SAMSUNG_A55),
    },
    "oneplus|n6 lite": {
        "fit": "Consider the N6 Lite if you want a 7,000 mAh typical battery and expandable storage and are happy to use 4G.",
        "tradeoff": "It does not support 5G. It has 4 GB physical RAM and 64 GB internal storage; the advertised virtual RAM does not add physical memory.",
        "source": N6_LITE, "variants_source": N6_LITE,
        "variants": (("4 GB + 64 GB", "OnePlus India lists 64 GB of UFS 2.2 storage. It lists microSD expansion up to 2 TB for media; additional card storage is not additional RAM."),),
        "facts": (("wired_reverse_charging_n6_lite", "Wired reverse charging", "Up to 5 W (5 V / 1 A typical) to a compatible device over USB-C; OnePlus specifies enabling OTG.", N6_LITE_FEATURES),),
        "faq": ("Does the N6 Lite support 5G?", "No. OnePlus specifies 4G for this N6 Lite. Check the full model name so you do not confuse it with other Nord or N-series phones.", N6_LITE),
    },
    "apple|iphone 17 pro max": {
        "fit": "Choose the iPhone 17 Pro Max for the 6.9-inch display or if you specifically need the 2 TB storage option.",
        "tradeoff": "It weighs 233 g. The 206 g iPhone 17 Pro has the same dedicated 4× telephoto if you prefer a smaller phone.",
        "source": IPHONE_17_PRO_MAX, "variants_source": IPHONE_17_PRO_MAX,
        "variants": (
            ("256 GB or 512 GB", "Choose based on your current library size and how much you keep offline."),
            ("1 TB or 2 TB", "Consider these for large on-device video or file libraries. Apple’s 17 Pro tops out at 1 TB; current availability depends on the seller."),
        ),
        "facts": (("top_storage_17_pro_max", "Largest listed storage", "2 TB on the iPhone 17 Pro Max; the iPhone 17 Pro is listed up to 1 TB.", IPHONE_17_PRO_MAX),),
        "faq": ("Is the camera zoom different from the 17 Pro?", "No. Apple lists a dedicated 4× Fusion Telephoto and an 8× optical-quality mode on both.", IPHONE_17_PRO_MAX),
    },
    "apple|iphone 17 pro": {
        "fit": "Choose the iPhone 17 Pro for a dedicated 4× telephoto in the 6.3-inch size. The standard iPhone 17 also has ProMotion but does not have a separate zoom camera.",
        "tradeoff": "Pick the 17 Pro Max if you want a 6.9-inch screen. The 17 Pro is 206 g, 27 g lighter than the Pro Max.",
        "source": IPHONE_17_PRO, "variants_source": IPHONE_17_PRO,
        "variants": (
            ("256 GB", "Start here if you do not keep a large video library locally."),
            ("512 GB or 1 TB", "Choose more space if you keep large video projects or downloads on the phone; check exact stock with the retailer."),
        ),
        "facts": (("native_and_optical_quality_17_pro", "Dedicated telephoto and crop", "48 MP at 4× optical (100 mm equivalent); 12 MP optical-quality at 8× (200 mm equivalent) from the same camera.", IPHONE_17_PRO),),
        "faq": ("Is 8× a separate physical lens?", "No. Apple lists a dedicated 4× telephoto lens and an 8× optical-quality mode from that camera.", IPHONE_17_PRO),
    },
    "apple|iphone 16 pro": {
        "fit": "Consider the iPhone 16 Pro if you want a dedicated 120 mm-equivalent 5× telephoto and a 6.3-inch display with ProMotion up to 120 Hz.",
        "tradeoff": "It weighs 199 g, 29 g more than the iPhone 16. Choose the lighter model if you rarely need a separate zoom lens.",
        "source": IPHONE_16_PRO, "variants_source": IPHONE_16_PRO,
        "variants": (
            ("128 GB", "A starting point if you mostly stream and store videos elsewhere."),
            ("256 GB or 512 GB", "More room for local photos and videos. Choose based on the space you already use."),
            ("1 TB", "Apple lists this capacity for users who need a large on-device library; it does not confirm current stock."),
        ),
        "facts": (("native_telephoto_16_pro", "Dedicated telephoto", "12 MP, 120 mm equivalent, 5× optical telephoto with sensor-shift stabilisation and autofocus.", IPHONE_16_PRO),),
        "faq": ("Does the iPhone 16 Pro have the same USB data speed as the iPhone 16?", "No. Apple lists up to 10 Gb/s USB 3 on the Pro with a compatible cable; the standard iPhone 16 is USB 2.", IPHONE_16_PRO),
    },
    "apple|iphone 16": {
        "fit": "Consider the iPhone 16 if you want a 170 g, 6.1-inch iPhone with the A18 chip and a 48 MP main camera.",
        "tradeoff": "The 2× framing uses the main camera. If you regularly shoot distant subjects, compare the 16 Pro’s dedicated 5× lens; for smoother scrolling, compare the iPhone 17’s ProMotion display.",
        "source": IPHONE_16, "variants_source": IPHONE_16,
        "variants": (
            ("128 GB", "A starting point if you mainly stream and keep few videos on the phone."),
            ("256 GB", "Extra room for apps, photos and offline downloads without choosing the highest capacity."),
            ("512 GB", "Consider this if you often keep large videos or files locally. Apple lists the capacity; that does not confirm present stock."),
        ),
        "facts": (("telephoto_framing", "2× camera framing", "The 48 MP Fusion main camera enables 12 MP 2× framing; there is no separate 2× rear lens.", IPHONE_16),),
        "faq": ("Does it have a dedicated 2× lens?", "No. The 48 MP Fusion main camera provides the 12 MP 2× framing. The iPhone 16 Pro has a separate 5× telephoto camera.", IPHONE_16),
    },
    "google|pixel 9a": {
        "fit": "Choose the 186 g Pixel 9a if you want a 6.3-inch OLED, a 5,100 mAh typical battery and Qi charging. Its Tensor G4 and India storage match the Pixel 10a.",
        "tradeoff": "The 10a has brighter quoted HDR output and Gorilla Glass 7i rather than Gorilla Glass 3. Neither has a dedicated telephoto; choose the Pixel 10 if 5× optical zoom matters.",
        "source": PIXEL_9A, "variants_source": PIXEL_9A,
        "variants": (("8 GB + 256 GB", "Google Store India lists this configuration. Match the listing and warranty before buying."),),
        "facts": (("battery_minimum_mah", "Minimum battery capacity", "5,000 mAh minimum; 5,100 mAh typical. These numbers do not describe runtime.", PIXEL_9A),),
        "faq": ("Does it have a dedicated telephoto camera?", "No. Google lists a 48 MP wide camera and 13 MP ultrawide. The 8× Super Zoom figure is not 8× optical zoom.", PIXEL_9A),
    },
    "google|pixel 10a": {
        "fit": "Choose the Pixel 10a if you want a 183 g phone with a 6.3-inch OLED and Gorilla Glass 7i. It is 21 g lighter than the Pixel 10.",
        "tradeoff": "The rear cameras are wide and ultrawide only. Choose the Pixel 10 if you often photograph distant subjects and want a separate 5× lens.",
        "source": PIXEL_10A, "variants_source": PIXEL_10A,
        "variants": (("8 GB + 256 GB", "The configuration on Google Store India. Check the seller lists the same RAM and storage before buying."),),
        "facts": (("battery_minimum_mah", "Minimum battery capacity", "5,000 mAh minimum; 5,100 mAh typical. Neither is measured runtime.", PIXEL_10A),),
        "faq": ("Do I get a newer processor than in the Pixel 9a?", "No. Google lists Tensor G4 on both and the same typical battery capacity. Compare the display glass and brightness before upgrading.", PIXEL_10A),
    },
    "google|pixel 10": {
        "fit": "Choose the Pixel 10 if you want a 6.3-inch phone with a dedicated 10.8 MP 5× optical zoom camera for distant subjects.",
        "tradeoff": "It weighs 204 g. The Pixel 10a is lighter at 183 g if you can give up the dedicated telephoto.",
        "source": PIXEL_10, "variants_source": PIXEL_10,
        "variants": (("12 GB + 256 GB", "Google Store India lists this configuration. Match the listing before buying; do not assume variants shown in other countries are sold in India."),),
        "facts": (
            ("telephoto_optical_zoom", "Telephoto optical zoom", "5× optical on the dedicated 10.8 MP camera, with optical image stabilisation.", PIXEL_10),
            ("battery_minimum_mah", "Minimum battery capacity", "4,835 mAh minimum; 4,970 mAh typical.", PIXEL_10),
        ),
        "faq": ("Is 20× zoom optical?", "No. Google lists a dedicated 5× optical telephoto and Super Zoom up to 20×. These are different specifications.", PIXEL_10),
    },
    "oppo|find x9 5g": {
        "fit": "Consider it if you want a 6.59-inch 120 Hz display, a 7,025 mAh typical battery and a dedicated telephoto camera.",
        "tradeoff": "These specifications do not establish battery life, camera quality or sustained gaming performance. Compare independent tests if those decide your purchase.",
        "source": "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/",
        "variants_source": "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/",
        "variants": (
            ("12 GB + 256 GB", "The lower-capacity India configuration; OPPO lists LPDDR5X RAM and UFS 4.1 storage."),
            ("16 GB + 512 GB", "Twice the storage and more RAM; useful only if your apps or offline files need the extra capacity."),
        ),
        "facts": (("battery_rated_mah", "Rated battery capacity", "6,840 mAh rated (25.65 Wh) for India model CPH2797; this is capacity, not measured screen time.", "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"),),
        "faq": ("Does 7,025 mAh tell me how long the battery lasts?", "No. It is OPPO’s typical capacity figure. Battery runtime depends on use and needs independent testing.", "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"),
    },
    "nothing|phone 3a": {
        "fit": "Consider it for a dedicated 50 MP 2× optical lens for portraits and the Glyph lights. You get a separate zoom camera rather than relying only on the main sensor.",
        "tradeoff": "Skip it if wireless charging matters. Charging is wired, up to 50 W.",
        "source": NOTHING_SPECS, "variants_source": NOTHING,
        "variants": (
            ("8 GB + 128 GB", "Choose this if you mostly stream and keep few large apps offline."),
            ("8 GB + 256 GB", "Same RAM, twice the storage for downloads and video."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB or 8 GB + 256 GB at launch.", NOTHING),),
        "faq": ("Is this the same as the Phone (3a) Pro?", "No. This page covers the standard Phone (3a), with a 2× telephoto camera.", NOTHING),
    },
    "samsung|galaxy a36 5g": {
        "fit": "Consider it if you plan to keep your phone for several years: Samsung promises six OS generations and six years of security updates.",
        "tradeoff": "Look elsewhere for a dedicated zoom lens. Samsung lists a 50 MP main camera, an 8 MP ultrawide and a 5 MP macro.",
        "source": SAMSUNG, "variants_source": SAMSUNG_VARIANTS,
        "variants": (
            ("8 GB + 128 GB", "The smaller option if you do not keep many large files offline."),
            ("8 GB or 12 GB + 256 GB", "More space for apps and video. Choose 12 GB only if you need the extra RAM."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB in Samsung India’s buying tool.", SAMSUNG_VARIANTS),),
        "faq": ("Is the ultrawide 12 MP?", "No. It is 8 MP; 12 MP is the front camera.", SAMSUNG),
    },
    "oneplus|13r": {
        "fit": "Choose the 13R if you want Snapdragon 8 Gen 3, a 6,000 mAh typical battery and a dedicated 50 MP 2× lens for portraits.",
        "tradeoff": "Choose the OnePlus 12 instead if you need 3× optical reach or wireless charging. The 13R weighs 206 g and its front camera tops out at 1080p at 30 fps.",
        "source": ONEPLUS, "variants_source": ONEPLUS,
        "variants": (
            ("12 GB + 256 GB", "UFS 4.0. Start here if you do not keep a large offline library."),
            ("16 GB + 512 GB", "Also UFS 4.0; the upgrade is capacity, not a different storage standard."),
        ),
        "facts": (
            ("front_video", "Front video recording", "Up to 1080p at 30 fps.", ONEPLUS),
            ("telephoto_zoom", "Telephoto optical zoom", "2× optical zoom on the dedicated 50 MP camera.", ONEPLUS),
        ),
        "faq": ("What does the 6,000 mAh rating mean?", "OnePlus lists 6,000 mAh typical and 5,860 mAh rated. Neither is a screen-time result.", ONEPLUS),
    },
    "iqoo|neo 10": {
        "fit": "Consider it if gaming and charging matter: Snapdragon 8s Gen 4, a 7,000 mAh typical battery and up to 120 W wired charging.",
        "tradeoff": "Look elsewhere for a dedicated telephoto camera or if you prefer a lighter phone. iQOO lists a main camera and ultrawide, and a weight of 206 g.",
        "source": IQOO_PARAMS, "variants_source": IQOO,
        "variants": (
            ("8 GB + 128 GB", "iQOO’s UFS 4.1 footnote does not cover this configuration."),
            ("8 GB or 12 GB + 256 GB; 16 GB + 512 GB", "iQOO confirms UFS 4.1 for both storage capacities."),
        ),
        "facts": (("bypass_charging", "Bypass charging", "iQOO lists a bypass mode that prioritizes powering the phone during supported gaming use.", IQOO),),
        "faq": ("Is its battery 6,800 or 7,000 mAh?", "Both are manufacturer figures: 6,800 mAh rated and 7,000 mAh typical, expressed at the equivalent single-cell voltage.", IQOO),
    },
    "oneplus|12": {
        "fit": "Consider it for a stabilized 3× optical periscope and 50 W AIRVOOC wireless charging with compatible equipment.",
        "tradeoff": "If you mainly carry your phone one-handed, compare it with a lighter option first: OnePlus lists 220 g.",
        "source": "https://www.oneplus.in/12/specs", "variants_source": "https://www.oneplus.in/12/specs",
        "variants": (
            ("12 GB + 256 GB", "Pick this if you do not maintain a large offline library."),
            ("16 GB + 512 GB", "The extra storage is useful for long video clips and large games."),
        ),
        "facts": (("telephoto_optical_zoom", "Telephoto optical zoom", "3× on the dedicated 64 MP lens.", "https://www.oneplus.in/12/specs"),),
        "faq": ("Does the 6× setting use a separate lens?", "No. OnePlus lists a dedicated 64 MP 3× periscope with OIS and 6× in-sensor zoom from that camera.", "https://www.oneplus.in/12/specs"),
    },
    "oneplus|13": {
        "fit": "Consider it for Snapdragon 8 Elite performance and fast wired and wireless charging.",
        "tradeoff": "If you want 1 TB in a different finish, check the listing carefully. OnePlus India specifies 1 TB with Black Eclipse.",
        "source": "https://www.oneplus.in/13/specs", "variants_source": "https://www.oneplus.in/13/specs",
        "variants": (
            ("12 GB + 256 GB", "Start here for streaming, apps and ordinary photo storage."),
            ("16 GB + 512 GB", "Pick this if you keep large games or shoot and retain lots of video."),
            ("24 GB + 1 TB", "Listed for Black Eclipse; useful for a large offline library."),
        ),
        "facts": (("india_top_finish", "1 TB India finish", "24 GB RAM / 1 TB storage is listed for Black Eclipse.", "https://www.oneplus.in/13/specs"),),
        "faq": ("Is the storage type the same across variants?", "OnePlus India lists UFS 4.0 for the 256 GB, 512 GB and 1 TB options.", "https://www.oneplus.in/13/specs"),
    },
    "samsung|galaxy a56 5g": {
        "fit": "Consider it if your priorities are long software support and an ultrawide camera for group photos.",
        "tradeoff": "Choose a different model if you want dedicated optical zoom. Samsung lists a main, ultrawide and macro camera, not a telephoto.",
        "source": "https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezahins/",
        "variants_source": "https://www.samsung.com/in/smartphones/galaxy-a56/buy/",
        "variants": (
            ("8 GB + 128 GB", "Consider this if you do not store many large apps or videos locally."),
            ("8 GB or 12 GB + 256 GB", "Choose 256 GB for more space, and 12 GB RAM only if you need the extra headroom."),
        ),
        "facts": (("india_configurations", "India RAM and storage", "8 GB + 128 GB, 8 GB + 256 GB or 12 GB + 256 GB.", "https://www.samsung.com/in/smartphones/galaxy-a56/buy/"),),
        "faq": ("What update support does Samsung promise?", "Up to six generations of OS upgrades and up to six years of security updates.", "https://www.samsung.com/in/business/smartphones/galaxy-a/galaxy-a56-5g-awesome-lightgray-256gb-sm-a566ezahins/"),
    },
}


OP12_SPEC = "https://www.oneplus.in/12/specs"
OP13_SPEC = "https://www.oneplus.in/13/specs"
FIND_X9_SPEC = "https://www.oppo.com/in/smartphones/series-find-x/find-x9/specs/"
RENO16_SPEC = "https://www.oppo.com/in/smartphones/series-reno/reno16/specs/"
F35_SPEC = "https://www.oppo.com/in/smartphones/series-f/f35-5g/specs/"
F35_PRO_SPEC = "https://www.oppo.com/in/smartphones/series-f/f35-pro-5g/specs/"
VIRAT_PRO_SKU = "https://www.flipkart.com/lava-virat-v1-pro-5g-spiti-frost-128-gb/p/itmd2711f16b802e"
GALAXY_A_SERIES = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"
GALAXY_A_CAMERAS = "https://news.samsung.com/in/samsung-marks-a-step-forward-with-ai-for-everyone-by-introducing-new-galaxy-a56-5g-galaxy-a36-5g-and-galaxy-a26-5g"

# Each comparison is editorial, not a ranking. All links are to existing reviewed routes.
TRUST_COMPARISONS = {
    "oneplus|12": (
        ("OnePlus 12", "", "Choose it for the 3× optical periscope with OIS or the 6.82-inch QHD+ screen. Its 6× option is in-sensor zoom, not another lens.", OP12_SPEC),
        ("OnePlus 13R", "/phones/oneplus-13r/", "Compare if a 206 g phone and a 6,000 mAh listed battery suit you better than the 220 g OnePlus 12. The 13R has 2× optical reach, rather than 3×. Capacity alone does not predict runtime.", ONEPLUS),
        ("OnePlus 13", "/phones/oneplus-13/", "Compare if you need the 1 TB India variant or Snapdragon 8 Elite. OnePlus lists 100 W SUPERVOOC, 50 W AIRVOOC and a separate OIS 3× camera on the 13 too.", OP13_SPEC),
    ),
    "vivo|x200 pro": (
        ("vivo X200 Pro", "", "Consider it for the 3.7× optical telephoto and 6.78-inch display if you do not mind the extra weight.", X200_PRO_IN),
        ("vivo X500 Pro", "", "Compare if you prefer a 6.36-inch screen. The India X500 Pro lists a 64 MP OIS telephoto; do not mistake it for the Pro Max's 200 MP unit.", X500_PRO_IN),
    ),
    "samsung|galaxy s25 fe": (
        ("Galaxy S25 FE", "", "Choose it for a 6.7-inch screen and 4,900 mAh typical capacity (4,755 mAh rated) if you prefer a larger phone.", S25_FE_IN),
        ("Galaxy S24", "/phones/samsung-galaxy-s24/", "Compare for one-handed use: the reviewed India S24 is 6.2 inches and 167 g, with a 4,000 mAh typical battery.", S24_IN_HANDSET),
    ),
    "samsung|galaxy m47 5g": (
        ("Galaxy M47 5G", "", "Choose it if the 6,000 mAh typical battery and up to 45 W charging matter more than a lighter phone.", M47_IN),
        ("Galaxy M36 5G", "/phones/under-15000/samsung-galaxy-m36-5g/", "Compare if you want a lighter device. Samsung lists 197 g, 5,000 mAh typical and 25 W charging for the reviewed India version.", M36_IN),
    ),
    "vivo|v60": (
        ("vivo V60", "", "Consider it for the 192 g Mist Gray finish and larger physical RAM options. Both models have a 50 MP dedicated stabilized telephoto.", VIVO_V60_INDIA),
        ("vivo V80", "/phones/new-india-mobiles/vivo-v80/", "Compare for 7,200 mAh typical versus 6,500 mAh and UFS 3.1 versus UFS 2.2; both list 90 W wired charging.", VIVO_V80_INDIA),
    ),
    "vivo|t5x 5g": (
        ("vivo T5x 5G", "", "Pick it if 7,200 mAh capacity, 44 W charging and a 120 Hz LCD fit your use.", VIVO_T5X_INDIA),
        ("vivo T5 Pro 5G", "/phones/vivo-t5-pro-5g/", "Compare if you want 90 W charging, higher listed battery capacity or AMOLED. Battery capacity alone does not prove runtime.", VIVO_T5_PRO_INDIA),
    ),
    "vivo|t5 pro 5g": (
        ("vivo T5 Pro 5G", "", "Choose it for the larger 9,020 mAh battery, 90 W charging and an AMOLED display up to 144 Hz.", VIVO_T5_PRO_INDIA),
        ("vivo T5x 5G", "/phones/vivo-t5x-5g/", "Compare if 7,200 mAh, 44 W charging and a 120 Hz LCD meet your needs. Capacity is not measured battery life.", VIVO_T5X_INDIA),
    ),
    "motorola|signature": (
        ("Motorola Signature", "", "Consider it for the 186 g design, 3× optical camera and the 1 TB option in the India catalog.", MOTOSIG_SUPPORT),
        ("Motorola Signature 27", "/phones/new-india-mobiles/motorola-signature-27/", "Compare if you need the newer model’s larger manufacturer-listed battery. Do not treat a larger capacity as a measured runtime result.", MOTOSIG27_INDIA),
    ),
    "motorola|edge 60 fusion": (
        ("Motorola Edge 60 Fusion", "", "Choose it for a curved 1.5K display and 68 W wired charging. Motorola India documents a 5,500 mAh battery and Dimensity 7400.", MOTO60_SUPPORT),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if Samsung’s six-generation software promise matters more than the Edge 60 Fusion’s 68 W charging. Samsung lists 45 W for the A36.", A36_INDIA_LAUNCH),
    ),
    "iqoo|13": (
        ("iQOO 13", "", "Choose it for Snapdragon 8 Elite, the 3168 × 1440 display or its dedicated 2× camera.", IQOO13_SPEC),
        ("iQOO Neo 10", "/phones/iqoo-neo-10/", "Compare if the dedicated telephoto is not a priority. Both models list 120 W charging; the Neo 10 has a 7,000 mAh typical India battery versus 6,000 mAh on the iQOO 13.", IQOO_PARAMS),
    ),
    "realme|p4 lite 5g": (
        ("realme P4 Lite 5G", "", "Choose it if the 7,000 mAh typical battery or the up-to-144 Hz refresh rate is the deciding factor.", REALME_P4_LITE_5G),
        ("iQOO Z10 Lite 5G", "/phones/under-15000/iqoo-z10-lite-5g/", "Compare if you want a 50 MP main camera. iQOO lists 6,000 mAh typical and 15 W charging; the camera numbers alone do not establish image quality.", IQOO_Z10_LITE),
    ),
    "samsung|galaxy a57 5g": (
        ("Galaxy A57 5G", "", "Choose it if the 179 g design and 12 MP ultrawide matter.", A57_SPEC),
        ("Galaxy A37 5G", "/phones/samsung-galaxy-a37-5g/", "Compare if an 8 MP ultrawide is enough or if you prefer a 128 GB configuration. Samsung India lists 45 W charging and an optically stabilised 50 MP main camera for both models.", A37_INDIA),
    ),
    "samsung|galaxy a37 5g": (
        ("Galaxy A37 5G", "", "Choose it for the IP68 rating and the 12 GB RAM India option.", A37_INDIA),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if it costs less and IP67 is enough. Samsung lists 45 W charging for both.", A36_INDIA_LAUNCH),
    ),
    "samsung|galaxy a27 5g": (
        ("Galaxy A27 5G", "", "Choose it for up to 2 TB microSD support or for its software update promise; confirm the exact India variant.", A27_SPEC),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Consider it if 45 W wired charging and an 8 MP ultrawide matter more than the A27’s memory card option.", SAMSUNG),
        ("Galaxy A35 5G", "/phones/samsung-galaxy-a35-5g/", "Consider it if you value its documented IP67 rating and up to 1 TB microSD support; it launched with a shorter update promise.", A35_SPEC),
    ),
    "samsung|galaxy a35 5g": (
        ("Galaxy A35 5G", "", "Choose it if the microSD slot matters and the 8 MP ultrawide is enough.", A35_SPEC),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if you want 45 W charging or Samsung’s longer six-generation OS upgrade promise.", A36_INDIA_LAUNCH),
        ("Galaxy A55 5G", "/phones/samsung-galaxy-a55-5g/", "Compare if you want a 12 MP ultrawide or the 12 GB physical RAM option listed at launch.", A35_LAUNCH),
    ),
    "samsung|galaxy m17e 5g": (
        ("Galaxy M17e 5G", "", "Choose it for the 120 Hz option and the larger stated battery capacity. Capacity alone does not establish battery life.", M17E_SPEC),
        ("Galaxy M17 5G", "/phones/samsung-galaxy-m17-5g/", "Choose the M17 if you want a sharper Full HD+ Super AMOLED display, optical stabilisation and a separate ultrawide.", M17_SPEC),
    ),
    "samsung|galaxy m17 5g": (
        ("Galaxy M17 5G", "", "Choose it for the stabilised main camera, a separate ultrawide, and a Full HD+ Super AMOLED display.", M17_SPEC),
        ("Galaxy M17e 5G", "/phones/samsung-galaxy-m17e-5g/", "Compare if a 120 Hz display and 6,000 mAh listed battery capacity matter more. Its rear setup is a main camera and a depth camera; capacity alone does not measure runtime.", M17E_INDIA),
    ),
    "samsung|galaxy f70 pro 5g": (
        ("Galaxy F70 Pro 5G", "", "Choose it if the combination of 6,000 mAh typical and 45 W charging suits you. These numbers are not a battery-runtime test.", SAMSUNG_F70PRO),
        ("Galaxy F70e 5G", "/phones/samsung-galaxy-f70e-5g/", "Compare if the shared 6,000 mAh typical capacity matters more than getting the Pro model’s other features.", SAMSUNG_F70E),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if 45 W charging is your priority. Samsung lists 45 W on both, but the A36 has a 5,000 mAh typical battery.", SAMSUNG_A56),
    ),
    "poco|x7 pro": (
        ("POCO X7 Pro", "", "The India version combines 6,550 mAh typical capacity and 90 W charging. Use Xiaomi’s India-specific note, not the global marketing capacity.", POCO_X7_PRO),
        ("iQOO Neo 10", "/phones/iqoo-neo-10/", "Compare for 120 W wired charging and a 7,000 mAh typical battery. Those figures do not by themselves establish real-world runtime or charging time.", IQOO_PARAMS),
    ),
    "vivo|t4x 5g": (
        ("vivo T4x 5G", "", "The 6,500 mAh typical capacity, 44 W charging and rear 4K recording are the reasons to consider it. Its display is LCD.", VIVO_T4X),
        ("Redmi Note 14 5G", "/phones/redmi-note-14-5g/", "Compare if an AMOLED display, ultrawide camera or stabilised main camera matters more to you.", REDMI_NOTE14),
        ("iQOO Z10 Lite 5G", "/phones/under-15000/iqoo-z10-lite-5g/", "Compare if you need 5G but not the vivo’s chipset or video features. iQOO lists 6,000 mAh typical, not measured runtime.", IQOO_Z10_LITE),
    ),
    "samsung|galaxy f70e 5g": (
        ("Galaxy F70e 5G", "", "Choose it if its 6,000 mAh typical battery is a priority. Listed capacity is not measured battery life.", SAMSUNG_F70E),
        ("Galaxy F36 5G", "/phones/samsung-galaxy-f36-5g/", "Compare if you want an optically stabilised 50 MP main camera and Super AMOLED. Samsung lists 5,000 mAh for this model.", SAMSUNG_F36),
        ("iQOO Z10 Lite 5G", "/phones/under-15000/iqoo-z10-lite-5g/", "Compare if you want another 6,000 mAh typical 5G phone. iQOO lists IP64 on that model, not an immersion rating.", "https://www.iqoo.com/in/products/z10-lite"),
    ),
    "samsung|galaxy f36 5g": (
        ("Galaxy F36 5G", "", "Choose it for 50 MP OIS and a 120 Hz Super AMOLED display. Samsung’s launch promise is six Android upgrades and six years of security updates.", SAMSUNG_F36),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if you value 45 W wired charging; the F36 lists 25 W.", SAMSUNG_A56),
        ("Galaxy F70e 5G", "/phones/samsung-galaxy-f70e-5g/", "Consider it if the maker-listed 6,000 mAh typical capacity matters more to you. Capacity alone does not establish longer runtime.", SAMSUNG_F70E),
    ),
    "redmi|note 14 5g": (
        ("Redmi Note 14 5G", "", "Choose it for 120 Hz AMOLED and the stabilised 50 MP main camera if IP64 splash protection suits you.", REDMI_NOTE14),
        ("Redmi Note 14 Pro 5G", "", "Compare for the IP68 rating and the 5,500 mAh typical battery on the India specification sheet. Capacity alone does not establish longer runtime.", REDMI_NOTE14_PRO),
    ),
    "samsung|galaxy a55 5g": (
        ("Galaxy A55 5G", "", "Consider it for microSD expansion and a 120 Hz Super AMOLED display. A memory card uses the hybrid slot.", SAMSUNG_A55),
        ("Galaxy A56 5G", "/phones/samsung-galaxy-a56-5g/", "Compare if you value the newer model’s 45 W wired charging or Samsung’s promise of six OS generations and six years of security updates.", SAMSUNG_A56),
    ),
    "oneplus|n6 lite": (
        ("OnePlus N6 Lite", "", "Choose it if 4G is enough and the 7,000 mAh typical battery or expandable storage is a priority.", N6_LITE),
        ("iQOO Z10 Lite 5G", "/phones/under-15000/iqoo-z10-lite-5g/", "Consider it if you need 5G. iQOO lists a 6,000 mAh typical battery. Capacity alone does not compare battery life.", IQOO_Z10_LITE),
    ),
    "nothing|phone 3a": (
        ("Nothing Phone (3a)", "", "Choose it for the dedicated 2× optical portrait camera. Nothing lists the 4× setting separately as lossless zoom, not a second lens.", NOTHING_SPECS),
        ("Nothing Phone (3a) Pro", "", "Compare if you want more optical reach: the Pro uses a dedicated 3× optical camera with a different sensor.", NOTHING_3A_PRO),
        ("Samsung Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Compare if Samsung’s six years of security updates matter more than a dedicated telephoto. The A36 uses main, ultrawide and macro rear cameras.", SAMSUNG),
    ),
    "apple|iphone 17 pro max": (
        ("iPhone 17 Pro Max", "", "Choose it for a 6.9-inch display or for 2 TB storage. It weighs 233 g.", IPHONE_17_PRO_MAX),
        ("iPhone 17 Pro", "/phones/apple-iphone-17-pro/", "Choose the 206 g phone if 6.3 inches is enough. It has the same dedicated 4× telephoto, with storage up to 1 TB.", IPHONE_17_PRO),
        ("iPhone 17", "/phones/apple-iphone-17/", "Consider it if you want a 120 Hz ProMotion display but do not need a separate telephoto or the larger Max screen.", IPHONE_17),
    ),
    "apple|iphone 17 pro": (
        ("iPhone 17 Pro", "", "A dedicated 4× telephoto in the 6.3-inch size. The 8× optical-quality mode uses the same camera.", IPHONE_17_PRO),
        ("iPhone 17", "/phones/apple-iphone-17/", "Choose the standard phone if you want a similar display size and 120 Hz ProMotion but do not need a dedicated zoom lens.", IPHONE_17),
        ("iPhone 17 Pro Max", "/phones/apple-iphone-17-pro-max/", "Choose the larger 6.9-inch screen if you prefer the extra space and are comfortable carrying 233 g. It has the same 4× dedicated lens.", IPHONE_17_PRO_MAX),
    ),
    "apple|iphone 16 pro": (
        ("iPhone 16 Pro", "", "The separate 5× telephoto is the reason to choose it for distant subjects. It has a 6.3-inch ProMotion display.", IPHONE_16_PRO),
        ("iPhone 16", "/phones/apple-iphone-16/", "Choose the 170 g model if a lighter phone matters more than a dedicated telephoto. Its 2× framing comes from the main camera.", IPHONE_16),
        ("iPhone 17 Pro", "/phones/apple-iphone-17-pro/", "Compare its dedicated 4× telephoto and 8× optical-quality mode. The 8× mode is not a separate lens.", IPHONE_17_PRO),
    ),
    "apple|iphone 16": (
        ("iPhone 16", "", "Choose it for the 170 g body and 6.1-inch display. The main camera handles 1× and 2× framing.", IPHONE_16),
        ("iPhone 16 Pro", "/phones/apple-iphone-16-pro/", "Choose it for the dedicated 5× telephoto camera or ProMotion. At 199 g, it weighs 29 g more.", IPHONE_16_PRO),
        ("iPhone 17", "/phones/apple-iphone-17/", "Compare for a 6.3-inch display with ProMotion up to 120 Hz and the 18 MP Center Stage front camera.", IPHONE_17),
    ),
    "google|pixel 9a": (
        ("Pixel 9a", "", "The 186 g model has Qi charging and a 5,100 mAh typical battery. Google lists up to 1,800 nits HDR, separately from the 2,700 nits peak rating.", PIXEL_9A),
        ("Pixel 10a", "/phones/google-pixel-10a/", "Compare for Gorilla Glass 7i and up to 2,000 nits HDR brightness. Google lists the same Tensor G4, 8 GB RAM and 256 GB storage on both.", PIXEL_10A),
        ("Pixel 10", "/phones/google-pixel-10/", "Choose it for the dedicated 5× optical telephoto or magnetic Qi2 charging. It weighs 204 g.", PIXEL_10),
    ),
    "google|pixel 10a": (
        ("Pixel 10a", "", "Choose it for the 183 g weight and Gorilla Glass 7i. Google lists up to 2,000 nits HDR and 3,000 nits peak; those are different measurements.", PIXEL_10A),
        ("Pixel 9a", "/phones/google-pixel-9a/", "If you already own one, the 10a still has the same Tensor G4 and 5,100 mAh typical battery. The 9a has Gorilla Glass 3 and is rated up to 1,800 nits HDR.", PIXEL_9A),
        ("Pixel 10", "/phones/google-pixel-10/", "Pick it for a dedicated 5× optical telephoto or magnetic Qi2 charging. At 204 g, it is heavier than the 10a.", PIXEL_10),
    ),
    "google|pixel 10": (
        ("Pixel 10", "", "The 10.8 MP 5× telephoto is the main reason to choose it over the 10a. Google also lists Qi2 wireless charging up to 15 W.", PIXEL_10),
        ("Pixel 10a", "/phones/google-pixel-10a/", "Choose the 183 g 10a if you want a lighter phone and only need its wide and ultrawide rear cameras.", PIXEL_10A),
        ("Pixel 10 Pro", "", "Consider the Pro if you want a 48 MP 5× telephoto and 16 GB RAM. Both phones have 5× optical zoom; that alone does not establish image quality.", PIXEL_10_PRO),
    ),
    "oneplus|13r": (
        ("OnePlus 13R", "", "A 50 MP 2× optical portrait lens, 6,000 mAh typical battery and 80 W wired charging. The India spec sheet lists wired charging only.", ONEPLUS),
        ("OnePlus 12", "/phones/oneplus-12/", "Same Snapdragon 8 Gen 3, but a 3× telephoto and up to 50 W wireless charging. Heavier at 220 g, with a 5,400 mAh typical battery.", OP12_SPEC),
        ("OnePlus 13", "/phones/oneplus-13/", "Choose it for Snapdragon 8 Elite, 3× optical zoom or up to 50 W wireless charging. It also has a 6,000 mAh typical battery.", OP13_SPEC),
    ),
    "oneplus|13": (
        ("OnePlus 13", "", "Snapdragon 8 Elite, 6,000 mAh typical and up to 50 W wireless charging.", OP13_SPEC),
        ("OnePlus 12", "/phones/oneplus-12/", "Consider it if the same storage costs noticeably less and you still want 3× optical zoom and 50 W wireless charging.", OP12_SPEC),
        ("OPPO Find X9 5G", "/phones/oppo-find-x9-5g/", "Compare for a smaller 6.59-inch display and a larger 7,025 mAh typical capacity. Capacity alone does not predict runtime.", FIND_X9_SPEC),
    ),
    "samsung|galaxy a56 5g": (
        ("Galaxy A56 5G", "", "Choose this for Exynos 1580 and a 12 MP ultrawide. It has no dedicated telephoto lens.", GALAXY_A_CAMERAS),
        ("Galaxy A36 5G", "/phones/samsung-galaxy-a36-5g/", "Consider it if it costs less and an 8 MP ultrawide is enough. Both Galaxy models have 45 W charging and Samsung’s six-generation OS upgrade promise.", GALAXY_A_SERIES),
        ("OnePlus 13R", "/phones/oneplus-13r/", "Compare if a dedicated 2× portrait lens and 6,000 mAh battery matter more to you.", ONEPLUS),
    ),
    "oppo|find x9 5g": (
        ("OPPO Find X9 5G", "", "Choose it for the 6.59-inch screen, 7,025 mAh typical battery, and up to 50 W wireless charging.", FIND_X9_SPEC),
        ("OnePlus 13", "/phones/oneplus-13/", "Compare for a larger 6.82-inch display and Snapdragon 8 Elite; it also supports up to 50 W wireless charging.", OP13_SPEC),
        ("OPPO Reno16 5G", "/phones/india-market-demand-q3-2026/oppo-reno16-5g/", "Consider it if the autofocus selfie camera and dedicated rear telephoto matter more than wireless charging.", RENO16_SPEC),
    ),
    "samsung|galaxy a36 5g": (
        ("Galaxy A36 5G", "", "Choose it for six generations of OS upgrades and 45 W wired charging. The rear ultrawide is 8 MP.", GALAXY_A_SERIES),
        ("Galaxy A56 5G", "/phones/samsung-galaxy-a56-5g/", "Consider paying more if you want Exynos 1580 and a 12 MP ultrawide, rather than the A36’s 8 MP.", GALAXY_A_CAMERAS),
        ("OnePlus 13R", "/phones/oneplus-13r/", "Compare if a dedicated 2× portrait camera and a 6,000 mAh battery matter more to you.", ONEPLUS),
    ),
    "iqoo|neo 10": (
        ("iQOO Neo 10", "", "Choose it for the 7,000 mAh typical battery, up to 120 W wired charging, and bypass charging in supported games.", IQOO),
        ("OnePlus 13R", "/phones/oneplus-13r/", "Compare if you want a dedicated 2× optical portrait camera and a Snapdragon 8 Gen 3.", ONEPLUS),
        ("OnePlus Nord 4", "/phones/oneplus-nord-4/", "Compare for an aluminum body and the stated long update commitment, rather than gaming-specific charging modes.", "https://www.oneplus.in/nord-4"),
    ),
    "oppo|f35 5g": (
        ("OPPO F35 5G", "", "Choose it for a 50 MP autofocus selfie camera and expandable storage. It has no rear ultrawide.", F35_SPEC),
        ("OPPO F35 Pro 5G", "/phones/new-india-mobiles/oppo-f35-pro-5g/", "Consider the Pro for an 8 MP rear ultrawide, OIS on the main camera, or the 256 GB configuration. Both list 80 W and 8,000 mAh typical.", F35_PRO_SPEC),
    ),
    "oppo|f35 pro 5g": (
        ("OPPO F35 Pro 5G", "", "Choose it for the OIS main camera, rear ultrawide and 256 GB option. Compare these upgrades, not just the Pro name.", F35_PRO_SPEC),
        ("OPPO F35 5G", "/phones/new-india-mobiles/oppo-f35-5g/", "Choose the standard model if you want the selfie camera and a memory card. OPPO lists card support on the F35, not on the Pro.", F35_SPEC),
    ),
    "lava|virat v1 pro 5g": (
        ("Lava Virat V1 Pro 5G", "", "The checked LXX527 is 6 GB / 128 GB with a Unisoc T8200, 6,000 mAh battery and 120 Hz HD+ screen.", VIRAT_PRO_SKU),
        ("Lava Virat V1 5G", "/phones/under-15000/lava-virat-v1-5g/", "The reviewed Sonar Gold India listing has 4 GB physical RAM / 128 GB and a 13 MP main camera. Compare exact variants rather than assuming Pro specs.", "https://www.flipkart.com/lava-virat-v1-5g-sonar-gold-128-gb/p/itm69174bc608491"),
    ),
    "oppo|reno16 5g": (
        ("OPPO Reno16 5G", "", "Choose it for a 50 MP autofocus selfie camera and a separate 50 MP stabilized rear telephoto.", RENO16_SPEC),
        ("OPPO Find X9 5G", "/phones/oppo-find-x9-5g/", "Compare if wireless charging or the larger listed battery capacity matters. OPPO lists up to 50 W wireless charging and 7,025 mAh typical.", FIND_X9_SPEC),
        ("Galaxy A56 5G", "/phones/samsung-galaxy-a56-5g/", "Compare if Samsung’s six-generation OS upgrade commitment matters more than a dedicated telephoto camera.", GALAXY_A_SERIES),
    ),
}
EXTRA_FAQS = {
    "motorola|signature": (
        ("Is the 50 W rating for wired or wireless charging?", "It is the listed maximum for TurboPower wireless charging. Motorola separately lists 90 W wired charging.", MOTOSIG_SUPPORT),
    ),
    "motorola|edge 60 fusion": (
        ("Is this the same battery as overseas listings?", "Use the Motorola India value, 5,500 mAh. Motorola notes that some specifications vary by market.", MOTO60_SUPPORT),
    ),
    "iqoo|13": (
        ("Does the 144 Hz display guarantee native 144 fps gaming?", "No. iQOO describes display refresh and game frame interpolation separately. Native performance varies by title and settings.", IQOO13_FEATURES),
    ),
    "realme|p4 lite 5g": (
        ("Is every realme P4 Lite a 5G phone?", "No. realme lists P4 Lite and P4 Lite 5G separately; match the full name on the box or retailer listing.", REALME_P4_LITE_5G),
    ),
    "samsung|galaxy a57 5g": (
        ("Is the 12 MP rear camera a zoom lens?", "No. It is the ultrawide; Samsung lists a 50 MP main and 5 MP macro as the other rear cameras.", A57_8GB),
    ),
    "samsung|galaxy a37 5g": (
        ("Is 12 GB a different storage tier?", "No. Samsung India lists both 8 GB and 12 GB RAM versions with 256 GB of storage.", A37_INDIA),
    ),
    "samsung|galaxy a27 5g": (
        ("Does it have optical zoom?", "Samsung lists digital zoom, not a separate optical zoom camera. OIS applies to the main camera.", A27_SPEC),
        ("Do the security updates start when I buy it?", "No. Samsung measures the support term from the model’s initial global launch.", A27_SUPPORT),
    ),
    "samsung|galaxy a35 5g": (
        ("Is the ultrawide 12 MP like the Galaxy A55?", "No. Samsung lists an 8 MP ultrawide on the A35 and a 12 MP ultrawide on the A55.", A35_LAUNCH),
        ("Is a 25 W charger included?", "No. Samsung says the compatible wall charger is sold separately.", A35_SPEC),
    ),
    "samsung|galaxy m17e 5g": (
        ("Is the 2 MP camera an ultrawide?", "No. Samsung describes it as a depth camera paired with the 50 MP main camera.", M17E_INDIA),
        ("How long is the update promise?", "Samsung India promises six generations of OS upgrades and six years of security updates from launch.", M17E_INDIA),
    ),
    "samsung|galaxy m17 5g": (
        ("Does the phone take two SIMs and a microSD card at once?", "No. The second slot is shared, so choose a second nano-SIM or a memory card.", M17_SPEC),
    ),
    "samsung|galaxy f70 pro 5g": (
        ("Where can I check the 8 GB + 128 GB specification?", "The linked Samsung India SKU lists 8 GB memory and 128 GB storage.", SAMSUNG_F70PRO_8),
        ("Did Samsung list a 256 GB option?", "Yes, Samsung India documents an 8 GB + 256 GB configuration; check stock separately.", SAMSUNG_F70PRO_256),
    ),
    "poco|x7 pro": (
        ("Where was the 12 GB + 256 GB India variant checked?", "The linked India retailer listing is Nebula Green. Availability needs a fresh seller check.", POCO_X7_PRO_12),
        ("Does 90 W mean it draws that power throughout a charge?", "No. Xiaomi lists 90 W HyperCharge as supported charging power, not a constant rate.", POCO_X7_PRO_BATTERY),
    ),
    "vivo|t4x 5g": (
        ("Is the battery 6,500 mAh or 6,360 mAh?", "Both are from vivo India: 6,500 mAh is typical, and 6,360 mAh is rated.", VIVO_T4X),
        ("Does it have an ultrawide camera?", "No. vivo lists a 50 MP main camera and a 2 MP bokeh camera on the back.", VIVO_T4X),
    ),
    "samsung|galaxy f70e 5g": (
        ("Can IP54 be used under water?", "No. IP54 describes dust and splash protection, not immersion.", SAMSUNG_F70E),
        ("Is 6,000 mAh a battery life figure?", "No. It is Samsung’s typical capacity, not a number of hours.", SAMSUNG_F70E),
    ),
    "samsung|galaxy f36 5g": (
        ("Does it use the same charging power as the A36?", "No. Samsung lists 25 W for the F36 and 45 W for the A36.", SAMSUNG_F36),
        ("How many updates did Samsung promise?", "Samsung’s India launch announcement lists six generations of Android upgrades and six years of security updates. This is a launch commitment, not six years remaining today.", SAMSUNG_F36),
    ),
    "redmi|note 14 5g": (
        ("How much charging power does Xiaomi list?", "Xiaomi India lists 45 W charging for this India model; actual charging rates vary.", REDMI_NOTE14),
        ("Does IP64 cover submersion?", "No. Xiaomi describes the protection as splash resistance for this model, not an immersion rating.", REDMI_NOTE14),
    ),
    "samsung|galaxy a55 5g": (
        ("Is the 12 GB + 256 GB version documented for India?", "Yes. Samsung India lists a 12 GB + 256 GB Awesome Lilac variant. This does not confirm current seller stock.", SAMSUNG_A55_12),
        ("Is a microSD card the same as internal storage?", "No. It adds removable file storage, not RAM or additional built-in capacity.", SAMSUNG_A55),
    ),
    "oneplus|n6 lite": (
        ("Does RAM Boost give the phone 12 GB of physical RAM?", "No. OnePlus lists 4 GB physical RAM and up to 8 GB virtual RAM from storage.", N6_LITE_FEATURES),
        ("Can it share power with another USB-C device?", "OnePlus lists up to 5 W wired reverse charging with OTG enabled and compatible equipment; performance can vary.", N6_LITE_FEATURES),
    ),
    "nothing|phone 3a": (
        ("Is 4× a separate optical lens?", "No. Nothing lists 2× optical zoom and a separate 4× lossless mode.", NOTHING_SPECS),
        ("Which storage should I choose?", "The reviewed launch configurations have 8 GB RAM. Choose 256 GB if you keep many large videos or apps offline; check current availability separately.", NOTHING),
    ),
    "apple|iphone 17 pro max": (
        ("Can I get 2 TB on the smaller 17 Pro?", "No. Apple lists up to 1 TB on the 17 Pro; 2 TB is an option on the 17 Pro Max.", IPHONE_17_PRO),
        ("Is 8× a separate optical lens?", "No. Apple lists 4× as the dedicated telephoto and 8× as an optical-quality mode from that camera.", IPHONE_17_PRO_MAX),
    ),
    "apple|iphone 17 pro": (
        ("Which storage options does Apple list?", "Apple lists 256 GB, 512 GB and 1 TB for the 17 Pro. Check availability with the seller.", IPHONE_17_PRO),
        ("Does the Pro Max have the longer native zoom?", "No. Apple lists the 100 mm-equivalent 4× Fusion Telephoto for both models.", IPHONE_17_PRO_MAX),
    ),
    "apple|iphone 16 pro": (
        ("Is the 5× telephoto a separate camera?", "Yes. Apple lists a separate 12 MP, 120 mm-equivalent 5× telephoto.", IPHONE_16_PRO),
        ("How much storage can I choose?", "Apple lists 128 GB, 256 GB, 512 GB and 1 TB. Exact current stock depends on the seller.", IPHONE_16_PRO),
    ),
    "apple|iphone 16": (
        ("Which iPhone 16 storage sizes did Apple list?", "Apple’s specifications list 128 GB, 256 GB and 512 GB. Check what the seller currently stocks.", IPHONE_16),
        ("Does the iPhone 16 use USB-C?", "Yes. Apple lists USB-C with USB 2 data transfer, up to 480 Mb/s. The connector shape does not imply USB 3 speeds.", IPHONE_16),
    ),
    "google|pixel 9a": (
        ("Is 2,700 nits its HDR brightness?", "No. Google lists up to 1,800 nits for HDR and up to 2,700 nits peak separately.", PIXEL_9A),
        ("Does the Pixel 9a charge wirelessly?", "Yes. Google lists Qi-certified wireless charging. Do not assume compatibility with the dedicated magnetic charging features on the Pixel 10.", PIXEL_9A),
    ),
    "google|pixel 10a": (
        ("Does the Pixel 10a support wireless charging?", "Yes. Google lists Qi-certified charging for the 10a. Do not assume it has the Pixel 10’s magnetic Pixelsnap charging.", PIXEL_10A),
        ("Does a 45 W adapter mean the phone charges at 45 W?", "No. Google used a USB-C PPS adapter rated 45 W or higher for its roughly 50% in 30 minutes claim. That does not state the phone’s maximum draw.", PIXEL_10A),
    ),
    "google|pixel 10": (
        ("Does the India Pixel 10 support magnetic wireless charging?", "Yes. Google lists Pixelsnap (Qi2-certified) wireless charging up to 15 W with compatible equipment.", PIXEL_10),
        ("Is 30 W the phone’s maximum wired charging draw?", "Google specifies a 30 W or higher USB-C PPS adapter. That adapter requirement does not state the phone’s maximum draw.", PIXEL_10),
    ),
    "oneplus|13r": (
        ("Does the OnePlus 13R record 4K selfie video?", "No. The front camera records up to 1080p at 30 fps; the rear camera supports 4K recording.", ONEPLUS),
        ("Does 512 GB use faster storage than 256 GB?", "No. OnePlus India lists UFS 4.0 for both. Choose 512 GB for capacity, not a different storage standard.", ONEPLUS),
    ),
    "oneplus|13": (
        ("Does the India model support eSIM?", "OnePlus India lists eSIM. Confirm that your carrier and plan support it.", OP13_SPEC),
        ("How fast can it charge?", "OnePlus lists up to 100 W wired and 50 W wireless with compatible charging equipment.", OP13_SPEC),
    ),
    "samsung|galaxy a56 5g": (
        ("What changes from the Galaxy A36?", "The A56 uses Exynos 1580 and a 12 MP ultrawide. The A36 uses Snapdragon 6 Gen 3 and an 8 MP ultrawide. Both list a 5,000 mAh battery and 45 W charging.", GALAXY_A_CAMERAS),
        ("Does it have a 2× optical zoom lens?", "No dedicated telephoto is listed. The rear cameras are a 50 MP main, 12 MP ultrawide and 5 MP macro.", GALAXY_A_CAMERAS),
    ),
    "oppo|find x9 5g": (
        ("What is the difference between 7,025 mAh and 6,840 mAh?", "OPPO lists 7,025 mAh typical and 6,840 mAh rated for India model CPH2797.", FIND_X9_SPEC),
        ("Does it support wireless charging?", "OPPO lists up to 50 W AIRVOOC wireless charging with compatible equipment.", FIND_X9_SPEC),
    ),
    "samsung|galaxy a36 5g": (
        ("How long does the reviewed India 8 GB / 128 GB model get security updates?", "Samsung’s product sheet lists security update validity through 31 March 2031 for this SKU.", SAMSUNG),
        ("How fast does it charge?", "Samsung lists up to 45 W wired charging with compatible equipment.", GALAXY_A_SERIES),
    ),
    "iqoo|neo 10": (
        ("Does the 128 GB variant use UFS 4.1?", "iQOO specifically lists UFS 4.1 for the 256 GB and 512 GB versions. Do not assume it applies to 128 GB.", IQOO),
        ("What does bypass charging do?", "On supported games and settings it can prioritize powering the phone over charging the battery. It does not increase battery charging speed.", IQOO),
    ),
    "oppo|f35 5g": (
        ("Can I choose more than 128 GB of internal storage?", "OPPO India lists 128 GB internal for the 6 GB and 8 GB RAM variants. It lists memory-card support but does not specify a maximum here.", F35_SPEC),
        ("Is there a rear ultrawide?", "No. OPPO lists a 50 MP main and 2 MP monochrome camera on the back.", F35_SPEC),
    ),
    "oppo|f35 pro 5g": (
        ("Does the main camera have OIS?", "Yes. OPPO lists two-axis optical stabilization on the 50 MP main camera, and a separate autofocus 8 MP ultrawide.", F35_PRO_SPEC),
        ("Is the screen always 144 Hz?", "No. OPPO lists up to 144 Hz maximum and 60, 90 and 120 Hz adaptive modes. Actual refresh varies by use.", F35_PRO_SPEC),
    ),
    "lava|virat v1 pro 5g": (
        ("Is the display Full HD+?", "No. The reviewed India LXX527 listing shows 720 × 1600 (HD+) and up to 120 Hz.", VIRAT_PRO_SKU),
        ("Does it have a rear ultrawide?", "The reviewed listing identifies the rear main camera and does not list an ultrawide.", VIRAT_PRO_SKU),
    ),
    "oppo|reno16 5g": (
        ("How fast is wired charging?", "OPPO lists up to 80 W SUPERVOOC with compatible charging equipment; this is peak supported input, not a full-charge time.", RENO16_SPEC),
        ("Does the front camera autofocus?", "Yes. OPPO lists autofocus on the 50 MP front camera.", RENO16_SPEC),
    ),
}

RENO16_NOTE = {
    "fit": "Consider it if you take lots of selfies or portraits and want autofocus up front and a dedicated rear telephoto camera.",
    "tradeoff": "If wireless charging is essential, compare the Find X9 first: OPPO confirms it on the Find X9, while the Reno16 India specification lists wired charging.",
    "source": RENO16_SPEC, "variants_source": RENO16_SPEC,
    "variants": (
        ("8 GB + 128 GB", "Start here if you mostly stream and keep little video offline."),
        ("8 GB + 256 GB", "Twice the storage for photos, video and downloads without changing the RAM."),
        ("12 GB + 256 GB", "More RAM, not more storage. Choose it only if that extra headroom matters to you."),
    ),
    "faq": ("Is the battery 6,700 mAh or 6,490 mAh?", "Both are for India model CPH2865: 6,700 mAh is typical and 6,490 mAh is rated. Neither number is a runtime test.", RENO16_SPEC),
}

REGIONAL_BUYER_NOTES = {
    "oppo|f35 5g": {
        "fit": "Consider it for the 50 MP autofocus selfie camera, 8,000 mAh typical battery and expandable storage.",
        "tradeoff": "Choose the Pro if you need a wider rear camera or more than 128 GB of internal storage.",
        "source": F35_SPEC, "variants_source": F35_SPEC,
        "variants": (("6 GB + 128 GB", "Choose this if the saving matters and 6 GB of RAM suits your use."),
                     ("8 GB + 128 GB", "More RAM with the same internal storage.")),
        "faq": ("Why are both 8,000 mAh and 7,820 mAh listed?", "8,000 mAh is typical; 7,820 mAh is rated for India model CPH2931. These are capacity figures, not runtime tests.", F35_SPEC),
    },
    "oppo|f35 pro 5g": {
        "fit": "Consider the Pro for the optically stabilized 50 MP rear main camera and a dedicated autofocus ultrawide.",
        "tradeoff": "The standard F35 shares the selfie camera, typical battery capacity and 80 W charging. Only the standard model supports a memory card.",
        "source": F35_PRO_SPEC, "variants_source": F35_PRO_SPEC,
        "variants": (("6 GB or 8 GB + 128 GB", "Choose either RAM option if 128 GB is enough."),
                     ("8 GB + 256 GB", "Twice the internal storage for photos, long video clips and large apps.")),
        "faq": ("Does the Pro have a bigger rated battery than the F35?", "No. OPPO lists 7,780 mAh rated on the Pro (India CPH2829) and 7,820 mAh rated on the standard F35. Both list 8,000 mAh typical.", F35_PRO_SPEC),
    },
    "lava|virat v1 pro 5g": {
        "fit": "Consider the reviewed Virat V1 Pro 5G for a 6,000 mAh battery, 120 Hz scrolling and Unisoc T8200.",
        "tradeoff": "The screen is HD+, not Full HD+. If sharper text is a priority, compare display resolutions before buying.",
        "source": VIRAT_PRO_SKU, "variants_source": VIRAT_PRO_SKU, "source_label": "Reviewed India retailer listing",
        "variants": (("Spiti Frost · 6 GB + 128 GB", "The exact India LXX527 listing checked here. Do not confuse it with the standard Virat V1 or assume another configuration is verified."),),
        "faq": ("Is this the same as the Virat V1 5G?", "No. This guide covers the Virat V1 Pro 5G, model LXX527 with 6 GB physical RAM. Virtual RAM is not additional physical RAM.", VIRAT_PRO_SKU),
    },
}


def _comparison(model_key: str) -> str:
    rows = TRUST_COMPARISONS.get(model_key)
    if not rows:
        return ""
    items = []
    for name, route, reason, source in rows:
        label = _source(route, name) if route else escape(name)
        source_label = ("Coupon World source notes" if source.startswith("/") else
                        "Reviewed India retailer listing" if "flipkart.com" in source else "India specification source")
        items.append(f'<li><strong>{label}</strong>: {escape(reason)} {_source(source, source_label)}.</li>')
    return f'<section id="buyer-comparison"><h2>Compare before buying</h2><ul>{"".join(items)}</ul></section>'


def _source(url: str, label: str) -> str:
    return f'<a href="{escape(url)}" rel="noopener noreferrer">{escape(label)}</a>'


def render(note: dict, title: str, retail_links: list[str], spec_sheet: str, photo: str, exact_variants: str = "", model_key: str = "", *, check_date: str = "", guide_intro: str = "", align_samsung: bool = False) -> str:
    """Insert a purchase-first layout before the existing sources and related navigation."""
    from python.samsung_a_series_buyer import MODELS, launch_line, pick_line
    samsung_review = MODELS.get(model_key) if align_samsung else None
    opening = (f'<p><strong>{escape(samsung_review["what"][0])}</strong> {_source(samsung_review["spec"], "Original source")}.</p>'
               + launch_line(samsung_review)) if samsung_review else (
                   f'<p><strong>{escape(note["fit"])}</strong> {escape(note["tradeoff"])} {_source(note["source"], "Original source")}.</p>')
    pick = pick_line(samsung_review) if samsung_review else ""
    if samsung_review:
        # The full sourced configuration list follows; do not reprint the same
        # model/RAM pairs as three more cards.
        short_variants = f'<p>India RAM + storage: {escape(samsung_review["variants"])}.</p>' if not exact_variants else ""
    else:
        short_variants = ""
    cards = "".join(
        f'<div class="mobile-fact-card"><h3>{escape(label)}</h3><p>{escape(detail)}</p></div>'
        for label, detail in note["variants"]
    )
    scoped = model_key in TRUST_COMPARISONS
    comparison = _comparison(model_key)
    comparison_link = ' · <a href="#buyer-comparison">Compare alternatives</a>' if scoped else ""
    neutral_retail = not scoped or model_key == "oppo|find x9 5g"
    link_label = ("Open retailer searches" if neutral_retail else "Check retailer listings") if retail_links else "Before you buy"
    retailer_link = f'<a href="#buyer-retailers">{link_label}</a>'
    variant_source_label = note.get("source_label", "India manufacturer source")
    retailer_heading = ("Retailer search links" if neutral_retail else "Check today’s price and stock") if retail_links else "Before you buy"
    if model_key == "oppo|find x9 5g":
        retailer_note = "This page shows no prices or stock claims. Retailer searches may list other models; match the exact RAM and storage configuration before deciding."
    elif model_key == "motorola|edge 60 fusion":
        retailer_note = "No verified current price is shown here. Compare the current street price—not only the launch MRP—with newer Edge-series models, and match the exact 8 GB + 256 GB or 12 GB + 256 GB listing before buying."
    elif scoped:
        retailer_note = "Match the exact RAM and storage and confirm current price, stock and seller warranty at the store."
    else:
        retailer_note = "No verified current price is shown here. Match the RAM and storage on the retailer’s page."
    if samsung_review:
        retailer_heading = "Check retailer listings" if retail_links else "Before you buy"
    retailers = f'<p class="mobile-fact-links">{" · ".join(retail_links)}</p>' if retail_links else ""
    faq_html = "".join(f'<details><summary>{escape(q)}</summary><p>{escape(a)} {_source(u, "Original source")}.</p></details>'
                       for q, a, u in (note["faq"], *EXTRA_FAQS.get(model_key, ())))
    return f'''{check_date}{photo if samsung_review else ''}<section class="cw-decision-lens" aria-labelledby="buyer-verdict"><div class="mobile-fact-note">
<h2 id="buyer-verdict">Who should buy the {escape(title)}?</h2>
{opening}
<p><a href="#buyer-variants">Choose a variant</a> · {retailer_link}{comparison_link} · <a href="#specifications">See full specs</a></p>
</div></section>
{comparison}{"" if samsung_review else photo}
<section id="buyer-variants"><h2>Choose an India variant</h2>{pick}{short_variants}{f'<div class="mobile-fact-grid">{cards}</div>' if not samsung_review else ""}
<p class="mobile-fact-small">{_source(note["variants_source"], variant_source_label)}.</p>{exact_variants}</section>
<section id="buyer-retailers"><h2>{retailer_heading}</h2>
<p>{retailer_note}</p>
{retailers}</section>
<section id="specifications"><h2>Specifications and original sources</h2>{guide_intro}{spec_sheet}</section>
<section><h2>Buyer FAQ</h2>{faq_html}</section>'''
