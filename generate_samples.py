"""Generate sample Arabic document images for testing."""

from PIL import Image, ImageDraw, ImageFont
import os

SAMPLES_DIR = "samples"
os.makedirs(SAMPLES_DIR, exist_ok=True)


def create_document(filename, lines, width=800, height=600, bg="#FFFFFF"):
    """Create a simple document image with Arabic/English text."""
    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 22)
        font_small = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
        font_small = font

    y = 30
    for line in lines:
        draw.text((40, y), line, fill="#222222", font=font)
        y += 40

    img.save(os.path.join(SAMPLES_DIR, filename))
    print(f"Created {filename}")


# --- Invoice ---
create_document("invoice_ar.png", [
    "فاتورة ضريبية - Tax Invoice",
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    "شركة النور للتجارة",
    "Al Noor Trading Company",
    "",
    "رقم الفاتورة: INV-2026-0042",
    "التاريخ: 2026/04/15",
    "",
    "العميل: محمد أحمد الشمري",
    "الهاتف: +966 55 123 4567",
    "العنوان: شارع الملك فهد، الرياض",
    "",
    "المنتج: خدمات استشارية - 5,000 ريال",
    "ضريبة القيمة المضافة (15%): 750 ريال",
    "الإجمالي: 5,750 ريال سعودي",
], height=700)

# --- ID Card ---
create_document("id_card_ar.png", [
    "بطاقة الهوية الوطنية",
    "National Identity Card",
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    "",
    "الاسم: عبدالله سعد العتيبي",
    "Name: Abdullah Saad Al-Otaibi",
    "",
    "رقم الهوية: 1088765432",
    "تاريخ الميلاد: 1990/03/15",
    "الجنسية: سعودي",
    "",
    "العنوان: حي العليا، الرياض",
    "المنطقة: منطقة الرياض",
], height=600)

# --- Contract ---
create_document("contract_ar.png", [
    "عقد إيجار سكني",
    "Residential Lease Agreement",
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    "",
    "المؤجر: شركة دار الإعمار العقارية",
    "المستأجر: فاطمة خالد المنصور",
    "",
    "العقار: شقة رقم 305، برج الياسمين",
    "العنوان: شارع التحلية، جدة",
    "",
    "مدة العقد: 12 شهر",
    "تاريخ البداية: 2026/01/01",
    "تاريخ النهاية: 2026/12/31",
    "",
    "الإيجار الشهري: 4,500 ريال",
    "الإيجار السنوي: 54,000 ريال",
    "هاتف المؤجر: +966 12 654 3210",
], height=750)

print("\nAll sample documents created in samples/ folder!")
