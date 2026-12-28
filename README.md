<div dir="rtl">

<p align="center">
  <img src="images/banner.png" alt="صَقْل 3D: أي تصميم ثلاثي الأبعاد تفاعلي بالكود وحده" width="100%">
</p>

# 🧊 صَقْل 3D (`saql-3d`): أي تصميم ثلاثي الأبعاد… بالكود وحده

**صَقْل 3D** سكيل (Skill) لوكلاء البرمجة يبني أي تصميم ثلاثي الأبعاد تفاعلي بالكود فقط: يكتب الوكيل المجسّم بلغة <bdi>C++17</bdi>، ويعرضه المتصفح حيًّا بتقنية <bdi>WebGL 2</bdi>، وتُصيَّر كل الصور الثابتة (PNG) بمصيّر <bdi>C++</bdi> محلي. **لا مولّد صور في أي مرحلة**، ولا صور جاهزة مستوردة.

> **🍴 عن هذا المستودع:** هذا Fork من [Pythonation/saql-3d-stores](https://github.com/Pythonation/saql-3d-stores) (من Python Arabic)، وقد عُمِّمت فيه سكيل «صَقْل» من بناء المتاجر ثلاثية الأبعاد فقط إلى **بناء أي تصميم 3D**. القاعدة الأساسية لم تتغيّر: كل مجسّم وكل صورة يخرجان من الكود.

## 📑 المحتويات

1. [ماذا يمكنك أن تبني؟](#build)
2. [كيف تعمل؟](#how)
3. [البدء مع وكيل برمجة](#agents)
4. [تجربة المثال الصغير محليًا](#example)
5. [المتطلبات](#requirements)
6. [محتوى المستودع](#files)
7. [ملاحظات](#notes)
8. [المصدر والترخيص](#license)

<a name="build"></a>
## 🎨 ماذا يمكنك أن تبني؟

السكيل لا تفترض نوعًا معيّنًا من المشاريع، بل تكيّف المشهد والواجهة حسب الطلب:

- **مجسّمات ومنحوتات مستقلة:** قطعة فنية أو مجسّم للعرض يمكن تدويره وتكبيره.
- **نماذج معمارية وتصميم داخلي:** مبانٍ وغرف ومساحات يمكن استكشافها من زوايا مختلفة.
- **قطع ميكانيكية وصناعية:** أجزاء وتجميعات يمكن تفكيكها أو إظهار آلية عملها.
- **تجميعات متحركة أو مفصلية:** أجزاء تتحرك أو تدور أو تنفتح حول محاور محددة.
- **Configurators تفاعلية:** تبديل الألوان والخامات والخيارات مع تحديث المشهد والصور معًا.
- **نماذج تعليمية ونماذج بيانات:** شرح مفهوم أو بنية بشكل ثلاثي الأبعاد تفاعلي.
- **مشاهد 3D للمواقع:** عنصر Hero أو مشهد مضمّن (embed) داخل صفحة ويب.
- **متاجر:** فقط إذا طلبت متجرًا صراحةً، وعندها تُضاف ميزات التجارة مثل الكتالوج والسلة.

<p align="center"><img src="images/showcase.png" alt="أمثلة لتصاميم ثلاثية الأبعاد مبنية بصَقْل: النظام الشمسي، جناح معماري، أباجورة، تروس متشابكة، جيروسكوب" width="100%"></p>

<a name="how"></a>
## ⚙️ كيف تعمل؟

<p align="center"><img src="images/how_it_works.png" alt="كيف يُبنى التصميم: من طلبك إلى C++ ثم البناء والتصيير ثم التفاعل الحي" width="100%"></p>

1. **وصف المشهد في <bdi>C++17</bdi>:** يكتب الوكيل الملف `scene.cpp` ويعرّف فيه `void buildScene(saql::Scene& s)`، ويبني كل سطح بدالة `s.patch(...)` التي تحدد الشكل والخامة واللون ومحور الحركة. ملفات `product.cpp` القديمة التي تعرّف `void product(saql::Scene& s)` ما زالت تعمل كما هي، ومنها مثال الأباجورة في [`example/`](example/).
2. **تحديد اللقطات:** الملف `views.json` يحدد الصور الثابتة المطلوبة (المقاس، وزاوية الكاميرا، والمسافة، وألوان الأجزاء).
3. **البناء والتصيير:** الأمر `python3 build.py` يترجم الكود ويشغّله ويتحقق من الشبكة (mesh)، ثم يكتب `generated/scene.js` و`generated/build.json`، ويصيّر صور PNG بمصيّر <bdi>C++</bdi> في `engine/render.cpp`.
4. **العرض الحي:** الملف `engine/viewer.js` يعرض المجسّم نفسه في المتصفح بـ WebGL 2، ويوفّر `view.attachControls()` للتحكم بالسحب والتكبير ولوحة المفاتيح. وإذا لم يدعم المتصفح WebGL 2 تظهر صورة مصيّرة من المشهد نفسه.
5. **التحقق:** `audit.py` يتأكد أن كل صورة في المشروع خرجت من البناء، و`verify.py` يفتح الصفحة بعرضي الحاسوب والجوال ويفحص عمل WebGL 2 والتحكم والتفاعل.

مثال مبسّط لملف `scene.cpp`:

```cpp
#include "saql.hpp"
using saql::V;

void buildScene(saql::Scene& s) {
  // عمود أسطواني: المعرّف، دقة الشبكة، اللون، الخشونة، اللمعان المعدني، ...
  s.patch("column", 48, 8, 0xB8B0A2, .65, 0,
          V{0,0,0}, V{0,0,0}, V{0,1,0}, 0,
          [](double u, double v) {
            double a = u * saql::tau, r = .4;
            return V{r * cos(a), .5 - v, -r * sin(a)};
          });
}
```

وللتفاصيل الكاملة راجع دليل المحرّك [`skill/references/engine-guide.md`](skill/references/engine-guide.md)، ولتحسين الشكل البصري راجع [`skill/references/studio-polish.md`](skill/references/studio-polish.md).

<a name="agents"></a>
## 🚀 البدء مع وكيل برمجة

تعمل السكيل مع وكلاء البرمجة مثل **Cursor** و**Codex** و**Claude Code** و**OpenCode** و**Gemini**، بإحدى طريقتين:

**الطريقة الأولى: إرفاق الحزمة**

1. حمّل الملف [`SAQL-CPP-ONLY-NO-IMAGEGEN.zip`](SAQL-CPP-ONLY-NO-IMAGEGEN.zip) من هذا المستودع.
2. افتح مشروعًا جديدًا في وكيلك، وأرفق الحزمة.
3. اكتب التصميم الذي تريده، مثل: «ابنِ نموذجًا ثلاثي الأبعاد تفاعليًا لنظام شمسي يمكن تدويره وتكبيره».

**الطريقة الثانية: نسخ مجلد السكيل**

انسخ محتوى المجلد [`skill/`](skill/) إلى جذر مشروعك:

```bash
git clone https://github.com/mohamedhusseinios/saql-3d.git
cp -r saql-3d/skill/. my-3d-project/
```

ستجد في المجلد `AGENTS.md` (لـ Codex وOpenCode) و`CLAUDE.md` (لـ Claude Code) و`GEMINI.md`، وكلها تشير إلى `SKILL.md`. وفيه أيضًا نسخة جاهزة من السكيل في `.agents/skills/saql` و`.claude/skills/saql`.

<p align="center"><img src="images/agents.png" alt="إرفاق حزمة السكيل في وكيل البرمجة وطلب نموذج ثلاثي الأبعاد للنظام الشمسي" width="100%"></p>

<a name="example"></a>
## 🧪 تجربة المثال الصغير محليًا

<p align="center"><img src="images/example_lamp.png" alt="مثال الأباجورة: مشهد حي بـ WebGL 2 وصور PNG مصيّرة بـ C++" width="100%"></p>

في المجلد [`example/`](example/) أباجورة من ثلاثة أسطح (غطاء وعمود وقاعدة) مكتوبة بالصيغة القديمة `product.cpp`، وصفحة فيها عارض حيّ: اسحب للتدوير، واختر لون الغطاء، ثم افتحها. اجمع ملفات السكيل والمثال في مجلد واحد، ثم ابنِ وشغّل:

```bash
git clone https://github.com/mohamedhusseinios/saql-3d.git
cd saql-3d
mkdir lamp
cp -r skill/. lamp/
cp example/* lamp/
cd lamp
python3 build.py
python3 audit.py
python3 -m http.server 8000
```

ثم افتح `http://localhost:8000` في المتصفح. على ويندوز انسخ محتوى `skill` ثم ملفات `example` إلى مجلد جديد بالطريقة التي تفضّلها، وشغّل أوامر البناء والخادم.

<a name="requirements"></a>
## 🧰 المتطلبات

- **Python 3**.
- **مترجم <bdi>C++17</bdi>** مثل g++ أو clang++ أو MSVC، على جهاز little-endian. لتحديد مسار المترجم استخدم المتغير `CXX`.
- **متصفح يدعم WebGL 2** للعرض الحي. إن لم يتوفر، تبقى الصورة المصيّرة مكانه.
- **Playwright** مطلوب فقط للفحص الآلي في `verify.py`.

لا يحتاج المحرّك إلى مكتبات خارجية أخرى.

<a name="files"></a>
## 📁 محتوى المستودع

```text
saql-3d/
├── README.md
├── LICENSE
├── SAQL-CPP-ONLY-NO-IMAGEGEN.zip   حزمة السكيل (مطابقة لمحتوى skill/)
├── skill/                          السكيل مفتوحة للقراءة
│   ├── SKILL.md                    تعليمات السكيل
│   ├── README.md                   دليل ربط التصميم بالمحرّك والفحوصات
│   ├── AGENTS.md                   تعليمات Codex وOpenCode
│   ├── CLAUDE.md                   تعليمات Claude Code
│   ├── GEMINI.md                   تعليمات Gemini
│   ├── build.py                    البناء وتصيير الصور
│   ├── native.py                   تغليف ناتج المصيّر كصور PNG
│   ├── audit.py                    فحص الأصول ومطابقتها للبناء
│   ├── verify.py                   فحص الصفحة والتفاعل على الحاسوب والجوال
│   ├── engine/
│   │   ├── saql.hpp                واجهة بناء المشهد
│   │   ├── render.cpp              مصيّر C++ للصور الثابتة
│   │   └── viewer.js               العارض الحي بـ WebGL 2
│   ├── references/
│   │   ├── engine-guide.md         دليل المحرّك الكامل
│   │   └── studio-polish.md        إرشادات تحسين الشكل البصري
│   ├── agents/openai.yaml
│   ├── .agents/skills/saql/        نسخة السكيل لـ Codex
│   └── .claude/skills/saql/        نسخة السكيل لـ Claude Code
├── example/                        مثال الأباجورة (بالصيغة القديمة product.cpp)
│   ├── product.cpp
│   ├── views.json
│   └── index.html
└── images/                         صور توضيحية
```

<a name="notes"></a>
## ⚠️ ملاحظات

- راجع الكود الذي يكتبه الوكيل قبل تشغيله على جهازك، لأن `build.py` يترجم ملف المشهد ويشغّله.
- قد يستهلك بناء تصميم كامل عددًا كبيرًا من التوكنز لدى وكيل البرمجة.
- الفحوصات الآلية تتأكد من سلامة البناء ومصادر الصور وعمل التفاعل، لكنها لا تثبت جودة التصميم.

<a name="license"></a>
## 📄 المصدر والترخيص

- هذا المستودع مبني على المشروع الأصلي [Pythonation/saql-3d-stores](https://github.com/Pythonation/saql-3d-stores) من **Python Arabic**، مع الشكر لمؤلفيه.
- الملفات بترخيص **MIT** (انظر [`LICENSE`](LICENSE)). حقوق النشر الأصلية: Copyright (c) 2026 Pythonation (Python Arabic Community).

</div>
