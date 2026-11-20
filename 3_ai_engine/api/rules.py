"""Deterministic signature rules for textbook web attack patterns.

The rules run before the ML model. They are intentionally conservative:
anything that does not match falls through to the ML model. A rule hit is a
pattern match, not a probability.
"""
import json
import re
from dataclasses import dataclass
from typing import Iterator, List, Optional
from urllib.parse import unquote_plus

MAX_SCAN_CHARS = 8192

_CMD = (
    r"(?:cat|ls|id|whoami|pwd|uname|hostname|ifconfig|ipconfig|netstat|printenv|env"
    r"|wget|curl|nc|ncat|netcat|nslookup|bash|sh|zsh|python[23]?|perl|ruby|powershell"
    r"|echo|sleep|ping|head|tail|rm|chmod|chown|kill|ps|touch|busybox|socat|telnet)"
)
_SEP = r"(?:;|&&|\|\|?|&|`|\n|\r)"
_END = r"(?=[\s;|&)`<>$]|$)"

# Order matters: the first matching attack type wins.
_RULE_SOURCES = (
    # Command injection first: "; cat /etc/passwd" is CmdI, not path traversal.
    ("CmdI", "cmdi_separator_command", _SEP + r"\s*" + _CMD + _END),
    ("CmdI", "cmdi_substitution", r"\$\(\s*" + _CMD + _END),
    ("CmdI", "cmdi_ifs", r"\$\{?IFS\b"),
    ("CmdI", "cmdi_shell_path", r"/bin/(?:ba|z|k)?sh\b|cmd\.exe|/dev/tcp/"),
    ("CmdI", "cmdi_read_sensitive_file",
     r"\b(?:cat|head|tail|less|more|type|strings|nl|tac)\s+(?:-\S+\s+)*"
     r"(?:/(?:etc|proc|root|var)/|[a-z]:[/\\]+(?:(?:windows|winnt)\b|boot\.ini\b))"),
    ("CmdI", "cmdi_php_exec", r"\b(?:system|passthru|shell_exec|popen|proc_open)\s*\("),
    ("CmdI", "cmdi_php_eval_exec", r"\b(?:exec|eval|assert)\s*\(\s*['\"$]|\bphpinfo\s*\("),
    ("CmdI", "cmdi_unix_bin_path",
     r"(?<![\w.\-])/(?:usr/)?s?bin/(?:id|ls|cat|whoami|uname|pwd|wget|curl|nc|ncat|bash|sh)\b"),
    ("CmdI", "cmdi_windows_cmd",
     r"\bnet\s+(?:user|localgroup)\b.*\s/(?:add|delete)\b|\bdir\s+[a-z]:[/\\]"),
    ("CmdI", "cmdi_windows_builtin",
     _SEP + r"\s*(?:netsh\b|net\s+(?:view|use|user|start|stop|share)\b|systeminfo\b"
     r"|tasklist\b|taskkill\b|ipconfig\b|dir\b|type\s+%)"),
    ("CmdI", "cmdi_echo_webshell", r"\becho\b.*>\s*\S+\.(?:php|jsp|asp|sh)\b"),
    # SQL injection
    ("SQLi", "sqli_union_select",
     r"\bunion\b(?:\s|\+|/\*.*?\*/)+(?:all\b(?:\s|\+|/\*.*?\*/)+)?select\b"),
    ("SQLi", "sqli_quote_boolean",
     r'[\'")]\s*(?:or|and|\|\||&&)[\s(\'"]*\w+[\s\'")]*(?:=|<>|<|>|\blike\b)'),
    ("SQLi", "sqli_empty_string_tautology", r'[\'"]\s*(?:or|and)\s*[\'"]{2}\s*='),
    ("SQLi", "sqli_where_tautology", r"\b(?:where|having)\s+(\d+)\s*=\s*\1\b"),
    ("SQLi", "sqli_case_when", r"\bcase\s+when\b[^;]*\bthen\b"),
    ("SQLi", "sqli_subselect", r"\(\s*select\s*\(|\(\s*select\s+\d+\s+from\s*\("),
    ("SQLi", "sqli_select_count", r"\bselect\s+count\s*\(\s*\*?\s*\)\s*from\b"),
    ("SQLi", "sqli_blind_extract",
     r"\b(?:ascii|ord|length)\s*\(\s*(?:substr(?:ing)?|mid)\s*\("
     r"|\b(?:substr(?:ing)?|mid)\s*\(\s*\(\s*select\b"),
    ("SQLi", "sqli_group_by_probe",
     r"['\")]\s*group\s+by\s+\d+|\bgroup\s+by\s+\d+\s*(?:--|#|/\*)"),
    ("SQLi", "sqli_quote_bool_keyword", r"['\")]\s*(?:or|and)\s+(?:true|false)\b"),
    ("SQLi", "sqli_order_by_probe",
     r"['\")]\s*order\s+by\s+\d+|\border\s+by\s+\d+\s*(?:--|#|/\*)"),
    ("SQLi", "sqli_probe_funcs",
     r"\b(?:iif|elt)\s*\(\s*\d+\s*=\s*\d+|\b(?:or|and)\s*\(+\s*\d+\s*=\s*\d+\s*\)"),
    ("SQLi", "sqli_dual_exp", r"\bfrom\s+dual\b|\bexp\s*\(\s*~"),
    ("SQLi", "sqli_numeric_tautology", r"\b(?:or|and)\s+(\d+)\s*=\s*\1\b"),
    ("SQLi", "sqli_comment_after_quote", r'[\'"]\s*(?:--|/\*|#(?=\s|$))'),
    ("SQLi", "sqli_stacked_query",
     r";\s*(?:drop\s+(?:table|database)|delete\s+from|insert\s+into"
     r"|update\s+\w+\s+set|truncate\s+table|alter\s+table|shutdown\b"
     r"|exec(?:ute)?\s|select\s+.+\bfrom\b)"),
    ("SQLi", "sqli_time_based",
     r"\b(?:sleep\s*\(\s*\d+|pg_sleep\s*\(|benchmark\s*\(|waitfor\s+delay)"),
    ("SQLi", "sqli_metadata",
     r"\binformation_schema\b|\bsqlite_master\b|@@version\b"
     r"|\b(?:extractvalue|updatexml|load_file)\s*\(|\binto\s+(?:out|dump)file\b"),
    # Cross-site scripting
    ("XSS", "xss_script_tag", r"<\s*/?\s*script\b"),
    ("XSS", "xss_event_handler", r'<[^>]*[\s/"\'`]on[a-z]{3,20}\s*='),
    ("XSS", "xss_javascript_uri", r"\bjavascript\s*:\s*[\w.$]*\s*\("),
    ("XSS", "xss_embed_tag", r"<\s*(?:iframe|object|embed)\b"),
    ("XSS", "xss_js_call",
     r"['\"]\s*[-+;]\s*(?:alert|prompt|confirm)\s*\("
     r"|\b(?:alert|prompt|confirm)\s*\(\s*(?:\d+|document\.\w+|window\.\w+)\s*\)"),
    ("XSS", "xss_legacy_vectors",
     r"\bdynsrc\s*=|\bjav[\s&#;x0-9a-f]+ascript\s*:|\bbehaviou?r\s*:\s*url\s*\("
     r"|charset\s*=\s*utf-7|\bjavascript\s*:\s*(?:document|window|alert|eval)\b"),
    # Path traversal
    ("PathTraversal", "pt_dotdot", r"\.\.[/\\]|\.\.;/|\.\.(?:2f|5c)|(?:Li4v){2,}"),
    ("PathTraversal", "pt_unix_sensitive",
     r"(?<![\w.\-])/(?:etc/(?:passwd|shadow|group|gshadow|hosts|hostname|issue"
     r"|os-release|fstab|sudoers)\b|proc/self/\w+|var/log/\w+|root/\.\w+)"),
    ("PathTraversal", "pt_windows_sensitive",
     r"\b[a-z]:[/\\]+(?:windows|winnt)\b|\b(?:boot|win)\.ini\b"),
    ("PathTraversal", "pt_file_uri", r"\bfile:/{2,3}\w"),
    ("PathTraversal", "pt_windows_paths",
     r"\b[a-z]:[/\\]+(?:inetpub|appserv|program\s+files|xampp|wamp|users"
     r"|documents\s+and\s+settings|php|apache|mysql)\b|/program\s+files[/\\]"
     r"|(?<![\w.\-])/php\\|\.htpasswd\b|\bglobal\.asa\b|\bweb\.config\b"),
    ("PathTraversal", "pt_php_wrapper",
     r"\bphp://(?:filter|input)|\b(?:expect|zip|phar)://|\.git/(?:config|head)\b"
     r"|\.\.(?:%c0%af|%c1%9c|%e0%80%af)"),
    ("PathTraversal", "pt_unix_system_dirs",
     r"(?<![\w.\-])/(?:etc|var|usr|opt|boot|proc|sys|private|volumes|root|bin|sbin)/\w"),
)

_RULES = tuple(
    (attack_type, rule_id, re.compile(pattern, re.IGNORECASE))
    for attack_type, rule_id, pattern in _RULE_SOURCES
)


@dataclass(frozen=True)
class RuleMatch:
    attack_type: str
    rule_id: str


def _iter_strings(obj) -> Iterator[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _iter_strings(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            yield from _iter_strings(value)


def _extract_values(payload: str) -> List[str]:
    try:
        data = json.loads(payload)
    except (TypeError, ValueError):
        return [payload]
    if isinstance(data, (dict, list)):
        return list(_iter_strings(data))
    return [payload]


def _variants(text: str) -> List[str]:
    text = text[:MAX_SCAN_CHARS]
    variants = [text]
    current = text
    for _ in range(3):
        decoded = unquote_plus(current)
        if decoded == current:
            break
        variants.append(decoded)
        current = decoded
    return variants


def match_rules(payload) -> Optional[RuleMatch]:
    """Return the first matching rule for the payload, or None."""
    if not isinstance(payload, str) or not payload.strip():
        return None
    texts: List[str] = []
    for value in _extract_values(payload):
        texts.extend(_variants(value))
    for attack_type, rule_id, pattern in _RULES:
        for text in texts:
            if pattern.search(text):
                return RuleMatch(attack_type, rule_id)
    return None
