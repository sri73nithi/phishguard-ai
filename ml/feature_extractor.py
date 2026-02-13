import re
from urllib.parse import urlparse, parse_qs
import tldextract
import math
from collections import Counter

# Known legitimate domains (stricter matching)
SAFE_DOMAINS = {
    "google.com", "github.com", "amazon.com", "microsoft.com",
    "facebook.com", "apple.com", "linkedin.com", "stackoverflow.com",
    "youtube.com", "twitter.com", "instagram.com", "reddit.com",
    "wikipedia.org", "paypal.com", "ebay.com"
}

# Common phishing TLDs
SUSPICIOUS_TLDS = {
    "xyz", "tk", "top", "club", "info", "online", "site", "buzz",
    "work", "gq", "ml", "ga", "cf", "pw"
}

# Suspicious keywords often found in phishing URLs
SUSPICIOUS_KEYWORDS = [
    "verify", "account", "update", "secure", "banking", "login",
    "signin", "confirm", "suspend", "restricted", "alert", "unlock",
    "validation", "authentication", "credential", "webscr", "paypal",
    "ebay", "amazon", "microsoft", "apple", "google", "free", "bonus",
    "prize", "winner", "claim", "urgent", "suspended"
]

def calculate_entropy(text):
    """Calculate Shannon entropy of a string"""
    if not text:
        return 0
    
    counter = Counter(text)
    length = len(text)
    entropy = -sum((count/length) * math.log2(count/length) for count in counter.values())
    return entropy

def has_ip(url):
    """Check if URL contains IP address"""
    pattern = r"\b\d{1,3}(?:\.\d{1,3}){3}\b"
    return 1 if re.search(pattern, url) else 0

def count_suspicious_keywords(url):
    """Count how many suspicious keywords appear in the URL"""
    url_lower = url.lower()
    count = sum(1 for keyword in SUSPICIOUS_KEYWORDS if keyword in url_lower)
    return min(count, 5)  # Cap at 5 to prevent outliers

def is_safe_domain_strict(domain):
    """Strict domain matching - must be exact or proper subdomain"""
    domain = domain.lower().strip()
    
    # Direct match
    if domain in SAFE_DOMAINS:
        return 1
    
    # Check if it's a proper subdomain (e.g., mail.google.com)
    for safe_domain in SAFE_DOMAINS:
        if domain.endswith('.' + safe_domain):
            return 1
    
    return 0

def count_special_chars(url, chars):
    """Count occurrences of special characters"""
    return sum(url.count(c) for c in chars)

def extract_features(url):
    """Extract comprehensive features from URL"""
    
    # Normalize URL
    if not url.startswith("http"):
        url = "http://" + url
    
    try:
        parsed = urlparse(url)
    except:
        # If URL parsing fails, return default features
        return get_default_features()
    
    domain = parsed.netloc.lower()
    path = parsed.path
    query = parsed.query
    
    # Extract TLD information
    ext = tldextract.extract(url)
    tld = ext.suffix.lower()
    subdomain = ext.subdomain.lower()
    registered_domain = ext.registered_domain.lower()
    
    features = {}
    
    # ===== LENGTH FEATURES =====
    features["url_length"] = len(url)
    features["hostname_length"] = len(domain)
    features["path_length"] = len(path)
    features["query_length"] = len(query)
    features["tld_length"] = len(tld)
    
    # ===== CHARACTER COUNT FEATURES =====
    features["num_dots"] = url.count(".")
    features["num_hyphens"] = url.count("-")
    features["num_underscores"] = url.count("_")
    features["num_slashes"] = url.count("/")
    features["num_at"] = url.count("@")
    features["num_qmark"] = url.count("?")
    features["num_ampersand"] = url.count("&")
    features["num_percent"] = url.count("%")
    features["num_equals"] = url.count("=")
    features["num_digits"] = sum(c.isdigit() for c in url)
    
    # ===== SECURITY INDICATORS =====
    features["has_ip"] = has_ip(url)
    features["is_https"] = 1 if parsed.scheme == "https" else 0
    features["has_port"] = 1 if parsed.port else 0
    
    # ===== DOMAIN ANALYSIS =====
    features["subdomain_count"] = len(subdomain.split('.')) if subdomain else 0
    features["suspicious_tld"] = 1 if tld in SUSPICIOUS_TLDS else 0
    features["known_safe_domain"] = is_safe_domain_strict(domain)
    
    # ===== SUSPICIOUS PATTERNS =====
    features["suspicious_keywords"] = count_suspicious_keywords(url)
    features["has_double_slash"] = 1 if "//" in path else 0
    
    # Check for typosquatting patterns (repeated characters)
    features["has_repeated_chars"] = 1 if re.search(r'(.)\1{2,}', domain) else 0
    
    # Check for mixed case in domain (unusual)
    features["mixed_case_domain"] = 1 if any(c.isupper() for c in parsed.netloc) else 0
    
    # ===== ENTROPY MEASURES =====
    features["url_entropy"] = calculate_entropy(url)
    features["hostname_entropy"] = calculate_entropy(domain)
    features["path_entropy"] = calculate_entropy(path) if path else 0
    
    # ===== RATIO FEATURES =====
    total_chars = len(url)
    if total_chars > 0:
        features["digit_ratio"] = features["num_digits"] / total_chars
        features["special_char_ratio"] = count_special_chars(url, "!@#$%^&*()") / total_chars
    else:
        features["digit_ratio"] = 0
        features["special_char_ratio"] = 0
    
    # Ratio of digits to letters
    letters = sum(c.isalpha() for c in url)
    features["digit_letter_ratio"] = features["num_digits"] / letters if letters > 0 else 0
    
    # ===== QUERY STRING ANALYSIS =====
    if query:
        query_params = parse_qs(query)
        features["num_query_params"] = len(query_params)
        features["longest_query_value"] = max((len(str(v)) for v in query_params.values()), default=0)
    else:
        features["num_query_params"] = 0
        features["longest_query_value"] = 0
    
    # ===== PATH ANALYSIS =====
    path_parts = [p for p in path.split('/') if p]
    features["path_depth"] = len(path_parts)
    features["longest_path_segment"] = max((len(p) for p in path_parts), default=0)
    
    # ===== ADVANCED PATTERNS =====
    # Check for misleading characters
    features["has_misleading_char"] = 1 if re.search(r'[а-яА-Я]', domain) else 0  # Cyrillic
    
    # Check for excessive subdomain depth (e.g., a.b.c.d.example.com)
    features["excessive_subdomains"] = 1 if features["subdomain_count"] > 3 else 0
    
    # Check for shortening service patterns
    shortening_patterns = ['bit.ly', 'tinyurl', 'goo.gl', 't.co', 'ow.ly']
    features["is_shortened"] = 1 if any(pattern in domain for pattern in shortening_patterns) else 0
    
    return features

def get_default_features():
    """Return default feature values for invalid URLs"""
    return {
        "url_length": 0, "hostname_length": 0, "path_length": 0,
        "query_length": 0, "tld_length": 0, "num_dots": 0,
        "num_hyphens": 0, "num_underscores": 0, "num_slashes": 0,
        "num_at": 0, "num_qmark": 0, "num_ampersand": 0,
        "num_percent": 0, "num_equals": 0, "num_digits": 0,
        "has_ip": 0, "is_https": 0, "has_port": 0,
        "subdomain_count": 0, "suspicious_tld": 0, "known_safe_domain": 0,
        "suspicious_keywords": 0, "has_double_slash": 0,
        "has_repeated_chars": 0, "mixed_case_domain": 0,
        "url_entropy": 0, "hostname_entropy": 0, "path_entropy": 0,
        "digit_ratio": 0, "special_char_ratio": 0, "digit_letter_ratio": 0,
        "num_query_params": 0, "longest_query_value": 0,
        "path_depth": 0, "longest_path_segment": 0,
        "has_misleading_char": 0, "excessive_subdomains": 0, "is_shortened": 0
    }

def get_feature_vector(url):
    """Convert features dict to ordered list for model"""
    f = extract_features(url)
    
    # Define consistent feature order
    order = [
        "url_length", "hostname_length", "path_length", "query_length", "tld_length",
        "num_dots", "num_hyphens", "num_underscores", "num_slashes",
        "num_at", "num_qmark", "num_ampersand", "num_percent", "num_equals", "num_digits",
        "has_ip", "is_https", "has_port",
        "subdomain_count", "suspicious_tld", "known_safe_domain",
        "suspicious_keywords", "has_double_slash", "has_repeated_chars", "mixed_case_domain",
        "url_entropy", "hostname_entropy", "path_entropy",
        "digit_ratio", "special_char_ratio", "digit_letter_ratio",
        "num_query_params", "longest_query_value",
        "path_depth", "longest_path_segment",
        "has_misleading_char", "excessive_subdomains", "is_shortened"
    ]
    
    return [f[k] for k in order]

if __name__ == "__main__":
    # Test with various URLs
    test_urls = [
        "https://github.com/login",
        "https://google.com",
        "http://google-security-login.xyz/verify",
        "http://192.168.1.5/login",
        "https://accounts-google.com-verify.tk/signin",
        "https://paypal-secure.verify-account.info"
    ]
    
    print("=" * 80)
    print("FEATURE EXTRACTION TEST")
    print("=" * 80)
    
    for url in test_urls:
        print(f"\nURL: {url}")
        features = extract_features(url)
        print(f"Total features: {len(features)}")
        print(f"Suspicious keywords: {features['suspicious_keywords']}")
        print(f"Known safe domain: {features['known_safe_domain']}")
        print(f"URL entropy: {features['url_entropy']:.2f}")
        print(f"Feature vector length: {len(get_feature_vector(url))}")