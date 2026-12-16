"""Core Domain Schema Registry for Agent-Marketer system & channel settings.

Framework-agnostic definitions shared across CLI, Runtime, and Web adapters.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

SettingKind = Literal["text", "password", "select", "color_preset"]

GOOGLE_ADS_EDITOR_URL = "https://business.google.com/en-all/ad-tools/google-ads-editor/"

EXTERNAL_TOOL_LINKS: dict[str, tuple[str, str]] = {
    "google_ads_editor": ("تحميل Google Ads Editor ↗", GOOGLE_ADS_EDITOR_URL),
    "google_cloud_oauth": ("Cloud Console ↗", "https://console.cloud.google.com/apis/credentials"),
    "google_api_center": ("API Center ↗", "https://ads.google.com/aw/apicenter"),
    "meta_developers": ("Meta Developers ↗", "https://developers.facebook.com/apps/"),
    "meta_graph_explorer": ("Graph Explorer ↗", "https://developers.facebook.com/tools/explorer/"),
    "meta_business": ("Business Settings ↗", "https://business.facebook.com/settings/"),
    "gemini_key": ("Gemini Key ↗", "https://aistudio.google.com/apikey"),
    "openai_keys": ("OpenAI Keys ↗", "https://platform.openai.com/api-keys"),
    "serper_key": ("Serper API ↗", "https://serper.dev/api-key"),
    "tavily_key": ("Tavily API ↗", "https://app.tavily.com/home"),
    "pipeboard": ("Pipeboard Ads ↗", "https://pipeboard.co"),
    "adspirer": ("Adspirer Analytics ↗", "https://adspirer.com"),
}

ACCENT_COLOR_VARIANTS: dict[str, tuple[str, str, str]] = {
    "#dc2626": ("#dc2626", "#fef2f2", "#b91c1c"),
    "#2563eb": ("#2563eb", "#eff6ff", "#1d4ed8"),
    "#059669": ("#059669", "#ecfdf5", "#047857"),
    "#7c3aed": ("#7c3aed", "#f5f3ff", "#6d28d9"),
}


@dataclass(frozen=True)
class SettingSpec:
    """Single configuration key contract."""

    key: str
    label: str
    category: str
    is_secret: bool = False
    kind: SettingKind = "text"
    default: str = ""
    hint: str = ""
    options: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class SettingGroup:
    """Bounded context for a group of related settings."""

    id: str
    title: str
    subtitle: str
    specs: tuple[SettingSpec, ...]
    guide_steps: tuple[str, ...] = ()
    link_keys: tuple[str, ...] = ()


GENERAL_SETTING_SPECS: tuple[SettingSpec, ...] = (
    SettingSpec("APP_NAME", "اسم التطبيق", "general", default="Agent-Marketer", hint="يظهر في الشريط الجانبي وعنوان المتصفح"),
    SettingSpec("AGENCY_NAME", "اسم الوكالة", "general", default="Alwkala", hint="يظهر في التذييل وتقارير العملاء"),
    SettingSpec("APP_LOGO_URL", "رابط الشعار", "general", hint="رابط PNG/SVG أو مسار محلي مثل /static/logos/meta.svg"),
    SettingSpec(
        "APP_LOCALE",
        "اللغة الافتراضية",
        "general",
        kind="select",
        default="ar",
        hint="لغة الواجهة الافتراضية عند الفتح الأول",
        options=(("ar", "العربية (RTL)"), ("en", "English (LTR)")),
    ),
    SettingSpec(
        "APP_THEME",
        "المظهر الافتراضي",
        "general",
        kind="select",
        default="light",
        hint="المظهر الافتراضي للواجهة",
        options=(("light", "نهاري (Light)"), ("dark", "ليلي (Dark)")),
    ),
    SettingSpec(
        "APP_ACCENT_COLOR",
        "اللون الرئيسي",
        "general",
        kind="color_preset",
        default="#dc2626",
        hint="لون الهوية للأزرار والعناصر النشطة",
        options=(
            ("#dc2626", "أحمر القاهرة (#dc2626)"),
            ("#2563eb", "أزرق ملكي (#2563eb)"),
            ("#059669", "أخضر زمردي (#059669)"),
            ("#7c3aed", "بنفسجي (#7c3aed)"),
        ),
    ),
    SettingSpec("OAUTH_BRIDGE_BASE_URL", "رابط جسر OAuth (HTTPS)", "general", hint="رابط وسيط HTTPS لإتمام OAuth عند التشغيل المحلي"),
)

AI_SETTING_SPECS: tuple[SettingSpec, ...] = (
    SettingSpec("AI_PROVIDER_ORDER", "أولوية مزودي AI", "ai", default="gemini,openai,llamacpp", hint="ترتيب الانتقال التلقائي مفصولاً بفاصلة"),
    SettingSpec("GEMINI_API_KEY", "Gemini API Key", "ai", is_secret=True, kind="password", hint="مفتاح Google AI Studio"),
    SettingSpec("AI_GEMINI_MODEL", "نموذج Gemini", "ai", default="gemini-2.5-flash", hint="مثال: gemini-2.5-flash أو gemini-2.5-pro"),
    SettingSpec("OPENAI_API_KEY", "OpenAI API Key", "ai", is_secret=True, kind="password", hint="مفتاح OpenAI API"),
    SettingSpec("AI_OPENAI_MODEL", "نموذج OpenAI", "ai", default="gpt-4o-mini", hint="مثال: gpt-4o-mini أو gpt-4.1"),
    SettingSpec("LLAMA_CPP_BASE_URL", "llama.cpp Base URL", "ai", default="http://127.0.0.1:8317/v1", hint="نقطة اتصال النموذج المحلي المتوافقة مع OpenAI"),
    SettingSpec("LLAMA_CPP_MODEL", "نموذج llama.cpp", "ai", hint="معرف النموذج المحلي المحمّل على الخادم"),
)

INTEGRATION_SETTING_SPECS: tuple[SettingSpec, ...] = (
    SettingSpec("SERPER_API_KEY", "Serper API Key", "integrations", is_secret=True, kind="password", hint="بحث Google SERP لاكتشاف العملاء المحتملين"),
    SettingSpec("TAVILY_API_KEY", "Tavily API Key", "integrations", is_secret=True, kind="password", hint="بحث ذكي وإثراء بيانات الشركات"),
    SettingSpec("PIPEBOARD_API_TOKEN", "Pipeboard API Token", "integrations", is_secret=True, kind="password", hint="جسر MCP لإدارة حملات Google وMeta وغيرها"),
    SettingSpec("ADSPIRER_API_KEY", "Adspirer Analytics Key", "integrations", is_secret=True, kind="password", hint="تحليلات الأداء والإسناد للقراءة فقط"),
)

GOOGLE_SETTING_SPECS: tuple[SettingSpec, ...] = (
    SettingSpec("GOOGLE_ADS_DEVELOPER_TOKEN", "Developer Token", "google_ads", is_secret=True, kind="password", hint="رمز المطور من Google Ads API Center"),
    SettingSpec("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "Login Customer ID (MCC)", "google_ads", hint="معرف الحساب الإداري بدون شرطات"),
    SettingSpec("GOOGLE_ADS_CLIENT_ID", "OAuth Client ID", "google_ads", hint="معرف عميل OAuth من Google Cloud"),
    SettingSpec("GOOGLE_ADS_CLIENT_SECRET", "OAuth Client Secret", "google_ads", is_secret=True, kind="password", hint="سر عميل OAuth"),
    SettingSpec("GOOGLE_ADS_REDIRECT_URI", "OAuth Redirect URI", "google_ads", hint="عنوان العودة المسجل في Cloud Console"),
    SettingSpec("GOOGLE_ADS_REFRESH_TOKEN", "OAuth Refresh Token", "google_ads", is_secret=True, kind="password", hint="يُملأ تلقائياً بعد الربط عبر OAuth"),
    SettingSpec("GOOGLE_ADS_ACCESS_TOKEN", "Access Token (احتياط)", "google_ads", is_secret=True, kind="password", hint="اختياري — يُجدد تلقائياً"),
)

META_SETTING_SPECS: tuple[SettingSpec, ...] = (
    SettingSpec("META_APP_ID", "App ID", "meta", hint="معرف التطبيق من Meta Developers"),
    SettingSpec("META_APP_SECRET", "App Secret", "meta", is_secret=True, kind="password", hint="السر الخاص بتطبيق Meta"),
    SettingSpec("META_REDIRECT_URI", "OAuth Redirect URI", "meta", hint="رابط إعادة التوجيه بعد تسجيل الدخول"),
    SettingSpec("META_DEFAULT_BUSINESS_ID", "Default Business ID", "meta", hint="معرف محفظة الأعمال الافتراضي للمزامنة"),
)

SETTING_GROUPS: dict[str, SettingGroup] = {
    "general": SettingGroup(
        id="general",
        title="إعدادات التطبيق العامة",
        subtitle="تخصيص الهوية والشعار واللغة والمظهر وجسر OAuth",
        specs=GENERAL_SETTING_SPECS,
        guide_steps=(
            "حدّد اسم التطبيق والوكالة والشعار ليظهر في الشريط الجانبي والتقارير.",
            "اختر اللغة الافتراضية والمظهر واللون الرئيسي للواجهة.",
            "أضف رابط جسر OAuth (HTTPS) فقط عند التشغيل خلف وسيط خارجي.",
        ),
    ),
    "ai": SettingGroup(
        id="ai",
        title="النماذج والمزودون",
        subtitle="إدارة مفاتيح LLM، أولوية الانتقال التلقائي، وصحة المزودين",
        specs=AI_SETTING_SPECS,
        guide_steps=(
            "أدخل مفتاحاً واحداً على الأقل (Gemini أو OpenAI) أو شغّل خادم llama.cpp محلياً.",
            "اضبط أولوية المزودين لتفعيل الانتقال التلقائي عند تعطل المزود الأساسي.",
            "اضغط «اختبار AI» للتحقق من الاستجابة وفحص حالة الدائرة.",
        ),
        link_keys=("gemini_key", "openai_keys"),
    ),
    "integrations": SettingGroup(
        id="integrations",
        title="التكاملات والأدوات الخارجية",
        subtitle="مفاتيح البحث (Serper / Tavily) وجسور التحليلات (Pipeboard / Adspirer)",
        specs=INTEGRATION_SETTING_SPECS,
        guide_steps=(
            "أضف Serper وTavily لتفعيل اكتشاف العملاء وإثراء بيانات السوق.",
            "اربط Pipeboard أو Adspirer عبر MCP أو أدخل المفاتيح المخصصة هنا.",
        ),
        link_keys=("serper_key", "tavily_key", "pipeboard", "adspirer"),
    ),
    "google": SettingGroup(
        id="google",
        title="ربط Google Ads",
        subtitle="OAuth 2.0، رمز المطور، ومزامنة الحسابات المتاحة",
        specs=GOOGLE_SETTING_SPECS,
        guide_steps=(
            "أنشئ OAuth Client ID & Secret من Cloud Console وأضف Redirect URI.",
            "أدخل Developer Token من Google Ads API Center (يعمل وضع Test مع حسابات الاختبار).",
            "اضغط «ربط عبر OAuth» ثم «مزامنة الحسابات»، أو استخدم Google Ads Editor للعمل دون قيود.",
        ),
        link_keys=("google_cloud_oauth", "google_api_center", "google_ads_editor"),
    ),
    "meta": SettingGroup(
        id="meta",
        title="ربط Meta Ads",
        subtitle="ربط Business App، Graph API v21.0، ومزامنة المحفظة",
        specs=META_SETTING_SPECS,
        guide_steps=(
            "احصل على App ID وApp Secret من لوحة Meta Developers.",
            "أضف Redirect URI ضمن إعدادات Facebook Login.",
            "اضغط «ربط عبر OAuth» لتوليد توكن ممتد الصلاحية تلقائياً.",
        ),
        link_keys=("meta_developers", "meta_graph_explorer", "meta_business"),
    ),
}

VALID_TABS: tuple[str, ...] = ("general", "ai", "integrations", "google", "meta", "doctor")
TAB_ALIASES: dict[str, str] = {"runtime": "ai"}
ALL_SPECS: tuple[SettingSpec, ...] = (
    GENERAL_SETTING_SPECS
    + AI_SETTING_SPECS
    + INTEGRATION_SETTING_SPECS
    + GOOGLE_SETTING_SPECS
    + META_SETTING_SPECS
)
SPEC_BY_KEY: dict[str, SettingSpec] = {s.key: s for s in ALL_SPECS}
ALL_RUNTIME_SYNC_KEYS: tuple[str, ...] = tuple(
    s.key for s in (GENERAL_SETTING_SPECS + AI_SETTING_SPECS + INTEGRATION_SETTING_SPECS)
)


def normalize_tab(tab: str) -> str:
    """Resolve legacy tab aliases to a valid canonical tab ID."""
    resolved = TAB_ALIASES.get(tab, tab)
    return resolved if resolved in VALID_TABS else "general"
