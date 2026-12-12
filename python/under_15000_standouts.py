"""Source-linked shopping takeaways, not exclusive features or measured rankings."""
from html import escape

# Takeaways are editorial use cases, not performance-test or exclusivity claims.
# Audit rows resolve their relevant existing field-level evidence separately.
AUDIT_USE = {
    "iqoo-z10x-5g": ("6,500 mAh typical + 44 W wired", "For buyers who want a large battery and quicker top-ups.",
                    "The audited 6/128 OEM listing was above ₹15,000.", "battery_and_charging"),
    "poco-m7-5g": ("6.88-inch, up-to-120 Hz screen", "For reading, scrolling and a larger touch area.",
                   "The display is HD+, not FHD+, and the audit is for the unlocked India 5G edition.", "display"),
    "poco-m7-pro-5g": ("50 MP main camera with OIS", "Optical stabilization helps address hand shake in stills and video.",
                       "OIS is not a low-light quality score. India NFC was not verified.", "rear_camera_description"),
    "cmf-phone-1": ("Interchangeable back panels", "For buyers who want to change the phone’s look later.",
                    "A swappable back does not mean a user-replaceable battery.", "build_and_sensors"),
    "samsung-galaxy-m35-5g": ("6,000 mAh + 120 Hz Super AMOLED", "For buyers who want both a large rated battery and AMOLED.",
                            "These are specifications, not runtime or outdoor-visibility results.", "display"),
    "iqoo-z9x-5g": ("6,000 mAh + 44 W wired", "For longer intervals between top-ups and a higher listed charging rate.",
                   "Retail price and stock must be checked for the exact RAM and colour.", "battery_and_charging"),
    "lava-virat-v1-5g": ("6,000 mAh + 120 Hz display", "For everyday 5G use with a high rated capacity.",
                         "It is an HD+ panel; the V1 4G and V1 Pro are different models.", "display"),
    "redmi-15c-5g": ("6.9-inch screen with 6,000 mAh", "For larger controls and easy reading without choosing on chipset alone.",
                    "The display is HD+; these are the India 5G specs, not 4G.", "display"),
    "redmi-15-5g": ("7,000 mAh + 18 W wired reverse charging", "For buyers who may top up a small compatible accessory from the phone.",
                   "18 W is the output to another device, not the phone’s own charge rating.", "battery_and_charging"),
    "samsung-galaxy-m36-5g": ("Six Android generations at launch", "For buyers who plan to keep the phone beyond their next upgrade cycle.",
                            "Support runs from launch, not from the day you buy it.", "os_and_updates"),
    "tecno-pova-curve-5g": ("144 Hz curved AMOLED", "For buyers who specifically want a curved, high-refresh AMOLED panel.",
                          "The exact pixel count and protective glass should be confirmed for the India SKU.", "display"),
    "samsung-galaxy-a16-5g": ("Six OS upgrades on a 90 Hz AMOLED model", "For buyers who put software longevity ahead of a 120 Hz refresh rate.",
                            "The announced support starts at launch; the audited retailer listing was out of stock.", "os_and_updates"),
    "moto-g45-5g": ("Stereo speakers + wired headphone jack", "For switching between speaker audio and wired headphones.",
                    "The IPS screen is HD+; listed stereo is not measured sound quality.", "connectivity"),
    "infinix-note-40x-5g": ("256 GB across two documented India RAM tiers", "For saving more offline media without buying the higher RAM trim just for storage.",
                            "8 GB and 12 GB are different SKUs; stock and price are not interchangeable.", "memory"),
    "infinix-note-40-5g": ("Up to 15 W wireless charging", "For desk charging with compatible equipment.",
                           "Do not assume the same wireless charging on the Note 40X.", "battery_and_charging"),
    "realme-p1-5g": ("120 Hz AMOLED + 45 W wired", "For buyers who value both display type and wired charging.",
                     "The finding is for the P1 5G, not P1 Speed or Pro.", "display"),
    "poco-x6-neo-5g": ("175 g launch weight + 120 Hz AMOLED", "For buyers prioritising a lighter phone with AMOLED.",
                       "The audit found the listed SKU unavailable; weight is not a durability rating.", "display"),
    "moto-g34-5g": ("Snapdragon 695 5G with stereo audio", "For everyday 5G use and buyers who value stereo speakers.",
                     "Check the physical RAM tier; the screen is HD+.", "chipset"),
}

# Ten original guide entries. The five expanded reviews keep their longer
# documented highlight/trade-off copy; this adds a consistent shortlist badge.
GUIDE_USE = {
    "boltt-ace-5g": ("6.79-inch, 120 Hz screen", "For buyers who want larger controls and smoother supported scrolling.",
                    "This is an HD+ screen, per India launch reporting."),
    "oppo-a6x-5g": ("6,500 mAh typical + 45 W SUPERVOOC", "For buyers who want a large battery and wired top-ups.",
                   "It is an HD+ LCD; rated charging depends on compatible equipment."),
    "realme-14x-5g": ("IP69 rating listed by realme", "For buyers who want a stated ingress-resistance rating.",
                     "Controlled test ratings do not mean waterproof or that liquid damage is covered."),
    "infinix-note-50x-5g": ("Dimensity 7300 Ultimate + 45 W", "For buyers weighing the chipset and charging spec together.",
                            "India gets 5,500 mAh and 128 GB; the earlier 5,200 mAh / 256 GB figures were regional."),
    "iqoo-z10-lite-5g": ("6,000 mAh with India 5G bands published", "For buyers comparing carrier bands and rated battery capacity.",
                        "The manufacturer lists 15 W charging. Confirm the exact memory configuration."),
    "mivi-one-5g": ("Android 16 with 128 GB storage listed", "For buyers who want the brand’s clean Android setup.",
                    "Confirm the RAM tier and software support terms on the selected SKU."),
    "moto-g37-power": ("7,000 mAh typical / 6,790 mAh rated", "For buyers who put capacity ahead of minimum weight.",
                      "Capacity does not guarantee runtime; Motorola lists 30 W charging and an HD+ screen."),
    "ai-plus-nova-2-5g": ("6,000 mAh + IP64 on Nova 2 5G", "For buyers who value a large listed battery and a stated splash-resistance rating.",
                        "IP64 is not submersion protection; verify charger and storage for the SKU."),
    "redmi-a7-pro-5g": ("6.9-inch display + 6,300 mAh", "For larger text and controls with a big rated battery.",
                       "The panel is HD+ and the listed adapter is 15 W."),
    "lava-virat-v1-pro-5g": ("Unisoc T8200 on the Pro 5G", "For comparing the exact Pro 5G, not two other similarly named Virat V1 editions.",
                           "This is a reported chipset; a model-specific OEM sheet and exact retail SKU are unconfirmed."),
    "infinix-smart-20-4g": ("120 Hz display in a 7.7 mm body", "For lighter-feeling everyday browsing on 4G.", ""),
    "lava-bold-n2-5g": ("6,000 mAh + 120 Hz with 5G", "For 5G on a rated 6,000 mAh battery.", ""),
    "lava-shark-2-5g": ("6,000 mAh and 120 Hz, as reported", "For everyday viewing and rated battery capacity.", ""),
    "karbonn-rebel-4g": ("7,000 mAh + headphone jack", "For wired listening and buyers prioritising rated battery capacity over 5G.", ""),
    "poco-c85-5g": ("33 W wired + 10 W wired reverse", "For topping up a small compatible accessory from the phone.", ""),
}

GUIDE_FEATURE_SOURCES = {
    "boltt-ace-5g": "https://www.indiatoday.in/technology/news/story/boltt-launches-ace-5g-evo-phones-with-6000mah-battery-and-120hz-display-details-2979483-2026-08-25",
    "ai-plus-nova-2-5g": "https://aiplusstore.com/products/ai-nova-2-5g",
}

STYLE = '''<style id="budget-editorial-style">
.u15 .grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr))}
.budget-standout{margin:1rem 0;padding:.8rem 1rem;border-left:.28rem solid #14736e;border-radius:.45rem;background:#eef8f5;color:#17353c}
.budget-standout p{margin:.32rem 0}
.budget-standout strong{color:#102d47}
.budget-standout a{display:inline-block;margin-top:.2rem}
body[data-cw-theme] .review-hero h1{color:#fff}
</style>'''


def standout(short, fit, caveat="", source_html=""):
    note = f'<p><strong>Check:</strong> {escape(caveat)}</p>' if caveat else ""
    return (f'<aside class="budget-standout" aria-label="Standout feature">'
            f'<p><strong>Standout:</strong> {escape(short)}</p>'
            f'<p><strong>Useful for:</strong> {escape(fit)}</p>{note}{source_html}</aside>')
