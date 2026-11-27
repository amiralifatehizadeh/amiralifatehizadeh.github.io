# قرارداد فرادادهٔ آثار — نسخهٔ 1.0

هر اثر یک پوشهٔ مستقل (Hugo leaf bundle) دارد. نام پوشه شناسهٔ ثابت انگلیسی و بدون فاصله است. فایل `index.en.md` برای صفحهٔ انگلیسی، `index.fa.md` برای صفحهٔ فارسی است. اگر معرفی ترجمه نشده، فایل دوم ایجاد نکنید. در کتابخانه، صفحهٔ زبان دیگر در صورت نبود ترجمه نیز در نمایه قرار می‌گیرد. شناسهٔ مشترک فقط برای ترجمهٔ واقعی همان معرفی است؛ زبان رابط و زبان اثر مستقل هستند.

مسیرهای کتابخانه: `content/library/<work_type>/<id>/index.en.md` یا `index.fa.md`. انواع: `mathematical-notes`, `teaching-materials`, `translations`, `expository-articles`, `history-of-mathematics`.

مسیر پژوهش: `content/research/<id>/index.en.md` یا `index.fa.md`. انواع: `research-paper`, `preprint`, `research-project`, `thesis`, `presentation`. آرشیو پژوهش فعلاً در هر رابط فقط معرفی‌های همان زبان را نشان می‌دهد؛ برای فهرست هر دو رابط معرفی‌های تأییدشدهٔ هر دو زبان وارد شوند.

| کلید | نوع و معنی |
|---|---|
| id | رشتهٔ یکتا مطابق نام پوشه، حروف کوچک لاتین/عدد/خط تیره |
| title | عنوان واقعی |
| description | توصیف کوتاه SEO |
| abstract | چکیده یا معرفی واقعی |
| authors | آرایهٔ نام مؤلفان واقعی، غیرخالی |
| translators | آرایهٔ مترجمان، برای ترجمه اجباری |
| work_type | یکی از انواع فوق، مستقل از وضعیت |
| subjects | آرایهٔ موضوعات، غیرخالی؛ ترجیحاً واژگان یکدست و در صورت نیاز معادل هر زبان |
| work_language | `en`, `fa`, `mul` (چندزبانه)، `other` |
| level | `introductory`, `undergraduate`, `graduate`, `research`, `general` |
| date | تاریخ واقعی ISO، YYYY-MM-DD میلادی، بدون تاریخ ساختگی |
| version | نسخهٔ واقعی، رشته |
| publication_status | `published`, `preprint`, `working-paper`, `notes`, `in-progress`, `completed`؛ وضعیت حقوق نشر از این فیلد استنباط نمی‌شود |
| references | آرایهٔ منابع واقعی (اختیاری در صورت نبود منبع) |
| citation | شیوهٔ استناد واقعی (اختیاری) |
| pdf | نام فایل PDF محلی در همان پوشه؛ اگر فایل مجاز و واقعی نیست، کل کلید حذف شود |
| draft | `true` پیش‌نویس، `false` فقط بعد از تأیید مالک و حقوق نشر |
| translationKey | مساوی id، در دو معرفی واقعی یکسان |
| math | سازگاری با نسخه‌های قدیمی؛ نمایش ریاضی هنگام ساخت Hugo خودکار است |

فراداده در ابتدای Markdown با JSON نوشته می‌شود، نه YAML؛ رشته‌ها در گیومهٔ انگلیسی، ویرگول بین فیلدها. `tests/validate_content.py` قبل از build فراداده را کنترل می‌کند. الگوی غیرقابل انتشار در `docs/WORK_TEMPLATE.txt` است. فقط فایل‌های واقعی مورد تأیید را به content اضافه کنید. فایل PDF در کنار Markdown قرار بگیرد؛ پسوند و سرآیند PDF کنترل می‌شوند، نه اعتبار علمی یا حقوق نشر. در ترجمه‌ها مشخصات اثر اصلی و مجوز را نیز در متن بنویسید.

فرمول در متن: `\(a^2+b^2=c^2\)`؛ فرمول بلوکی `\[ ... \]` یا `$$ ... $$`؛ برای چندخطی `\begin{aligned} ... \\ ... \end{aligned}` داخل یک بلوک. `math: true` اختیاری و برای سازگاری است. فرمول‌ها هنگام ساخت Hugo به MathML تبدیل می‌شوند؛ دستور نامعتبر یا پشتیبانی‌نشده باید ساخت را متوقف کند. علامت دلار تکی برای فرمول فعال نیست. محتوای HTML خام در Markdown غیرفعال است. PDF و تصاویر خصوصی را حتی در پوشهٔ پیش‌نویس مخزن عمومی قرار ندهید؛ پیش‌نویس از Hugo build حذف می‌شود ولی کد مخزن عمومی همچنان خواندنی است.

برای به‌روزرسانی، رزومهٔ کامل در `content/cv/_index.en.md` و `_index.fa.md` افزوده می‌شود؛ PDF واقعی در `static/files/cv.pdf` قرار بگیرد و فقط پس از تأیید مالک پیوند Markdown متناظر اضافه شود. نام فایل و URL پایدار بمانند. پروفایل‌های علمی فقط در About و بعد از تأیید پیوند واقعی افزوده شوند.


Research records with an unknown exact date may omit `date` and use integer `publication_year`; year only is displayed. Use `work_language: "unknown"` only when the original language is not established. Library date rules unchanged.
