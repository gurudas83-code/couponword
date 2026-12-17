"""Buyer improvements for the remaining existing budget audit phone routes."""
from python.phone_final_budget_next import wrap, faq, move_controls
from python.phone_final_g45 import sourced

NOTE="https://infinixmobiles.in/pages/note-40-5g-specs"
NEO="https://www.flipkart.com/poco-x6-neo-5g-horizon-blue-128-gb/p/itm89dd4e9b5f3b2"


def note40(s):
    return wrap(s,price_id="india-price-availability",identity="India model X6852 · 5G",source=NOTE,
        verdict="Choose this model if you want wireless charging and a stabilized main camera alongside a Full HD+ AMOLED display. It is not the Note 40X.",
        facts=[("Display","6.78-inch Full HD+ AMOLED, up to 120 Hz"),("Battery","5,000 mAh typical"),("Cameras","108 MP main with OIS · 32 MP front"),("Processor","MediaTek Dimensity 7020"),("Protection","IP53: limited dust and spray protection")],
        buy=("You want to use a compatible pad without plugging in. The India unit supports 15 W wireless and 33 W wired charging.", "You want optical stabilization on the main camera and a 256 GB India configuration."),
        skip=("You need a charger/pad bundle but the exact listing does not include a wireless pad.", "You are buying for water immersion; IP53 is not that kind of protection."),
        store_searches=(), variants_edit=lambda p:move_controls(p,r'<div class="u15-actions">.*?</div>'), extra_faq=faq("Does the checked Flipkart pack list a wireless pad?",
            sourced("Exact Flipkart pack","https://www.flipkart.com/infinix-note-40-5g/p/itm72c4c7b7d8834")+
            " lists a wired adapter and a magnetic TPU case. Adapter wattage is not listed, and a wireless charging pad is not listed either."))


def x6neo(s):
    return wrap(s,price_id="india-price-availability",identity="India 5G · reviewed Horizon Blue 8/128 GB · 2312FRAFDI",source=NEO,
        verdict="Consider it if you want a sharp AMOLED display; compare the exact stored model and checkout cost rather than assuming the X6 or X6 Pro specs apply.",
        facts=[("Display","6.67-inch Full HD+ AMOLED, 120 Hz"),("Battery","5,000 mAh"),("Camera","108 MP main · 2 MP depth"),("Processor","MediaTek Dimensity 6080")],
        buy=("You watch videos or read small text and want a 120 Hz Full HD+ AMOLED panel.", "You want a 175 g handset with the reviewed India pack’s 33 W charger and protective case."),
        skip=("You need true optical zoom. The 3× framing uses the main camera sensor.", "You are looking for the processor and display of the X6 or X6 Pro; the Neo is a separate model."),
        store_searches=(("Amazon","https://www.amazon.in/s?k=POCO+X6+Neo+5G+2312FRAFDI"),), extra_faq=faq("Can I use a memory card and two SIMs together?",
            "No on the reviewed Horizon Blue pack. The "+sourced("exact India listing",NEO)+
            " gives a hybrid slot, so a microSD card takes the second SIM position."))


TRANSFORMS = {"infinix-note-40-5g":note40,"poco-x6-neo-5g":x6neo}
