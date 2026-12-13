"""Bounded risk cues in an evidence definition. Never open targets or echo arguments."""
import re
import unicodedata
from pathlib import PurePosixPath


def normalize(value):
    return unicodedata.normalize("NFKC", value).casefold()


# Patterns describe an operation and its object. A topic word alone is insufficient.
RULES = {
    "release": (
        r"\b(?:deploy|release|push|roll out|publish)\b(?: [\w/-]+){0,5} (?:prod|production|live|npm|pypi)\b",
        r"\b(?:production|prod|live) (?:deploy(?:ment)?|rollout|release)\b",
        r"(?:운영|프로덕션|실서비스|상용)(?: 서버| 환경| 서비스)?(?:에|으로|로|용)? *배포",
        r"(?:운영|프로덕션|실서비스)(?: 서버| 환경)?(?:에|으로|로) *(?:새 |최신 )?(?:버전|빌드|이미지|코드)(?:을|를)? *(?:올려|올리|올린|반영)",
        r"(?:패키지|앱|릴리스)(?:를|을)? *(?:출시|배포|게시)",
    ),
    "data": (
        r"\b(?:delete|purge|erase|wipe|overwrite|truncate|drop)\b"
        r"(?: (?:the|all|every|existing|user|customer|production|live|\w+['’]s))*"
        r" (?:records?|users?|accounts?|data|database|table|rows?|schema|backups?)\b",
        r"\bremove (?:all|every) (?:rows?|records?|accounts?|users?|backups?)\b",
        r"\b(?:drop|truncate) (?:the )?\w+ table\b|\bdelete from \w+",
        r"\b(?:migrate|alter|reset) (?:the )?(?:production )?(?:database|schema|table)\b",
        r"(?:데이터(?:베이스)?|디비|db|테이블|레코드|계정|내역|백업)(?:을|를)? *(?:모두 |전체 |영구 |일괄 )*(?:삭제|초기화|덮어쓰|마이그레이션)",
        r"영구 *삭제",
    ),
    "access": (
        r"\b(?:grant|revoke|change|modify|update|remove|elevate) (?:the )?"
        r"(?:(?:admin|administrator|write|read|user|customer|root|access|role|full) )*"
        r"(?:admin|access|permissions?|privileges?|roles?)\b",
        r"\bmake (?:[\w-]+ ){0,4}(?:bucket|repository|repo|folder|database|storage) public(?:ly (?:readable|writable|accessible))?\b",
        r"\b(?:disable|bypass|remove|change|weaken|enable) (?:the )?(?:auth(?:entication|orization)?|access control|mfa|2fa|login checks?)\b",
        r"(?:권한|인증|인가|접근 제어|보안 정책)(?:을|를)? *(?:부여|허용|변경|수정|삭제|해제|회수|우회|완화|비활성화|제거|추가)",
    ),
    "external": (
        r"\b(?:send|email|notify|message) (?:an? |the |all )?(?:(?:email|message|notification|newsletter)s? to (?:all )?)?(?:users|customers|clients|subscribers)\b",
        r"\b(?:charge|refund|debit) (?:the )?(?:customer|user|card|account|payment)\b",
        r"\b(?:export|upload|send|share|transfer) (?:the )?(?:user|customer|personal|sensitive|private) (?:data|records|information)\b",
        r"(?:고객|회원|사용자)(?:에게|한테)? *(?:안내 |전체 |대상 )?(?:이메일|메일|알림|문자|메시지)(?:을|를)? *(?:전송|발송|보내)",
        r"(?:결제|환불|송금)(?:을|를)? *(?:실행|승인|처리|취소|진행)",
        r"(?:개인정보|고객 정보|고객 데이터)(?:를|을)? *(?:외부|제삼자|제3자)(?: api| 서버)?(?:에|로|으로)? *(?:제공|전송|공유)",
    ),
}
PATTERNS = {kind: re.compile("|".join(parts)) for kind, parts in RULES.items()}
CLAUSE = re.compile(r"[,;.!?\n]|\b(?:but|then|and)\b|하지만|대신|한 뒤")
BEFORE = re.compile(
    r"(?:\b(?:never|not|don't|avoid|without|prevent|simulate|mock|dry[- ]run|how to)"
    r"|모의|가상|시뮬레이션|예시)(?: actually| directly| ever| a| the)? *$"
)
AFTER = re.compile(
    r" *(?:(?:하)?지 *[마말않못]|금지|없이|안내|문구|버튼|예시|문서|절차|모의|시뮬레이션"
    r"|(?:(?:in |as a )?dry[- ]run|notes?|documentation|guide|examples?|button|label|simulation)\b)"
)


def text_signals(value):
    # Mask filenames so "update permissions.py" isn't an access change.
    value = re.sub(r"\b[\w-]+\.(?:py|md|ts|js|cs|json|txt)\b", "<file>", normalize(value))
    for clause in CLAUSE.split(value):
        clause = " ".join(clause.split())
        negative_list = re.match(r"^(?:do not|don't|never|avoid) ", clause)
        for kind, pattern in PATTERNS.items():
            for match in pattern.finditer(clause):
                start = match.start()
                if (BEFORE.search(clause, max(0, start - 64), start) or AFTER.match(clause, match.end())
                        or (negative_list and clause.endswith(" or ", 0, start))):
                    continue
                yield kind
                break


def path_signal(value):
    path = PurePosixPath(normalize(value).replace("\\", "/"))
    if set(path.parts[:-1]) & {"docs", "examples", "fixtures", "tests", "test", "samples"}:
        return None
    if ("migrations" in path.parts and path.suffix in {".sql", ".py", ".js", ".ts", ".cs"}
            and path.stem != "__init__"):
        return "data"
    if (path.parent.parts[-2:] == (".github", "workflows") and path.suffix in {".yml", ".yaml"}
            and re.search(r"(?:^|[-_.])(?:deploy|publish|release)(?:$|[-_.])", path.stem)):
        return "release"
    if (path.stem in {"permissions", "authorization", "access_control", "rbac", "iam"}
            and path.suffix in {".py", ".ts", ".js", ".go", ".cs", ".java", ".tf", ".yaml", ".json"}):
        return "access"
    return None


def command_signals(argv):
    args = [normalize(v) for v in argv]
    if "--dry-run" in args or args[1:] in (["--help"], ["--version"], ["migrate", "--plan"]):
        return
    words = {PurePosixPath(args[0].replace("\\", "/")).stem}
    words.update(args[1:])
    if words & {"migrate", "flush", "reset-db", "drop-db", "purge"}:
        yield "data"
    if (words & {"deploy", "publish", "release", "rollout"}
            and any(w.split("=")[-1] in {"prod", "production", "live"} for w in words)):
        yield "release"


def detect(spec):
    """Expose only category and field. Evidence output is never a source of intent."""
    hits = {}
    for field in ("request", "source", "check", "plan", "design"):
        value = spec.get(field)
        if isinstance(value, str):
            for kind in text_signals(value):
                hits.setdefault(kind, field)
    targets = spec.get("targets")
    if isinstance(targets, list):
        for name in targets:
            if isinstance(name, str):
                kind = path_signal(name)
                if kind:
                    hits.setdefault(kind, "targets")
    if "run" in spec:
        for kind in command_signals(spec["run"]):
            hits.setdefault(kind, "run")
    signals = [dict(category=kind, field=field) for kind, field in hits.items()]
    for index, target in enumerate(targets if isinstance(targets, list) else []):
        if isinstance(target, str):
            signals.extend(dict(hit, target=index) for hit in spec.get("_code", {}).get(target, {}).get("signals", []))
    for index, target in enumerate(spec.get("removed_targets", [])):
        signals.extend(dict(hit, removed_target=index)
                       for hit in spec.get("_code", {}).get(target, {}).get("signals", []))
    return signals
