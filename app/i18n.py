"""Backend localization dictionaries for English (en), Tamil (ta), and Hindi (hi)."""

from app.schemas import LanguageCode

BMI_LABELS: dict[LanguageCode, dict[str, str]] = {
    "en": {
        "underweight": "Underweight",
        "normal": "Normal & Healthy",
        "overweight": "Overweight",
        "obese": "Obese",
    },
    "ta": {
        "underweight": "எடை குறைவு",
        "normal": "சீரான ஆரோக்கிய எடை",
        "overweight": "அதிக எடை",
        "obese": "உடல் பருமன்",
    },
    "hi": {
        "underweight": "कम वजन",
        "normal": "सामान्य और स्वस्थ",
        "overweight": "अधिक वजन",
        "obese": "मोटापा",
    },
}

ACTIVITY_LABELS: dict[LanguageCode, dict[str, str]] = {
    "en": {
        "sedentary": "Sedentary (< 4,000 steps/day)",
        "light": "Lightly Active (4,000 - 7,499 steps/day)",
        "moderate": "Moderately Active (7,500 - 10,999 steps/day)",
        "high": "Very Active (11,000+ steps/day)",
    },
    "ta": {
        "sedentary": "குறைந்த இயக்கம் (< 4,000 படிகள்/நாள்)",
        "light": "லேசான சுறுசுறுப்பு (4,000 - 7,499 படிகள்/நாள்)",
        "moderate": "மிதமான சுறுசுறுப்பு (7,500 - 10,999 படிகள்/நாள்)",
        "high": "மிக சுறுசுறுப்பு (11,000+ படிகள்/நாள்)",
    },
    "hi": {
        "sedentary": "कम सक्रिय (< 4,000 कदम/दिन)",
        "light": "हल्का सक्रिय (4,000 - 7,499 कदम/दिन)",
        "moderate": "मध्यम सक्रिय (7,500 - 10,999 कदम/दिन)",
        "high": "अत्यधिक सक्रिय (11,000+ कदम/दिन)",
    },
}

DOCTOR_TEMPLATES: dict[LanguageCode, dict[str, dict]] = {
    "en": {
        "NOT_NEEDED": {
            "category_title": "Doctor Consultation: Not Needed (Self-Guided Wellness)",
            "urgency_level": "Low Risk — Safe for AI Wellness Plan",
            "summary": (
                "Your current BMI, hydration, step count, and lifestyle markers fall in a low-risk range. "
                "You do not urgently need a doctor visit to follow this general 1-month fitness diet."
            ),
            "doctor_help_guidance": (
                "A doctor visit is not required right now. However, if you want personalized micronutrient "
                "blood panels or sports-level nutrition coaching, you may still consult a physician or registered dietitian."
            ),
            "recommended_specialist": "Optional: General Physician / Registered Dietitian for annual checkup",
            "suggested_questions": [
                "Are my Vitamin D and B12 levels optimal for my energy and screen-work routine?",
                "Is this calorie and protein target suitable for my daily activity level?",
            ],
            "suggested_checks": [
                "Annual Complete Blood Count (CBC)",
                "Vitamin D & Vitamin B12 (optional preventive check)",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "Doctor Consultation: Optional / Recommended for Diet Support",
            "urgency_level": "Moderate Lifestyle Risk — Medical Guidance Helpful",
            "summary": (
                "Some lifestyle markers (such as borderline BMI, high daily screen strain, low water intake, "
                "or low step count) can be improved safely with structured habits, and a doctor's input can help you follow the diet smoothly."
            ),
            "doctor_help_guidance": (
                "You can follow the gentle 1-month meal timetable provided here, and if you want structured medical "
                "supervision, taking a doctor or clinical nutritionist's help will make your progress faster and safer."
            ),
            "recommended_specialist": "General Physician or Certified Clinical Nutritionist",
            "suggested_questions": [
                "Could my screen fatigue, weight trend, or low energy be linked to thyroid or vitamin deficiency?",
                "How should I pace my calorie change and step increase over the next 4 weeks?",
            ],
            "suggested_checks": [
                "Fasting Blood Glucose & HbA1c",
                "Lipid Profile & Thyroid Panel (TSH)",
                "Vitamin D & B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "Doctor Consultation: Strongly Needed Before Strict Dieting",
            "urgency_level": "High Risk / Unhealthy Marker — Medical Clearance Required",
            "summary": (
                "One or more high-risk health indicators were detected (such as severe BMI imbalance, existing medical "
                "conditions/symptoms, or extreme sedentary/sleep strain). AI cannot safely prescribe an aggressive diet in this state."
            ),
            "doctor_help_guidance": (
                "Please consult a qualified doctor before starting any strict diet or intense exercise. "
                "In this safety mode, the plan below provides ONLY gentle baseline habits (hydration, balanced home-cooked meals, "
                "screen breaks, and light movement) to stabilize your routine until your doctor reviews this report."
            ),
            "recommended_specialist": "General Physician / Internal Medicine Specialist (plus Clinical Dietitian)",
            "suggested_questions": [
                "Based on my attached BMI, 1-week food log, and screen/sleep pattern, what safe diet targets should I follow?",
                "Do I need medication review or baseline blood tests before changing my nutrition?",
                "What daily step count and hydration limit are safe for my condition?",
            ],
            "suggested_checks": [
                "Complete Blood Count (CBC) & Comprehensive Metabolic Panel",
                "Fasting Glucose, HbA1c & Lipid Profile",
                "Thyroid Profile (TSH, Free T3/T4) & Blood Pressure Check",
            ],
        },
        "disclaimer": (
            "Medical Disclaimer: This AI health & diet report is for educational and wellness planning only. "
            "It is not a medical diagnosis or prescription."
        ),
    },
    "ta": {
        "NOT_NEEDED": {
            "category_title": "மருத்துவர் ஆலோசனை: தேவையில்லை (சுய ஆரோக்கியத் திட்டம்)",
            "urgency_level": "குறைந்த ஆபத்து — AI உணவுத் திட்டத்தை பாதுகாப்பாகப் பின்பற்றலாம்",
            "summary": (
                "உங்கள் BMI, நீர் அருந்தும் அளவு, நடைபயிற்சி மற்றும் வாழ்க்கை முறை அளவுகள் ஆரோக்கியமான வரம்பில் உள்ளன. "
                "இந்த 1-மாத பொதுவான உணவுத் திட்டத்தைப் பின்பற்ற உடனடி மருத்துவர் ஆலோசனை தேவையில்லை."
            ),
            "doctor_help_guidance": (
                "தற்போது மருத்துவர் சந்திப்பு கட்டாயமில்லை. இருப்பினும், நீங்கள் விரும்பினால் கூடுதல் ஊட்டச்சத்து "
                "வழிகாட்டுதலுக்காக மருத்துவர் அல்லது உணவியல் நிபுணரின் உதவியைப் பெறலாம்."
            ),
            "recommended_specialist": "விருப்பப்பட்டால்: பொது மருத்துவர் / உணவியல் நிபுணர்",
            "suggested_questions": [
                "என் ஆற்றல் மற்றும் திரை பயன்பாட்டிற்கு வைட்டமின் D மற்றும் B12 அளவு சரியாக உள்ளதா?",
                "இந்த கலோரி மற்றும் புரத அளவு என் தினசரி செயல்பாட்டிற்கு போதுமானதா?",
            ],
            "suggested_checks": [
                "வருடாந்திர முழு இரத்தப் பரிசோதனை (CBC)",
                "வைட்டமின் D மற்றும் B12 பரிசோதனை (விருப்பம்)",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "மருத்துவர் ஆலோசனை: விருப்பம் / வழிகாட்டுதலுக்குப் பரிந்துரைக்கப்படுகிறது",
            "urgency_level": "மிதமான ஆபத்து — மருத்துவர் உதவி பயனுள்ளதாக இருக்கும்",
            "summary": (
                "உங்கள் எடை வரம்பு, அதிக திரை நேரம், குறைந்த நீர் அருந்துதல் அல்லது குறைந்த நடைபயிற்சி போன்ற சில "
                "அம்சங்களைச் சீராக்க இந்தத் திட்டம் உதவும். மருத்துவர் உதவியுடன் பின்பற்றுவது மேலும் பாதுகாப்பானது."
            ),
            "doctor_help_guidance": (
                "கீழே உள்ள மிதமான 1-மாத உணவு அட்டவணையைப் பின்பற்றலாம்; மேலும் பாதுகாப்பாகவும் விரைவாகவும் "
                "நலமடைய விரும்பினால் மருத்துவர் அல்லது உணவியல் நிபுணரின் ஆலோசனையைப் பெறலாம்."
            ),
            "recommended_specialist": "பொது மருத்துவர் அல்லது மருத்துவ உணவியல் நிபுணர்",
            "suggested_questions": [
                "என் சோர்வு அல்லது எடை மாற்றம் தைராய்டு அல்லது வைட்டமின் குறைபாட்டால் இருக்கலாமா?",
                "அடுத்த 4 வாரங்களில் நடைபயிற்சி மற்றும் உணவை எவ்வளவு மெதுவாக மாற்ற வேண்டும்?",
            ],
            "suggested_checks": [
                "இரத்த சர்க்கரை (Fasting Glucose & HbA1c)",
                "கொழுப்பு மற்றும் தைராய்டு பரிசோதனை (Lipid & TSH)",
                "வைட்டமின் D & B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "மருத்துவர் ஆலோசனை: கட்டாயம் தேவை (பாதுகாப்பு எச்சரிக்கை)",
            "urgency_level": "அதிக ஆபத்து — கடுமையான உணவுக் கட்டுப்பாட்டிற்கு முன் மருத்துவர் அனுமதி தேவை",
            "summary": (
                "உங்கள் உடல்நலத் தரவுகளில் அதிக ஆபத்துக் குறியீடுகள் (அதிக/குறைந்த BMI, மருத்துவ நிலைகள் அல்லது "
                "மிகக் குறைந்த இயக்கம்/தூக்கம்) கண்டறியப்பட்டுள்ளன. இந்த நிலையில் AI கடுமையான உணவுக் கட்டுப்பாட்டைப் பரிந்துரைக்காது."
            ),
            "doctor_help_guidance": (
                "தயவுசெய்து எந்தக் கடுமையான உணவுக் கட்டுப்பாட்டையும் தொடங்கும் முன் மருத்துவரை அணுகவும். "
                "பாதுகாப்புக் கருதி கீழே உள்ள திட்டம் மென்மையான அடிப்படைப் பழக்கங்களை (நீர் அருந்துதல், வீட்டு உணவு, "
                "திரை இடைவேளை) மட்டுமே வழங்குகிறது."
            ),
            "recommended_specialist": "பொது மருத்துவர் / உள் மருத்துவ நிபுணர் மற்றும் மருத்துவ உணவியல் நிபுணர்",
            "suggested_questions": [
                "இணைக்கப்பட்டுள்ள என் BMI மற்றும் 1-வார உணவு அறிக்கையின் அடிப்படையில் எனக்கு பாதுகாப்பான உணவு எது?",
                "உணவை மாற்றும் முன் இரத்தப் பரிசோதனை அல்லது மருந்து மாற்றம் தேவையா?",
                "என் உடல்நிலைக்கு எவ்வளவு நடைபயிற்சி மற்றும் நீர் அளவு பாதுகாப்பானது?",
            ],
            "suggested_checks": [
                "முழு இரத்தப் பரிசோதனை (CBC) மற்றும் வளர்சிதை மாற்றப் பரிசோதனை",
                "இரத்த சர்க்கரை (HbA1c) மற்றும் கொழுப்புப் பரிசோதனை",
                "தைராய்டு (TSH) மற்றும் இரத்த அழுத்தப் பரிசோதனை",
            ],
        },
        "disclaimer": (
            "மருத்துவ அறிவிப்பு: இந்த AI அறிக்கை ஆரோக்கிய விழிப்புணர்வு மற்றும் திட்டமிடலுக்கு மட்டுமே; "
            "இது மருத்துவரின் நேரடி மருத்துவ ஆலோசனைக்கு மாற்றாகாது."
        ),
    },
    "hi": {
        "NOT_NEEDED": {
            "category_title": "डॉक्टर परामर्श: आवश्यक नहीं (स्व-निर्देशित स्वास्थ्य योजना)",
            "urgency_level": "कम जोखिम — AI डाइट प्लान का सुरक्षित रूप से पालन करें",
            "summary": (
                "आपका BMI, पानी का सेवन, दैनिक कदम और जीवनशैली संकेतक सुरक्षित सीमा में हैं। "
                "इस सामान्य 1-माह की फिटनेस डाइट को शुरू करने के लिए डॉक्टर से मिलना आवश्यक नहीं है।"
            ),
            "doctor_help_guidance": (
                "अभी डॉक्टर के पास जाना जरूरी नहीं है। हालांकि, यदि आप चाहें तो व्यक्तिगत पोषण या विटामिन जांच के लिए "
                "डॉक्टर या डाइटिशियन की मदद ले सकते हैं।"
            ),
            "recommended_specialist": "वैकल्पिक: जनरल फिजिशियन / रजिस्टर्ड डाइटिशियन",
            "suggested_questions": [
                "क्या मेरी ऊर्जा और स्क्रीन रूटीन के लिए विटामिन D और B12 स्तर सही हैं?",
                "क्या यह कैलोरी और प्रोटीन लक्ष्य मेरी दिनचर्या के अनुकूल है?",
            ],
            "suggested_checks": [
                "वार्षिक पूर्ण रक्त जांच (CBC)",
                "विटामिन D और B12 जांच (वैकल्पिक)",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "डॉक्टर परामर्श: वैकल्पिक / डाइट सहायता हेतु अनुशंसित",
            "urgency_level": "मध्यम जीवनशैली जोखिम — चिकित्सकीय मार्गदर्शन सहायक होगा",
            "summary": (
                "सीमावर्ती BMI, अधिक स्क्रीन समय, कम पानी या कम कदम जैसे कुछ संकेतकों को नियमित आदतों से सुधारा जा सकता है। "
                "चाहें तो सुरक्षित पालन के लिए डॉक्टर की सलाह भी ले सकते हैं।"
            ),
            "doctor_help_guidance": (
                "आप नीचे दिए गए संतुलित 1-माह के डाइट टाइमटेबल का पालन कर सकते हैं, और बेहतर व सुरक्षित परिणाम के लिए "
                "डॉक्टर या क्लिनिकल न्यूट्रिशनिस्ट की सहायता लेना उपयोगी रहेगा।"
            ),
            "recommended_specialist": "जनरल फिजिशियन या प्रमाणित क्लिनिकल न्यूट्रिशनिस्ट",
            "suggested_questions": [
                "क्या मेरी थकान या वजन में बदलाव थायरॉइड या विटामिन की कमी से जुड़ा हो सकता है?",
                "अगले 4 हफ्तों में मुझे कदम और कैलोरी में कितना धीरे बदलाव करना चाहिए?",
            ],
            "suggested_checks": [
                "फास्टिंग ब्लड शुगर और HbA1c",
                "लिपिड प्रोफाइल और थायरॉइड जांच (TSH)",
                "विटामिन D और B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "डॉक्टर परामर्श: सख्त डाइट से पहले अनिवार्य रूप से आवश्यक",
            "urgency_level": "उच्च जोखिम — चिकित्सकीय जांच और अनुमति आवश्यक",
            "summary": (
                "आपके डेटा में उच्च-जोखिम संकेतक (अत्यधिक कम/अधिक BMI, मौजूदा स्वास्थ्य समस्याएं या अत्यधिक निष्क्रियता/नींद की कमी) "
                "पाए गए हैं। ऐसी स्थिति में AI कठोर डाइट या तीव्र बदलाव की सलाह नहीं दे सकता।"
            ),
            "doctor_help_guidance": (
                "कृपया कोई भी सख्त डाइट शुरू करने से पहले योग्य डॉक्टर से परामर्श लें। सुरक्षा के लिए नीचे केवल "
                "सौम्य बुनियादी आदतें (पानी, घर का संतुलित भोजन, स्क्रीन ब्रेक) दी गई हैं जब तक डॉक्टर इस रिपोर्ट की समीक्षा न कर लें।"
            ),
            "recommended_specialist": "जनरल फिजिशियन / इंटरनल मेडिसिन विशेषज्ञ एवं क्लिनिकल डाइटिशियन",
            "suggested_questions": [
                "मेरी संलग्न BMI और 1-सप्ताह की भोजन रिपोर्ट के आधार पर मेरे लिए सुरक्षित डाइट क्या है?",
                "क्या डाइट बदलने से पहले दवा की समीक्षा या रक्त जांच आवश्यक है?",
                "मेरी स्थिति के अनुसार प्रतिदिन कितने कदम और कितना पानी सुरक्षित है?",
            ],
            "suggested_checks": [
                "CBC और कॉम्प्रिहेंसिव मेटाबॉलिक पैनल",
                "फास्टिंग शुगर, HbA1c और लिपिड प्रोफाइल",
                "थायरॉइड (TSH) और ब्लड प्रेशर जांच",
            ],
        },
        "disclaimer": (
            "चिकित्सीय अस्वीकरण: यह AI रिपोर्ट केवल स्वास्थ्य जागरूकता और योजना के लिए है, "
            "यह किसी डॉक्टर के निदान या प्रिस्क्रिप्शन का विकल्प नहीं है।"
        ),
    },
}

REASON_TEXTS: dict[LanguageCode, dict[str, str]] = {
    "en": {
        "bmi_extreme": "BMI ({bmi}) falls in a high-risk range ({cat}).",
        "bmi_borderline": "BMI ({bmi}) is outside the optimal normal range ({cat}).",
        "medical_conditions": "Reported existing health conditions/symptoms: {conds}.",
        "low_steps": "Very low daily movement ({steps} steps/day).",
        "high_screen": "High daily screen exposure ({hrs} hrs/day across devices).",
        "low_water": "Low hydration ({water} L/day vs recommended {rec} L/day).",
        "poor_sleep": "Insufficient or irregular sleep ({sleep} hrs/day).",
        "age_boundary": "Age ({age}) benefits from age-appropriate clinical oversight for structured dieting.",
        "healthy_all": "BMI ({bmi}), hydration ({water} L), activity ({steps} steps), and sleep ({sleep} hrs) are well balanced.",
    },
    "ta": {
        "bmi_extreme": "BMI ({bmi}) அதிக ஆபத்து வரம்பில் ({cat}) உள்ளது.",
        "bmi_borderline": "BMI ({bmi}) சீரான இயல்பு வரம்பிற்கு வெளியே ({cat}) உள்ளது.",
        "medical_conditions": "குறிப்பிடப்பட்ட உடல்நல நிலைகள்: {conds}.",
        "low_steps": "மிகக் குறைந்த தினசரி நடைபயிற்சி ({steps} படிகள்/நாள்).",
        "high_screen": "அதிக தினசரி திரை பயன்பாடு ({hrs} மணி/நாள்).",
        "low_water": "குறைந்த நீர் அருந்துதல் ({water} லிட்டர்/நாள்; பரிந்துரை {rec} லிட்டர்).",
        "poor_sleep": "போதுமான தூக்கம் இல்லை ({sleep} மணி/நாள்).",
        "age_boundary": "வயது ({age}) காரணமாக திட்டமிட்ட உணவிற்கு மருத்துவர் ஆலோசனை உதவும்.",
        "healthy_all": "BMI ({bmi}), நீர் ({water} L), நடைபயிற்சி ({steps} படிகள்), தூக்கம் ({sleep} மணி) அனைத்தும் சீராக உள்ளன.",
    },
    "hi": {
        "bmi_extreme": "BMI ({bmi}) उच्च-जोखिम श्रेणी ({cat}) में है।",
        "bmi_borderline": "BMI ({bmi}) सामान्य स्वस्थ सीमा ({cat}) से बाहर है।",
        "medical_conditions": "दर्ज की गई स्वास्थ्य स्थितियां/लक्षण: {conds}.",
        "low_steps": "बहुत कम दैनिक गतिविधि ({steps} कदम/दिन)।",
        "high_screen": "अधिक दैनिक स्क्रीन उपयोग ({hrs} घंटे/दिन)।",
        "low_water": "कम पानी का सेवन ({water} लीटर/दिन बनाम अनुशंसित {rec} लीटर)।",
        "poor_sleep": "अपर्याप्त या अनियमित नींद ({sleep} घंटे/दिन)।",
        "age_boundary": "आयु ({age}) के अनुसार संरचित डाइट के लिए चिकित्सकीय सलाह लाभकारी है।",
        "healthy_all": "BMI ({bmi}), पानी ({water} L), कदम ({steps}) और नींद ({sleep} घंटे) संतुलित हैं।",
    },
}
