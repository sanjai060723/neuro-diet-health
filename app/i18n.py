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
    "ml": {
        "underweight": "ഭാരക്കുറവ്",
        "normal": "സാധാരണവും ആരോഗ്യകരവും",
        "overweight": "അമിതഭാരം",
        "obese": "പൊണ്ണത്തടി",
    },
    "te": {
        "underweight": "తక్కువ బరువు",
        "normal": "సాధారణ మరియు ఆరోగ్యకరమైన",
        "overweight": "అధిక బరువు",
        "obese": "ఊబకాయం",
    },
    "kn": {
        "underweight": "ಕಡಿಮೆ ತೂಕ",
        "normal": "ಸಾಮಾನ್ಯ ಮತ್ತು ಆರೋಗ್ಯಕರ",
        "overweight": "ಅಧಿಕ ತೂಕ",
        "obese": "ಬೊಜ್ಜು",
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
    "ml": {
        "sedentary": "കുറഞ്ഞ ചലനം (< 4,000 ചുവടുകൾ/ദിവസം)",
        "light": "മിതമായ ചലനം (4,000 - 7,499 ചുവടുകൾ/ദിവസം)",
        "moderate": "മികച്ച പ്രവർത്തനം (7,500 - 10,999 ചുവടുകൾ/ദിവസം)",
        "high": "വളരെ സജീവം (11,000+ ചുവടുകൾ/ദിവസം)",
    },
    "te": {
        "sedentary": "తక్కువ కదలిక (< 4,000 అడుగులు/రోజు)",
        "light": "తేలికపాటి చురుకుదనం (4,000 - 7,499 అడుగులు/రోజు)",
        "moderate": "మధ్యస్థ చురుకుదనం (7,500 - 10,999 అడుగులు/రోజు)",
        "high": "చాలా చురుకుగా (11,000+ అడుగులు/రోజు)",
    },
    "kn": {
        "sedentary": "ಕಡಿಮೆ ಚಲನೆ (< 4,000 ಹೆಜ್ಜೆಗಳು/ದಿನ)",
        "light": "ಲಘು ಚಟುವಟಿಕೆ (4,000 - 7,499 ಹೆಜ್ಜೆಗಳು/ದಿನ)",
        "moderate": "ಮಧ್ಯಮ ಚಟುವಟಿಕೆ (7,500 - 10,999 ಹೆಜ್ಜೆಗಳು/ದಿನ)",
        "high": "ಅತ್ಯಂತ ಸಕ್ರಿಯ (11,000+ ಹೆಜ್ಜೆಗಳು/ದಿನ)",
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
    "ml": {
        "NOT_NEEDED": {
            "category_title": "ഡോക്ടർ കൺസൾട്ടേഷൻ: ആവശ്യമില്ല (സ്വയം നിയന്ത്രിത വെൽനസ്)",
            "urgency_level": "കുറഞ്ഞ അപകടസാധ്യത — AI വെൽനസ് പ്ലാൻ സുരക്ഷിതമാണ്",
            "summary": (
                "നിങ്ങളുടെ BMI, ജലപാനം, ചുവടുകൾ, ജീവിതശൈലി എന്നിവ സുരക്ഷിതമായ പരിധിയിലാണ്. "
                "ഈ 1-മാസത്തെ ഡയറ്റ് പ്ലാൻ പിന്തുടരാൻ ഉടൻ ഡോക്ടറെ കാണേണ്ടതില്ല."
            ),
            "doctor_help_guidance": (
                "ഇപ്പോൾ ഡോക്ടറെ കാണേണ്ട ആവശ്യമില്ല. എന്നാൽ വ്യക്തിഗത രക്തപരിശോധനയോ കായിക പോഷകാഹാര "
                "നിർദ്ദേശമോ വേണമെങ്കിൽ ഒരു ഫിസിഷ്യനെയോ ഡയറ്റീഷ്യനെയോ സമീപിക്കാം."
            ),
            "recommended_specialist": "ഐച്ഛികം: ജനറൽ ഫിസിഷ്യൻ / രജിസ്റ്റർ ചെയ്ത ഡയറ്റീഷ്യൻ",
            "suggested_questions": [
                "എന്റെ പ്രായത്തിനനുസരിച്ച് വാർഷിക വിറ്റാമിൻ D, B12 പരിശോധന ആവശ്യമുണ്ടോ?",
                "അടുത്ത 4 ആഴ്ചയിൽ സുരക്ഷിതമായി ദൈനംദിന ചുവടുകൾ എങ്ങനെ വർദ്ധിപ്പിക്കാം?",
            ],
            "suggested_checks": [
                "വാർഷിക അടിസ്ഥാന പരിശോധന (CBC, ഫാസ്റ്റിംഗ് ഗ്ലൂക്കോസ്)",
                "സ്ക്രീൻ സമയം കൂടുതലാണെങ്കിൽ നേത്ര പരിശോധന",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "ഡോക്ടർ കൺസൾട്ടേഷൻ: ഐച്ഛികം (മാർഗ്ഗനിർദ്ദേശം സഹായകരമാണ്)",
            "urgency_level": "മിതമായ ജീവിതശൈലി അപകടസാധ്യത — വൈദ്യോപദേശം സഹായകരം",
            "summary": (
                "ഉയർന്ന സ്ക്രീൻ സമയം, കുറഞ്ഞ ജലപാനം, കുറഞ്ഞ ചുവടുകൾ അല്ലെങ്കിൽ പരിധിയിലുള്ള BMI എന്നിവ "
                "കൃത്യമായ ശീലങ്ങളിലൂടെ സുരക്ഷിതമായി മെച്ചപ്പെടുത്താം; ഡോക്ടറുടെ ഉപദേശം ഗുണകരമാകും."
            ),
            "doctor_help_guidance": (
                "ഈ 1-മാസത്തെ ലഘു ഭക്ഷണ ടൈംടേബിൾ പിന്തുടരാം; കൂടുതൽ വേഗത്തിലും സുരക്ഷിതമായും "
                "മുന്നേറാൻ ഡോക്ടറുടെയോ ക്ലിനിക്കൽ ന്യൂട്രീഷനിസ്റ്റിന്റെയോ സഹായം തേടാവുന്നതാണ്."
            ),
            "recommended_specialist": "ജനറൽ ഫിസിഷ്യൻ അല്ലെങ്കിൽ ക്ലിനിക്കൽ ഡയറ്റീഷ്യൻ",
            "suggested_questions": [
                "എന്റെ സ്ക്രീൻ ക്ഷീണമോ ഭാരവ്യത്യാസമോ തൈറോയ്ഡ് അല്ലെങ്കിൽ വിറ്റാമിൻ കുറവുമായി ബന്ധപ്പെട്ടതാണോ?",
                "അടുത്ത 4 ആഴ്ചയിൽ കലോറിയും ചുവടുകളും എത്രത്തോളം ക്രമീകരിക്കണം?",
            ],
            "suggested_checks": [
                "ഫാസ്റ്റിംഗ് ബ്ലഡ് ഗ്ലൂക്കോസ് & HbA1c",
                "ലിപിഡ് പ്രൊഫൈൽ & തൈറോയ്ഡ് പാനൽ (TSH)",
                "വിറ്റാമിൻ D & B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "ഡോക്ടർ കൺസൾട്ടേഷൻ: കർശന ഡയറ്റിന് മുമ്പ് നിർബന്ധമാണ്",
            "urgency_level": "ഉയർന്ന അപകടസാധ്യത — മെഡിക്കൽ അനുമതി ആവശ്യമാണ്",
            "summary": (
                "നിങ്ങളുടെ ഡാറ്റയിൽ ഉയർന്ന അപകടസാധ്യതയുള്ള സൂചകങ്ങൾ (അമിത/കുറഞ്ഞ BMI, ആരോഗ്യ പ്രശ്നങ്ങൾ, "
                "അല്ലെങ്കിൽ കടുത്ത ഉറക്കക്കുറവ്/ചലനക്കുറവ്) കണ്ടെത്തി. കർശന ഡയറ്റ് AI നിർദ്ദേശിക്കില്ല."
            ),
            "doctor_help_guidance": (
                "ദയവായി ഏതെങ്കിലും കർശന ഡയറ്റ് തുടങ്ങുന്നതിന് മുമ്പ് ഒരു ഡോക്ടറെ കാണുക. സുരക്ഷയ്ക്കായി "
                "താഴെ ലഘു അടിസ്ഥാന ശീലങ്ങൾ (ജലപാനം, വീട്ടിലെ ഭക്ഷണം, സ്ക്രീൻ ഇടവേള) മാത്രമാണ് നൽകുന്നത്."
            ),
            "recommended_specialist": "ജനറൽ ഫിസിഷ്യൻ / ഇന്റേണൽ മെഡിസിൻ വിദഗ്ദ്ധനും ക്ലിനിക്കൽ ഡയറ്റീഷ്യനും",
            "suggested_questions": [
                "എന്റെ BMI, 1-ആഴ്ച ഭക്ഷണ റിപ്പോർട്ട് എന്നിവ അനുസരിച്ച് സുരക്ഷിതമായ ഡയറ്റ് ഏതാണ്?",
                "ഭക്ഷണക്രമം മാറ്റുന്നതിന് മുമ്പ് മരുന്നുകൾ ക്രമീകരിക്കണോ രക്തപരിശോധന വേണോ?",
                "എന്റെ ആരോഗ്യനിലയ്ക്ക് ദിവസവും എത്ര ചുവടുകളും വെള്ളവും സുരക്ഷിതമാണ്?",
            ],
            "suggested_checks": [
                "CBC & കോംപ്രിഹെൻസീവ് മെറ്റബോളിക് പാനൽ",
                "ഫാസ്റ്റിംഗ് ഗ്ലൂക്കോസ്, HbA1c & ലിപിഡ് പ്രൊഫൈൽ",
                "തൈറോയ്ഡ് (TSH) & രക്തസമ്മർദ്ദ പരിശോധന",
            ],
        },
        "disclaimer": (
            "മെഡിക്കൽ അറിയിപ്പ്: ഈ AI റിപ്പോർട്ട് പൊതു ആരോഗ്യ അവബോധത്തിനും ആസൂത്രണത്തിനും മാത്രമാണ്, "
            "ഇത് ഡോക്ടറുടെ പരിശോധനയ്ക്ക് പകരമല്ല."
        ),
    },
    "te": {
        "NOT_NEEDED": {
            "category_title": "డాక్టర్ సంప్రదింపు: అవసరం లేదు (స్వీయ-మార్గదర్శక వెల్నెస్)",
            "urgency_level": "తక్కువ ప్రమాదం — AI వెల్నెస్ ప్లాన్ సురక్షితం",
            "summary": (
                "మీ BMI, నీటి సేవనం, రోజువారీ అడుగులు మరియు జీవనశైలి సూచికలు సురక్షిత పరిధిలో ఉన్నాయి. "
                "ఈ 1-నెల డైట్ ప్లాన్ అనుసరించడానికి వెంటనే డాక్టర్ అవసరం లేదు."
            ),
            "doctor_help_guidance": (
                "ప్రస్తుతం డాక్టర్ సందర్శన అవసరం లేదు. అయితే వ్యక్తిగత రక్త పరీక్షలు లేదా క్రీడా పోషణ "
                "సలహా కావాలంటే వైద్యుడిని లేదా డైటీషియన్‌ను సంప్రదించవచ్చు."
            ),
            "recommended_specialist": "ఐచ్ఛికం: జనరల్ ఫిజీషియన్ / రిజిస్టర్డ్ డైటీషియన్",
            "suggested_questions": [
                "నా వయస్సుకు వార్షిక విటమిన్ D మరియు B12 పరీక్ష అవసరమా?",
                "రాబోయే 4 వారాల్లో సురక్షితంగా రోజువారీ అడుగులను ఎలా పెంచుకోవచ్చు?",
            ],
            "suggested_checks": [
                "వార్షిక ప్రాథమిక పరీక్ష (CBC, ఫాస్టింగ్ గ్లూకోజ్)",
                "స్క్రీన్ సమయం ఎక్కువైతే కంటి పరీక్ష",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "డాక్టర్ సంప్రదింపు: ఐచ్ఛికం (మార్గదర్శకత్వం సహాయకరం)",
            "urgency_level": "మధ్యస్థ జీవనశైలి ప్రమాదం — వైద్య సలహా ఉపయోగకరం",
            "summary": (
                "ఎక్కువ స్క్రీన్ ఒత్తిడి, తక్కువ నీరు, తక్కువ అడుగులు లేదా సరిహద్దు BMI వంటి వాటిని "
                "క్రమబద్ధమైన అలవాట్లతో సురక్షితంగా మెరుగుపరచవచ్చు; డాక్టర్ సలహా సహాయపడుతుంది."
            ),
            "doctor_help_guidance": (
                "మీరు ఈ సౌమ్యమైన 1-నెల ఆహార పట్టికను అనుసరించవచ్చు; వేగవంతమైన మరియు సురక్షిత ఫలితాల కోసం "
                "డాక్టర్ లేదా క్లినికల్ న్యూట్రిషనిస్ట్ సలహా తీసుకోవచ్చు."
            ),
            "recommended_specialist": "జనరల్ ఫిజీషియన్ లేదా క్లినికల్ డైటీషియన్",
            "suggested_questions": [
                "నా స్క్రీన్ అలసట లేదా బరువు మార్పులు థైరాయిడ్ లేదా విటమిన్ లోపంతో ముడిపడి ఉన్నాయా?",
                "రాబోయే 4 వారాల్లో కేలరీలు మరియు అడుగులను ఎలా మార్చుకోవాలి?",
            ],
            "suggested_checks": [
                "ఫాస్టింగ్ బ్లడ్ గ్లూకోజ్ & HbA1c",
                "లిపిడ్ ప్రొఫైల్ & థైరాయిడ్ ప్యానెల్ (TSH)",
                "విటమిన్ D & B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "డాక్టర్ సంప్రదింపు: కఠిన డైట్ ముందు తప్పనిసరి",
            "urgency_level": "అధిక ప్రమాదం — వైద్య అనుమతి అవసరం",
            "summary": (
                "మీ డేటాలో అధిక ప్రమాద సూచికలు (అధిక/తక్కువ BMI, ఆరోగ్య సమస్యలు లేదా తీవ్ర నిద్ర/కదలిక లోపం) "
                "గుర్తించబడ్డాయి. ఇటువంటి స్థితిలో AI కఠినమైన డైట్‌లను సిఫార్సు చేయదు."
            ),
            "doctor_help_guidance": (
                "దయచేసి కఠినమైన ఆహార నియమాలు ప్రారంభించే ముందు అర్హత కలిగిన వైద్యుడిని సంప్రదించండి. భద్రత కోసం "
                "కింద కేవలం తేలికపాటి ప్రాథమిక అలవాట్లు (నీరు, ఇంటి భోజనం, స్క్రీన్ విరామాలు) మాత్రమే ఇవ్వబడ్డాయి."
            ),
            "recommended_specialist": "జనరల్ ఫిజీషియన్ / ఇంటర్నల్ మెడిసిన్ నిపుణుడు & క్లినికల్ డైటీషియన్",
            "suggested_questions": [
                "నా BMI మరియు 1-వారపు ఆహార నివేదిక ఆధారంగా సురక్షితమైన డైట్ ఏది?",
                "డైట్ మార్పులకు ముందు మందుల సమీక్ష లేదా రక్త పరీక్షలు అవసరమా?",
                "నా ఆరోగ్య పరిస్థితికి రోజుకు ఎన్ని అడుగులు మరియు ఎంత నీరు సురక్షితం?",
            ],
            "suggested_checks": [
                "CBC & కాంప్రహెన్సివ్ మెటబాలిక్ ప్యానెల్",
                "ఫాస్టింగ్ గ్లూకోజ్, HbA1c & లిపిడ్ ప్రొఫైల్",
                "థైరాయిడ్ (TSH) & రక్తపోటు పరీక్ష",
            ],
        },
        "disclaimer": (
            "వైద్య నిరాకరణ: ఈ AI నివేదిక ఆరోగ్య అవగాహన మరియు ప్రణాళిక కోసం మాత్రమే, "
            "ఇది డాక్టర్ రోగ నిర్ధారణ లేదా ప్రిస్క్రిప్షన్‌కు ప్రత్యామ్నాయం కాదు."
        ),
    },
    "kn": {
        "NOT_NEEDED": {
            "category_title": "ವೈದ್ಯರ ಸಮಾಲೋಚನೆ: ಅಗತ್ಯವಿಲ್ಲ (ಸ್ವಯಂ-ಮಾರ್ಗದರ್ಶಿತ ಆರೋಗ್ಯ)",
            "urgency_level": "ಕಡಿಮೆ ಅಪಾಯ — AI ಆರೋಗ್ಯ ಯೋಜನೆ ಸುರಕ್ಷಿತವಾಗಿದೆ",
            "summary": (
                "ನಿಮ್ಮ BMI, ನೀರಿನ ಸೇವನೆ, ದೈನಂದಿನ ಹೆಜ್ಜೆಗಳು ಮತ್ತು ಜೀವನಶೈಲಿ ಅಂಶಗಳು ಸುರಕ್ಷಿತ ಮಿತಿಯಲ್ಲಿವೆ. "
                "ಈ 1-ತಿಂಗಳ ಆಹಾರ ಯೋಜನೆಯನ್ನು ಅನುಸರಿಸಲು ತಕ್ಷಣ ವೈದ್ಯರ ಭೇಟಿ ಅಗತ್ಯವಿಲ್ಲ."
            ),
            "doctor_help_guidance": (
                "ಪ್ರಸ್ತುತ ವೈದ್ಯರ ಭೇಟಿ ಅಗತ್ಯವಿಲ್ಲ. ಆದರೂ ವೈಯಕ್ತಿಕ ರಕ್ತ ಪರೀಕ್ಷೆ ಅಥವಾ ಕ್ರೀಡಾ ಪೋಷಣೆ "
                "ಮಾರ್ಗದರ್ಶನ ಬೇಕಾದಲ್ಲಿ ವೈದ್ಯರು ಅಥವಾ ಡಯಟೀಷಿಯನ್ ಅವರನ್ನು ಸಂಪರ್ಕಿಸಬಹುದು."
            ),
            "recommended_specialist": "ಐಚ್ಛಿಕ: ಜನರಲ್ ಫಿಸಿಶಿಯನ್ / ನೋಂದಾಯಿತ ಡಯಟೀಷಿಯನ್",
            "suggested_questions": [
                "ನನ್ನ ವಯಸ್ಸಿಗೆ ವಾರ್ಷಿಕ ವಿಟಮಿನ್ D ಮತ್ತು B12 ಪರೀಕ್ಷೆ ಅಗತ್ಯವಿದೆಯೇ?",
                "ಮುಂದಿನ 4 ವಾರಗಳಲ್ಲಿ ದೈನಂದಿನ ಹೆಜ್ಜೆಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಹೇಗೆ ಹೆಚ್ಚಿಸಬಹುದು?",
            ],
            "suggested_checks": [
                "ವಾರ್ಷಿಕ ಮೂಲಭೂತ ಪರೀಕ್ಷೆ (CBC, ಫಾಸ್ಟಿಂಗ್ ಗ್ಲೂಕೋಸ್)",
                "ಸ್ಕ್ರೀನ್ ಸಮಯ ಹೆಚ್ಚಿದ್ದರೆ ಕಣ್ಣಿನ ಪರೀಕ್ಷೆ",
            ],
        },
        "OPTIONAL_GUIDANCE": {
            "category_title": "ವೈದ್ಯರ ಸಮಾಲೋಚನೆ: ಐಚ್ಛಿಕ (ಮಾರ್ಗದರ್ಶನ ಸಹಾಯಕ)",
            "urgency_level": "ಮಧ್ಯಮ ಜೀವನಶೈಲಿ ಅಪಾಯ — ವೈದ್ಯಕೀಯ ಸಲಹೆ ಉಪಯುಕ್ತ",
            "summary": (
                "ಹೆಚ್ಚಿನ ಸ್ಕ್ರೀನ್ ಒತ್ತಡ, ಕಡಿಮೆ ನೀರು, ಕಡಿಮೆ ಹೆಜ್ಜೆಗಳು ಅಥವಾ ಗಡಿರೇಖೆಯ BMI ಅನ್ನು "
                "ನಿಯಮಿತ ಅಭ್ಯಾಸಗಳಿಂದ ಸುರಕ್ಷಿತವಾಗಿ ಸುಧಾರಿಸಬಹುದು; ವೈದ್ಯರ ಸಲಹೆ ಸಹಾಯ ಮಾಡುತ್ತದೆ."
            ),
            "doctor_help_guidance": (
                "ನೀವು ಈ ಸೌಮ್ಯವಾದ 1-ತಿಂಗಳ ಆಹಾರ ವೇಳಾಪಟ್ಟಿಯನ್ನು ಅನುಸರಿಸಬಹುದು; ವೇಗವಾದ ಮತ್ತು ಸುರಕ್ಷಿತ "
                "ಪ್ರಗತಿಗಾಗಿ ವೈದ್ಯರು ಅಥವಾ ಕ್ಲಿನಿಕಲ್ ನ್ಯೂಟ್ರಿಷನಿಸ್ಟ್ ಸಹಾಯ ಪಡೆಯಬಹುದು."
            ),
            "recommended_specialist": "ಜನರಲ್ ಫಿಸಿಶಿಯನ್ ಅಥವಾ ಕ್ಲಿನಿಕಲ್ ಡಯಟೀಷಿಯನ್",
            "suggested_questions": [
                "ನನ್ನ ಸ್ಕ್ರೀನ್ ಆಯಾಸ ಅಥವಾ ತೂಕದ ಬದಲಾವಣೆ ಥೈರಾಯ್ಡ್ ಅಥವಾ ವಿಟಮಿನ್ ಕೊರತೆಗೆ ಸಂಬಂಧಿಸಿದೆಯೇ?",
                "ಮುಂದಿನ 4 ವಾರಗಳಲ್ಲಿ ಕ್ಯಾಲೋರಿ ಮತ್ತು ಹೆಜ್ಜೆಗಳನ್ನು ಎಷ್ಟು ನಿಧಾನವಾಗಿ ಬದಲಾಯಿಸಬೇಕು?",
            ],
            "suggested_checks": [
                "ಫಾಸ್ಟಿಂಗ್ ಬ್ಲಡ್ ಗ್ಲೂಕೋಸ್ & HbA1c",
                "ಲಿಪಿಡ್ ಪ್ರೊಫೈಲ್ & ಥೈರಾಯ್ಡ್ ಪ್ಯಾನೆಲ್ (TSH)",
                "ವಿಟಮಿನ್ D & B12",
            ],
        },
        "CONSULT_REQUIRED": {
            "category_title": "ವೈದ್ಯರ ಸಮಾಲೋಚನೆ: ಕಟ್ಟುನಿಟ್ಟಿನ ಆಹಾರದ ಮೊದಲು ಕಡ್ಡಾಯ",
            "urgency_level": "ಹೆಚ್ಚಿನ ಅಪಾಯ — ವೈದ್ಯಕೀಯ ಅನುಮತಿ ಅಗತ್ಯ",
            "summary": (
                "ನಿಮ್ಮ ವಿವರಗಳಲ್ಲಿ ಹೆಚ್ಚಿನ ಅಪಾಯದ ಸೂಚಕಗಳು (ಅತಿ ಕಡಿಮೆ/ಹೆಚ್ಚು BMI, ಆರೋಗ್ಯ ಸಮಸ್ಯೆಗಳು, "
                "ಅಥವಾ ತೀವ್ರ ನಿದ್ರೆ/ಚಲನೆಯ ಕೊರತೆ) ಕಂಡುಬಂದಿವೆ. ಈ ಸ್ಥಿತಿಯಲ್ಲಿ AI ಕಠಿಣ ಡಯಟ್ ಸೂಚಿಸುವುದಿಲ್ಲ."
            ),
            "doctor_help_guidance": (
                "ದಯವಿಟ್ಟು ಯಾವುದೇ ಕಠಿಣ ಆಹಾರ ಕ್ರಮವನ್ನು ಪ್ರಾರಂಭಿಸುವ ಮೊದಲು ಅರ್ಹ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ. ಸುರಕ್ಷತೆಗಾಗಿ "
                "ಕೆಳಗೆ ಕೇವಲ ಸೌಮ್ಯ ಮೂಲಭೂತ ಅಭ್ಯಾಸಗಳನ್ನು (ನೀರು, ಮನೆ ಆಹಾರ, ಸ್ಕ್ರೀನ್ ವಿರಾಮ) ಮಾತ್ರ ನೀಡಲಾಗಿದೆ."
            ),
            "recommended_specialist": "ಜನರಲ್ ಫಿಸಿಶಿಯನ್ / ಇಂಟರ್ನಲ್ ಮೆಡಿಸಿನ್ ತಜ್ಞರು & ಕ್ಲಿನಿಕಲ್ ಡಯಟೀಷಿಯನ್",
            "suggested_questions": [
                "ನನ್ನ BMI ಮತ್ತು 1-ವಾರದ ಆಹಾರ ವರದಿಯ ಆಧಾರದ ಮೇಲೆ ಸುರಕ್ಷಿತ ಆಹಾರ ಕ್ರಮ ಯಾವುದು?",
                "ಆಹಾರ ಬದಲಾವಣೆಗೆ ಮೊದಲು ಔಷಧ ಪರಿಶೀಲನೆ ಅಥವಾ ರಕ್ತ ಪರೀಕ್ಷೆ ಅಗತ್ಯವಿದೆಯೇ?",
                "ನನ್ನ ಆರೋಗ್ಯ ಸ್ಥಿತಿಗೆ ದಿನಕ್ಕೆ ಎಷ್ಟು ಹೆಜ್ಜೆಗಳು ಮತ್ತು ಎಷ್ಟು ನೀರು ಸುರಕ್ಷಿತ?",
            ],
            "suggested_checks": [
                "CBC & ಕಾಂಪ್ರಹೆನ್ಸಿವ್ ಮೆಟಬಾಲಿಕ್ ಪ್ಯಾನೆಲ್",
                "ಫಾಸ್ಟಿಂಗ್ ಗ್ಲೂಕೋಸ್, HbA1c & ಲಿಪಿಡ್ ಪ್ರೊಫೈಲ್",
                "ಥೈರಾಯ್ಡ್ (TSH) & ರಕ್ತದೊತ್ತಡ ತಪಾಸಣೆ",
            ],
        },
        "disclaimer": (
            "ವೈದ್ಯಕೀಯ ಹಕ್ಕುತ್ಯಾಗ: ಈ AI ವರದಿಯು ಆರೋಗ್ಯ ಜಾಗೃತಿ ಮತ್ತು ಯೋಜನೆಗಾಗಿ ಮಾತ್ರ, "
            "ಇದು ವೈದ್ಯರ ರೋಗನಿರ್ಣಯ ಅಥವಾ ಚಿಕಿತ್ಸೆಗೆ ಪರ್ಯಾಯವಲ್ಲ."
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
    "ml": {
        "bmi_extreme": "BMI ({bmi}) ഉയർന്ന അപകടസാധ്യത വിഭാഗത്തിൽ ({cat}) ആണ്.",
        "bmi_borderline": "BMI ({bmi}) സാധാരണ ആരോഗ്യകരമായ പരിധിക്ക് ({cat}) പുറത്താണ്.",
        "medical_conditions": "രേഖപ്പെടുത്തിയ ആരോഗ്യ പ്രശ്നങ്ങൾ: {conds}.",
        "low_steps": "വളരെ കുറഞ്ഞ ദൈനംദിന നടത്തം ({steps} ചുവടുകൾ/ദിവസം).",
        "high_screen": "ഉയർന്ന ദൈനംദിന സ്ക്രീൻ സമയം ({hrs} മണിക്കൂർ/ദിവസം).",
        "low_water": "കുറഞ്ഞ ജലപാനം ({water} L/ദിവസം; നിർദ്ദേശിക്കുന്നത് {rec} L/ദിവസം).",
        "poor_sleep": "അപര്യാപ്തമായ അല്ലെങ്കിൽ ക്രമരഹിതമായ ഉറക്കം ({sleep} മണിക്കൂർ/ദിവസം).",
        "age_boundary": "പ്രായം ({age}) പരിഗണിച്ച് ചിട്ടയായ ഡയറ്റിന് ഡോക്ടറുടെ നിർദ്ദേശം നല്ലതാണ്.",
        "healthy_all": "BMI ({bmi}), വെള്ളം ({water} L), ചുവടുകൾ ({steps}), ഉറക്കം ({sleep} മണിക്കൂർ) എല്ലാം സന്തുലിതമാണ്.",
    },
    "te": {
        "bmi_extreme": "BMI ({bmi}) అధిక ప్రమాద విభాగంలో ({cat}) ఉంది.",
        "bmi_borderline": "BMI ({bmi}) సాధారణ ఆరోగ్యకరమైన పరిధికి ({cat}) వెలుపల ఉంది.",
        "medical_conditions": "నమోదు చేసిన ఆరోగ్య సమస్యలు: {conds}.",
        "low_steps": "చాలా తక్కువ రోజువారీ కదలిక ({steps} అడుగులు/రోజు).",
        "high_screen": "అధిక రోజువారీ స్క్రీన్ సమయం ({hrs} గంటలు/రోజు).",
        "low_water": "తక్కువ నీటి సేవనం ({water} L/రోజు vs సిఫార్సు {rec} L/రోజు).",
        "poor_sleep": "తగినంత లేని లేదా క్రమరహిత నిద్ర ({sleep} గంటలు/రోజు).",
        "age_boundary": "వయస్సు ({age}) దృష్ట్యా క్రమబద్ధమైన డైట్‌కు వైద్య పర్యవేక్షణ మంచిది.",
        "healthy_all": "BMI ({bmi}), నీరు ({water} L), అడుగులు ({steps}), నిద్ర ({sleep} గంటలు) సమతుల్యంగా ఉన్నాయి.",
    },
    "kn": {
        "bmi_extreme": "BMI ({bmi}) ಹೆಚ್ಚಿನ ಅಪಾಯದ ವ್ಯಾಪ್ತಿಯಲ್ಲಿದೆ ({cat}).",
        "bmi_borderline": "BMI ({bmi}) ಸಾಮಾನ್ಯ ಆರೋಗ್ಯಕರ ಮಿತಿಯಿಂದ ({cat}) ಹೊರಗಿದೆ.",
        "medical_conditions": "ದಾಖಲಿಸಿದ ಆರೋಗ್ಯ ಸಮಸ್ಯೆಗಳು: {conds}.",
        "low_steps": "ಬಹಳ ಕಡಿಮೆ ದೈನಂದಿನ ಚಲನೆ ({steps} ಹೆಜ್ಜೆಗಳು/ದಿನ).",
        "high_screen": "ಹೆಚ್ಚಿನ ದೈನಂದಿನ ಸ್ಕ್ರೀನ್ ಬಳಕೆ ({hrs} ಗಂಟೆಗಳು/ದಿನ).",
        "low_water": "ಕಡಿಮೆ ನೀರಿನ ಸೇವನೆ ({water} L/ದಿನ vs ಶಿಫಾರಸು {rec} L/ದಿನ).",
        "poor_sleep": "ಸಾಕಷ್ಟು ಇಲ್ಲದ ಅಥವಾ ಅನಿಯಮಿತ ನಿದ್ರೆ ({sleep} ಗಂಟೆಗಳು/ದಿನ).",
        "age_boundary": "ವಯಸ್ಸು ({age}) ಕಾರಣದಿಂದ ಕ್ರಮಬದ್ಧ ಡಯಟ್‌ಗೆ ವೈದ್ಯರ ಸಲಹೆ ಉಪಯುಕ್ತ.",
        "healthy_all": "BMI ({bmi}), ನೀರು ({water} L), ಹೆಜ್ಜೆಗಳು ({steps}), ನಿದ್ರೆ ({sleep} ಗಂಟೆಗಳು) ಸಮತೋಲನದಲ್ಲಿದೆ.",
    },
}
