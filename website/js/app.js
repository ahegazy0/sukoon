const TRANSLATIONS = {
  en: {
    brand_name: "Sukoon",
    nav_home: "Home",
    nav_samples: "Samples & Results",
    nav_about: "About",
    nav_star: "GitHub ★",
    nav_download: "Download",
    lang_btn: "مصري",
    hero_eyebrow: "100% Free & Offline Desktop App",
    hero_title: "Clean noisy audio and video in seconds.",
    hero_lead: "Sukoon removes fan hum, traffic, and background noise from lectures, podcasts, and videos right on your computer - no internet, no accounts, and no GPU needed.",
    hero_dl_win: "Download for Windows",
    hero_dl_all: "All Platforms",
    hero_star: "Star on GitHub",
    arrow_dl_hint: "Free installer · No setup hassle",
    stat_downloads: "Downloads:",
    stat_stars: "GitHub Stars:",
    hero_meta: "v1.0.0 · CPU-only · Windows, Linux & macOS (source)",
    slot_hero_tag: "App Screenshot Placeholder",
    slot_hero_hint: "Drop your main app screenshot at website/assets/images/home-dark.png",
    dl_title: "Download Sukoon",
    dl_sub: "Pick your operating system. Everything needed to run is bundled inside - no Python or FFmpeg install required.",
    win_title: "Windows x64",
    win_badge: "Installer (.exe)",
    win_desc: "Ready-to-use Windows installer with Start Menu shortcut and uninstaller.",
    win_btn: "Download Sukoon-Setup.exe",
    win_step1: "Download and run Sukoon-Setup-1.0.0-x64.exe",
    win_step2: "Follow the quick installer wizard (no admin required)",
    win_step3: "Open Sukoon and drop your audio or video files",
    linux_title: "Linux x64",
    linux_badge: "AppImage / .tar.gz",
    linux_desc: "Single-file AppImage or portable .tar.gz with bundled DeepFilterNet and static FFmpeg.",
    linux_appimage_btn: "Download AppImage",
    linux_btn: "Download .tar.gz",
    linux_step1: "Download the AppImage (or extract the .tar.gz)",
    linux_step2: "Allow executing as a program and double-click or run in terminal",
    mac_title: "macOS",
    mac_badge: "Build from Source",
    mac_desc: "Apple Silicon (arm64) and Intel builds can be packaged directly from the macOS guide.",
    mac_btn: "View macOS Build Guide",
    mac_step1: "Follow docs/MACOS_BUILD.md on your Mac",
    mac_step2: "Bundle lib/mac-arm64 or lib/mac-x64 binaries",
    how_title: "How It Works",
    how_sub: "Simple workflow by default, with optional settings when you need more control.",
    how_1_title: "1. Drop Your Files",
    how_1_desc: "Add audio or video files (MP3, WAV, MP4, MKV, MOV) into the queue and reorder them anytime.",
    how_2_title: "2. Choose Strength",
    how_2_desc: "Pick Gentle, Balanced, or Strong (or fine-tune 0-100 dB) and click Start Processing.",
    how_3_title: "3. Compare & Save",
    how_3_desc: "Listen to Original vs. Cleaned side by side, then open your cleaned file immediately.",
    feat_title: "Built for Real Everyday Use",
    feat_sub: "Designed to be reliable on normal laptops without overwhelming you with studio knobs.",
    f1_title: "DeepFilterNet 0.5.6",
    f1_desc: "AI speech enhancement running locally on CPU with delay compensation so audio stays in sync.",
    f2_title: "70 Hz High-Pass Filter",
    f2_desc: "Cuts low-end AC rumble and mic handling noise before AI processing (configurable in Settings).",
    f3_title: "Long-File Chunking",
    f3_desc: "Streams multi-hour lectures in overlapping chunks with smooth crossfading and low RAM usage.",
    f4_title: "Lossless Video Remux",
    f4_desc: "Copies the original video stream without re-encoding so video quality stays 100% intact.",
    f5_title: "Bilingual & Themed",
    f5_desc: "Full English (LTR) and Arabic (RTL) support with Graphite Dark and Light themes.",
    f6_title: "100% Offline Privacy",
    f6_desc: "Your recordings never leave your device. No telemetry, no uploads, no limits.",
    rev_title: "Reviews & Ratings",
    rev_sub: "Tried Sukoon? Leave a star rating and review (posted via GitHub Issues with zero tracking).",
    rev_write_title: "Write a Review",
    rev_rating_label: "Your Rating",
    rev_name_ph: "Your name (optional)",
    rev_msg_ph: "Share how Sukoon worked on your audio or video...",
    rev_submit: "Submit Review on GitHub",
    rev_list_title: "Community Reviews",
    rev_empty: "No reviews yet - be the first to rate Sukoon!",
    support_card_title: "Support Sukoon",
    samples_title: "Samples & App Screenshots",
    samples_sub: "Listen to real Before vs. After results processed by Sukoon and explore the interface.",
    ab_section_title: "Before & After Video Samples",
    ab_orig: "Original",
    ab_clean: "Cleaned",
    s1_title: "Arabic Speech (25 dB)",
    s1_desc: "Noisy Arabic voice recording cleaned with Sukoon while keeping natural vocal tone.",
    s2_title: "English Speech (25 dB)",
    s2_desc: "Background noise removed from English speech with zero robotic artifacts.",
    s3_title: "Night Traffic Noise (45 dB)",
    s3_desc: "Heavy outdoor car & street noise suppressed at 45 dB while preserving speech clarity.",
    s4_title: "Lecture Recording (25 dB)",
    s4_desc: "Technical lecture cleaned and remuxed with lossless video stream copy.",
    gallery_title: "Interface Screenshots",
    g1_tag: "Home - Dark Mode (EN)",
    g2_tag: "About Page (Arabic RTL)",
    g3_tag: "Arabic RTL Layout",
    g4_tag: "Light Theme",
    about_page_title: "About Sukoon",
    about_page_sub: "Why Sukoon exists, how it works under the hood, and who built it.",
    about_overview_title: "What is Sukoon?",
    about_overview_p1: "Sukoon is a free, open-source desktop tool made for students, teachers, podcasters, and content creators who want clean audio without fighting complicated audio workstations.",
    about_overview_p2: "Everything runs offline on your own CPU. Your lectures, interviews, and private videos never get uploaded to any server.",
    about_stack_title: "Under the Hood",
    about_stack_1: "Pre-processing: 4th-order zero-phase Butterworth high-pass filter (SciPy & SoundFile) + clipping guard.",
    about_stack_2: "AI Engine: DeepFilterNet 0.5.6 standalone Rust CLI with -D delay compensation and overlap-add chunking.",
    about_stack_3: "Video Pipeline: FFmpeg lossless video stream copy (-c:v copy) with automatic H.264 fallback and output verification.",
    about_stack_4: "License: GNU GPL v3.0 open-source software.",
    dev_name: "Abdulrahman Hegazy",
    dev_role: "Junior Software Engineer",
    dev_bio: "My name is Abdulrahman Hegazy, a Systems and Computer Engineering student at the Faculty of Engineering, Al-Azhar University. I'm passionate about programming, technology, and continuous learning.",
    support_btn: "Buy Me a Coffee (PayPal)",
    support_strip_title: "Like Sukoon? Support the Project",
    support_strip_desc: "A GitHub star helps more people find Sukoon, and PayPal support helps keep it free for everyone.",
    footer_support: "Support (PayPal)",
    footer_copy: "Sukoon · Open Source (GPL-3.0) · Built by Abdulrahman Hegazy",
  },
  ar: {
    brand_name: "سُكون",
    nav_home: "الرئيسية",
    nav_samples: "التجارب والصور",
    nav_about: "عن البرنامج",
    nav_star: "GitHub ★",
    nav_download: "تحميل",
    lang_btn: "English",
    ar_blessing_q: "هل صليت على النبي اليوم؟",
    ar_blessing_a: "اللهم صلِّ وسلم وبارك على نبينا محمد ﷺ",
    hero_eyebrow: "برنامج مجاني 100% ومن غير إنترنت",
    hero_title: "نضّف صوت وفيديو أي تسجيل في ثواني.",
    hero_lead: "سُكون بيشيل دوشة المروحة والتكييف والشارع من المحاضرات والبودكاست والفيديوهات مباشرة على جهازك - من غير نت، ومن غير حسابات، ومش محتاج كارت شاشة.",
    hero_dl_win: "تحميل للويندوز",
    hero_dl_all: "كل الأنظمة",
    hero_star: "ادعمنا بنجمة على GitHub",
    arrow_dl_hint: "تحميل مجاني ومباشر من غير تعقيد",
    stat_downloads: "التحميلات:",
    stat_stars: "النجوم:",
    hero_meta: "إصدار 1.0.0 · شغال على المعالج (CPU) · ويندوز ولينكس وماك",
    slot_hero_tag: "مكان صورة البرنامج",
    slot_hero_hint: "حط صورة الواجهة الرئيسية هنا: website/assets/images/home-dark.png",
    dl_title: "حمّل سُكون",
    dl_sub: "اختار نظام التشغيل بتاعك. كل الأدوات اللي البرنامج محتاجها مدمجة جواه - مش هتحتاج تثبت Python أو FFmpeg.",
    win_title: "ويندوز (64-bit)",
    win_badge: "ملف تثبيت (.exe)",
    win_desc: "مثبّت جاهز للويندوز بيعمل اختصار في Start Menu وفيه إلغاء تثبيت عادي.",
    win_btn: "تحميل Sukoon-Setup.exe",
    win_step1: "حمّل وشغّل ملف Sukoon-Setup-1.0.0-x64.exe",
    win_step2: "كمّل خطوات التثبيت البسيطة (مش محتاج صلاحيات Admin)",
    win_step3: "افتح سُكون واسحب ملفات الصوت أو الفيديو بتاعتك",
    linux_title: "لينكس (64-bit)",
    linux_badge: "AppImage / .tar.gz",
    linux_desc: "ملف AppImage واحد جاهز أو نسخة محمولة .tar.gz جواها DeepFilterNet وFFmpeg مدمجين.",
    linux_appimage_btn: "تحميل AppImage",
    linux_btn: "تحميل .tar.gz",
    linux_step1: "حمّل ملف AppImage (أو فك ضغط .tar.gz)",
    linux_step2: "فعّل صلاحية التشغيل وشغّله بنقرة مزدوجة أو من التيرمينال",
    mac_title: "ماك (macOS)",
    mac_badge: "تجميع من الكود",
    mac_desc: "تقدر تجمع نسخة Apple Silicon أو Intel بسهولة من دليل الماك الموجود في المشروع.",
    mac_btn: "دليل التشغيل على الماك",
    mac_step1: "اتبع الخطوات في ملف docs/MACOS_BUILD.md على جهازك",
    mac_step2: "حط ملفات lib/mac-arm64 أو lib/mac-x64 وشغّل",
    how_title: "بيشتغل إزاي؟",
    how_sub: "بسيط لأي حد في الاستخدام العادي، وفيه إعدادات متقدمة لو حبيت تتحكم أكتر.",
    how_1_title: "1. حط ملفاتك",
    how_1_desc: "اسحب ملفات الصوت أو الفيديو (MP3, WAV, MP4, MKV, MOV) ورتبها في القائمة زي ما تحب.",
    how_2_title: "2. اختار درجة العزل",
    how_2_desc: "اختار خفيف أو متوازن أو قوي (أو حرّك المؤشر من 0 لـ 100 dB) واضغط بدء التنقية.",
    how_3_title: "3. قارن واحفظ",
    how_3_desc: "اسمع الفرق بين الأصلي والمنقّى قبل ما تفتح المجلد وتاخد ملفك الجاهز.",
    feat_title: "معمول للاستخدام الحقيقي",
    feat_sub: "مصمم يشتغل بثبات على الأجهزة العادية من غير زحمة برامج المونتاج المعقدة.",
    f1_title: "محرك DeepFilterNet 0.5.6",
    f1_desc: "عزل ضوضاء بالذكاء الاصطناعي على المعالج (CPU) مع تعويض التأخير عشان الصوت يفضل متزامن.",
    f2_title: "فلتر 70 Hz للترددات المنخفضة",
    f2_desc: "بيشيل زنة التكييف وخبط المايك قبل الذكاء الاصطناعي (وتقدر تغيره من الإعدادات).",
    f3_title: "معالجة الملفات الطويلة",
    f3_desc: "بيقسم المحاضرات الطويلة لمقاطع متداخلة عشان ميسحبش رامات زيادة ومن غير تقطيع.",
    f4_title: "حفظ جودة الفيديو الأصلية",
    f4_desc: "بينسخ الفيديو زي ما هو من غير إعادة ضغط عشان الجودة تفضل 100% زي الأصل.",
    f5_title: "عربي وإنجليزي + داكن وفاتح",
    f5_desc: "واجهة عربية كاملة (RTL) وإنجليزية (LTR) مع مظهر داكن وفاتح.",
    f6_title: "خصوصية 100% أوفلاين",
    f6_desc: "ملفاتك مبتطلعش من جهازك أبداً. مفيش رفع على سيرفرات ولا حدود استخدام.",
    rev_title: "التقييمات والآراء",
    rev_sub: "جربت سُكون؟ سيب تقييمك ورأيك (بيتنشر عبر GitHub Issues من غير أي تتبع).",
    rev_write_title: "اكتب تقييمك",
    rev_rating_label: "تقييمك",
    rev_name_ph: "اسمك (اختياري)",
    rev_msg_ph: "احكيلنا تجربتك مع سُكون في الصوت أو الفيديو...",
    rev_submit: "إرسال التقييم على GitHub",
    rev_list_title: "آراء المستخدمين",
    rev_empty: "مفيش تقييمات لسه - خليك أول واحد يقيّم سُكون!",
    support_card_title: "ادعم سُكون",
    samples_title: "تجارب صوت وفيديو وصور البرنامج",
    samples_sub: "اسمع الفرق الحقيقي قبل وبعد التنقية بسُكون وشوف واجهة البرنامج.",
    ab_section_title: "مقارنة قبل وبعد التنقية",
    ab_orig: "الأصلي",
    ab_clean: "بعد سُكون",
    s1_title: "كلام عربي (25 dB)",
    s1_desc: "تسجيل عربي فيه دوشة اتنقّى بسُكون مع الحفاظ على طبيعة الصوت.",
    s2_title: "كلام إنجليزي (25 dB)",
    s2_desc: "إزالة الضوضاء الخلفية من تسجيل إنجليزي من غير ما الصوت يطلع آلي.",
    s3_title: "دوشة عربيات وشارع (45 dB)",
    s3_desc: "عزل صوت شارع وعربيات عالي على وضع قوي (45 dB) مع وضوح الكلام.",
    s4_title: "محاضرة فيديو (25 dB)",
    s4_desc: "فيديو محاضرة اتنقّى صوته واتحفظ بنفس جودة الصورة الأصلية.",
    gallery_title: "صور من جوه البرنامج",
    g1_tag: "الرئيسية - الوضع الداكن (EN)",
    g2_tag: "صفحة عن البرنامج (عربي RTL)",
    g3_tag: "الواجهة العربية (RTL)",
    g4_tag: "الوضع الفاتح (Light)",
    about_page_title: "عن سُكون",
    about_page_sub: "ليه عملنا سُكون، إزاي شغال من جوه، ومين اللي طوره.",
    about_overview_title: "إيه هو سُكون؟",
    about_overview_p1: "سُكون برنامج سطح مكتب مجاني ومفتوح المصدر معمول للطلبة والمحاضرين وصناع المحتوى اللي عايزين صوت نضيف بسرعة ومن غير تعقيد برامج الهندسة الصوتية.",
    about_overview_p2: "كل حاجة بتحصل على جهازك بالكامل ومن غير نت. محاضراتك وفيديوهاتك مبتترفعش على أي سيرفر.",
    about_stack_title: "التفاصيل التقنية",
    about_stack_1: "تجهيز الصوت: فلتر Butterworth High-Pass من الدرجة الرابعة (SciPy و SoundFile) مع حماية من الـ Clipping.",
    about_stack_2: "محرك الذكاء الاصطناعي: DeepFilterNet 0.5.6 شغال محلياً على CPU مع تعويض التأخير وتقسيم الملفات الطويلة.",
    about_stack_3: "معالجة الفيديو: FFmpeg بينسخ الفيديو بدون ضغط (-c:v copy) مع التحقق من سلامة الملف النهائي.",
    about_stack_4: "الترخيص: برنامج مفتوح المصدر بترخيص GNU GPL v3.0.",
    dev_name: "عبدالرحمن حجازي",
    dev_role: "Junior Software Engineer",
    dev_bio: "أنا اسمي عبدالرحمن حجازي، طالب هندسة نظم وحاسبات بكلية الهندسة، جامعة الأزهر. بحب البرمجة والتكنولوجيا والتعلم المستمر.",
    support_btn: "ادعم المشروع (PayPal)",
    support_strip_title: "عجبك سُكون؟ ادعم استمرار المشروع",
    support_strip_desc: "نجمة على GitHub بتساعد ناس أكتر توصل للبرنامج، ودعمك على PayPal بيساعدنا نطوره دايماً.",
    footer_support: "دعم المشروع (PayPal)",
    footer_copy: "سُكون · مفتوح المصدر (GPL-3.0) · تطوير عبدالرحمن حجازي",
  },
};

function getSaved(key, fallback) {
  try {
    return localStorage.getItem(key) || fallback;
  } catch {
    return fallback;
  }
}

function setSaved(key, val) {
  try {
    localStorage.setItem(key, val);
  } catch {
    // ignore storage errors
  }
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  const icon = document.getElementById("theme-icon");
  if (icon) {
    icon.innerHTML =
      theme === "dark"
        ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2m-7.07-15.07 1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'
        : '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>';
  }
  setSaved("sukoon_theme", theme);
}

function applyLang(lang) {
  const dict = TRANSLATIONS[lang] || TRANSLATIONS.en;
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });

  document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
    const key = el.getAttribute("data-i18n-ph");
    if (dict[key]) {
      el.setAttribute("placeholder", dict[key]);
    }
  });

  setSaved("sukoon_lang", lang);
}

function initABPlayers() {
  document.querySelectorAll("[data-ab-card]").forEach((card) => {
    const media = card.querySelector("audio, video");
    const buttons = card.querySelectorAll("[data-ab-mode]");
    if (!media || !buttons.length) return;

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const mode = btn.getAttribute("data-ab-mode");
        const nextSrc = media.getAttribute(mode === "orig" ? "data-orig" : "data-clean");
        if (!nextSrc) return;

        const wasPlaying = !media.paused;
        const pos = media.currentTime || 0;

        buttons.forEach((b) => b.classList.toggle("active", b === btn));
        media.src = nextSrc;
        media.addEventListener(
          "loadedmetadata",
          () => {
            if (pos > 0 && pos < (media.duration || pos + 1)) {
              media.currentTime = pos;
            }
            if (wasPlaying) media.play().catch(() => {});
          },
          { once: true }
        );
      });
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const initialTheme = getSaved("sukoon_theme", "dark");
  const initialLang = getSaved("sukoon_lang", "ar");

  applyTheme(initialTheme);
  applyLang(initialLang);
  initABPlayers();
  initGitHubStats();
  initReviews();

  const themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const curr = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(curr === "dark" ? "light" : "dark");
    });
  }

  const langBtn = document.getElementById("lang-toggle");
  if (langBtn) {
    langBtn.addEventListener("click", () => {
      const curr = document.documentElement.lang || "en";
      applyLang(curr === "en" ? "ar" : "en");
    });
  }
});

const GH_REPO = "ahegazy0/sukoon";

async function initGitHubStats() {
  const starsEl = document.getElementById("gh-stars");
  const dlEl = document.getElementById("gh-downloads");
  if (!starsEl && !dlEl) return;

  try {
    const repoRes = await fetch(`https://api.github.com/repos/${GH_REPO}`);
    if (repoRes.ok && starsEl) {
      const repo = await repoRes.json();
      starsEl.textContent = String(repo.stargazers_count ?? 0);
    }
  } catch {
    // keep fallback "--"
  }

  try {
    const relRes = await fetch(`https://api.github.com/repos/${GH_REPO}/releases`);
    if (relRes.ok && dlEl) {
      const releases = await relRes.json();
      let total = 0;
      if (Array.isArray(releases)) {
        for (const rel of releases) {
          for (const asset of rel.assets || []) {
            total += Number(asset.download_count || 0);
          }
        }
      }
      dlEl.textContent = String(total);
    }
  } catch {
    // keep fallback "--"
  }
}

function initReviews() {
  const picker = document.getElementById("star-picker");
  const form = document.getElementById("review-form");
  const listEl = document.getElementById("reviews-list");
  if (!picker || !form || !listEl) return;

  let rating = 5;
  const starBtns = picker.querySelectorAll(".star-btn");
  const paintStars = (val) => {
    starBtns.forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.star) <= val);
    });
  };
  paintStars(rating);

  starBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      rating = Number(btn.dataset.star);
      paintStars(rating);
    });
  });

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = (document.getElementById("rev-name")?.value || "").trim() || "Anonymous";
    const msg = (document.getElementById("rev-msg")?.value || "").trim();
    const starsText = "★".repeat(rating) + "☆".repeat(5 - rating);
    const title = encodeURIComponent(`[Review] ${starsText} - ${name}`);
    const body = encodeURIComponent(`**Rating:** ${rating}/5 (${starsText})\n**Reviewer:** ${name}\n\n${msg}`);
    window.open(`https://github.com/${GH_REPO}/issues/new?labels=review&title=${title}&body=${body}`, "_blank", "noopener");
  });

  fetch(`https://api.github.com/repos/${GH_REPO}/issues?labels=review&state=open&per_page=6`)
    .then((r) => (r.ok ? r.json() : []))
    .then((issues) => {
      if (!Array.isArray(issues) || !issues.length) return;
      listEl.innerHTML = "";
      for (const issue of issues) {
        const match = (issue.title || "").match(/(★+)/);
        const starCount = match ? match[1].length : 5;
        const card = document.createElement("article");
        card.className = "card";
        const head = document.createElement("div");
        head.className = "card-head";
        const author = document.createElement("strong");
        author.textContent = issue.user?.login || "User";
        const stars = document.createElement("span");
        stars.className = "review-stars";
        stars.textContent = "★".repeat(starCount) + "☆".repeat(5 - starCount);
        const body = document.createElement("p");
        body.textContent = (issue.body || "").replace(/\*\*Rating:\*\*.*\n?/g, "").replace(/\*\*Reviewer:\*\*.*\n?/g, "").trim();
        head.append(author, stars);
        card.append(head, body);
        listEl.appendChild(card);
      }
    })
    .catch(() => {});
}
