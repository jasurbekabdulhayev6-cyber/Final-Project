import json
import os
import re
from deep_translator import GoogleTranslator

CACHE_PATH = os.path.join("data", "processed", "name_translation_cache.json")

EXACT_COMPANY_MAP = {
    "005930": "Samsung Electronics",
    "005935": "Samsung Electronics (Pref.)",
    "000660": "SK Hynix",
    "373220": "LG Energy Solution",
    "207940": "Samsung Biologics",
    "005380": "Hyundai Motor",
    "000270": "Kia",
    "068270": "Celltrion",
    "005490": "POSCO Holdings",
    "035420": "NAVER",
    "035720": "Kakao",
    "051910": "LG Chem",
    "006400": "Samsung SDI",
    "028260": "Samsung C&T",
    "105560": "KB Financial Group",
    "055550": "Shinhan Financial Group",
    "086790": "Hana Financial Group",
    "316140": "Woori Financial Group",
    "012330": "Hyundai Mobis",
    "066570": "LG Electronics",
    "003550": "LG Corp",
    "034730": "SK Inc.",
    "096770": "SK Innovation",
    "017670": "SK Telecom",
    "030200": "KT Corp",
    "032640": "LG Uplus",
    "015760": "KEPCO",
    "033780": "KT&G",
    "009150": "Samsung Electro-Mechanics",
    "018260": "Samsung SDS",
    "032830": "Samsung Life Insurance",
    "000810": "Samsung Fire & Marine Insurance",
    "010130": "Korea Zinc",
    "003670": "POSCO Future M",
    "247540": "EcoPro BM",
    "086520": "EcoPro",
    "196170": "Alteogen",
    "042700": "Hanmi Semiconductor",
    "012450": "Hanwha Aerospace",
    "329180": "HD Hyundai Heavy Industries",
    "009540": "HD Korea Shipbuilding & Offshore Engineering",
    "267260": "HD Hyundai Electric",
    "259960": "Krafton",
    "352820": "HYBE",
    "036570": "NCSoft",
    "251270": "Netmarble",
    "090430": "Amorepacific",
    "051900": "LG H&H",
    "003490": "Korean Air",
    "011200": "HMM",
    "000720": "Hyundai E&C",
    "028050": "Samsung E&A",
    "095570": "AJ Networks",
    "006840": "AK Holdings",
    "027410": "BGF",
    "282330": "BGF Retail",
    "138930": "BNK Financial Group",
    "001460": "BYC",
    "001465": "BYC (Pref.)",
    "079160": "CJ CGV",
}

SECTOR_MAP = {
    "반도체": "Semiconductors",
    "반도체와반도체장비": "Semiconductors and Semiconductor Equipment",
    "2차전지": "Secondary Batteries",
    "자동차": "Automobiles",
    "자동차부품": "Auto Parts",
    "은행": "Banks",
    "증권": "Securities",
    "보험": "Insurance",
    "제약": "Pharmaceuticals",
    "바이오": "Biotechnology",
    "생물공학": "Biotechnology",
    "화학": "Chemicals",
    "철강": "Steel",
    "조선": "Shipbuilding",
    "항공": "Airlines",
    "건설": "Construction",
    "유통": "Retail",
    "백화점과일반상점": "Department Stores and General Retail",
    "음식료": "Food and Beverages",
    "식품": "Food Products",
    "음료": "Beverages",
    "화장품": "Cosmetics",
    "미디어": "Media and Entertainment",
    "방송과엔터테인먼트": "Broadcasting and Entertainment",
    "게임": "Gaming",
    "게임엔터테인먼트": "Gaming and Entertainment",
    "소프트웨어": "Software",
    "IT서비스": "IT Services",
    "통신": "Telecommunications",
    "무선통신서비스": "Wireless Telecom Services",
    "에너지": "Energy",
    "유틸리티": "Utilities",
    "전력": "Electric Utilities",
    "가스유틸리티": "Gas Utilities",
    "지주회사": "Holding Companies",
    "복합기업": "Conglomerates",
    "기계": "Machinery",
    "전기장비": "Electrical Equipment",
    "전자장비와기기": "Electronic Equipment and Instruments",
    "디스플레이패널": "Display Panels",
    "핸드셋": "Handsets",
    "해운사": "Marine Shipping",
    "육상운송": "Ground Transportation",
    "항공화물운송과물류": "Air Freight and Logistics",
    "호텔,레스토랑,레저": "Hotels, Restaurants and Leisure",
    "섬유,의류,신발,호화품": "Textiles, Apparel and Luxury Goods",
    "건강관리장비와용품": "Healthcare Equipment and Supplies",
    "건강관리업체및서비스": "Healthcare Providers and Services",
    "부동산": "Real Estate",
    "상업서비스와공급품": "Commercial Services and Supplies",
    "건축자재": "Building Materials",
    "건축제품": "Building Products",
    "비철금속": "Non-Ferrous Metals",
    "종이와목재": "Paper and Forest Products",
    "포장재": "Packaging",
    "가정용기기와용품": "Household Appliances and Durables",
    "교육서비스": "Educational Services",
    "다각화된소비자서비스": "Diversified Consumer Services",
    "인터넷과카탈로그소매": "Internet and Catalog Retail",
    "창업투자": "Venture Capital",
    "기타금융": "Other Financials",
    "카드": "Credit Cards",
    "소비자금융": "Consumer Finance",
    "우주항공과국방": "Aerospace and Defense",
    "석유와가스": "Oil and Gas",
}

_INITIALS = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
_MEDIALS = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
_FINALS = ["", "k", "k", "ks", "n", "nj", "nh", "t", "l", "lg", "lm", "lb", "ls", "lt", "lp", "lh", "m", "p", "ps", "t", "t", "ng", "t", "t", "k", "t", "p", "h"]

_CACHE = None


def _load_cache() -> dict:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                _CACHE = json.load(f)
                return _CACHE
        except Exception:
            pass
    _CACHE = {}
    return _CACHE


def _save_cache() -> None:
    if _CACHE is None:
        return
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(_CACHE, f, ensure_ascii=False, indent=2)


def _has_hangul(text: str) -> bool:
    return bool(re.search(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]", text or ""))


def _romanize_hangul(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            idx = code - 0xAC00
            ini = idx // 588
            med = (idx % 588) // 28
            fin = idx % 28
            out.append(_INITIALS[ini] + _MEDIALS[med] + _FINALS[fin])
        elif not _has_hangul(ch):
            out.append(ch)
    res = "".join(out)
    return " ".join(w.capitalize() for w in res.split())


def _clean_en(text: str, stock_code: str = "") -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if _has_hangul(text):
        text = _romanize_hangul(text)
    text = re.sub(r"[^\x20-\x7E]", "", text).strip()
    if not text:
        return f"Company {stock_code}" if stock_code else "Unknown"
    return text


def to_english_name(raw_name: str, stock_code: str = "") -> str:
    code = str(stock_code or "").strip().zfill(6) if str(stock_code or "").strip().isdigit() else str(stock_code or "").strip()
    if code in EXACT_COMPANY_MAP:
        return EXACT_COMPANY_MAP[code]

    name = re.sub(r"\s+", " ", (raw_name or "")).strip()
    if name and not _has_hangul(name) and "?" not in name and "\ufffd" not in name:
        return _clean_en(name, code)

    cache = _load_cache()
    key = f"name::{name}::{code}"
    if key in cache and not _has_hangul(cache[key]):
        return cache[key]

    translated = ""
    if name and _has_hangul(name):
        try:
            res = GoogleTranslator(source="ko", target="en").translate(name)
            if res:
                translated = res
        except Exception:
            translated = ""

    if not translated or _has_hangul(translated):
        translated = _romanize_hangul(name) if name else ""

    final_name = _clean_en(translated, code)
    cache[key] = final_name
    _save_cache()
    return final_name


def to_english_sector(raw_sector: str) -> str:
    sec = re.sub(r"\s+", " ", (raw_sector or "")).strip()
    if not sec:
        return "Unspecified"
    compact = sec.replace(" ", "")
    if compact in SECTOR_MAP:
        return SECTOR_MAP[compact]
    if sec in SECTOR_MAP:
        return SECTOR_MAP[sec]

    if not _has_hangul(sec) and "?" not in sec and "\ufffd" not in sec:
        return _clean_en(sec)

    cache = _load_cache()
    key = f"sector::{sec}"
    if key in cache and not _has_hangul(cache[key]):
        return cache[key]

    translated = ""
    if _has_hangul(sec):
        try:
            res = GoogleTranslator(source="ko", target="en").translate(sec)
            if res:
                translated = res
        except Exception:
            translated = ""

    if not translated or _has_hangul(translated):
        translated = _romanize_hangul(sec)

    final_sec = _clean_en(translated)
    if final_sec == "Unknown":
        final_sec = "Other Sector"
    cache[key] = final_sec
    _save_cache()
    return final_sec
