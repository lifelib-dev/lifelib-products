r"""CLAUDE.md's pre-commit search: every company and product a product's sources.md cites,
searched for in every CSV beside the product's models.

Usage: python names_search.py <product directory> [--terms-only] [--extra TERM ...]

Terms are drawn from sources.md by rule, then searched case-insensitively and
NFKC-normalised in every column of every *.csv in the directory (generated *_sec.csv
included).  It reports every hit with its file, line, column and cell, and a person (or an
agent) classes each hit as a name or a generic word.  Public bodies (regulators,
statistics offices, actuarial and industry associations) may be named (CLAUDE.md), so
their terms are dropped from the list.

Drawn from each "### S#" / "### R#" heading and the bullets under it:
- company tokens anywhere in the entry: words ending 생명보험, 생명, 화재해상, 화재, 해상,
  손해보험, 손보, 라이프, 보험(주) or (주), with and without the (주);
- each quoted title in the heading (「」, 『』, “”), whole, and its product core: the title
  less the company token and less generic document and product words (무배당, 상품요약서,
  약관, 정기보험, ...), and each token of the title that mixes Latin and Hangul or carries a
  Roman numeral (e정기보험, 라이프플래닛e정기보험Ⅱ);
- Latin brand tokens in the heading: capitalised words of 3+ letters not in a stop list,
  and all-capital acronyms of 2+ letters (AIA, KB, DB);
- URL host labels (minus generic labels), and file stems in "file `...`".
Source tags (S12, R3, REG-R9) are never terms.
"""
import csv
import pathlib
import re
import sys
import unicodedata

GENERIC_LABELS = {
    "www", "static", "com", "co", "kr", "or", "go", "ne", "net", "org", "pub", "m",
    "html", "pdf", "do", "jsp", "asp", "aspx", "php", "file", "files", "download",
    "cdn", "img", "image", "images", "doc", "docs", "api", "web", "home", "main",
    "direct", "mobile", "en", "eng", "kor", "ko", "dynamic", "product", "products",
    "law", "data", "stat", "stats", "service", "board", "view", "list", "info", "news",
    "blog", "post", "media", "biz", "edu", "kostat", "kosis", "insure", "kidi", "fss",
    "fsc", "nhis", "hira", "ncc", "cancer", "casenote", "glaw", "scourt", "kiri",
    "insjournal", "insclaim", "naver", "daum", "google", "wikipedia", "nts", "moleg",
    "mohw", "bok", "kdic", "dart", "fn", "klia", "knia", "longtermcare", "kosis",
    "kostat", "index", "seoul", "hankyung", "mk", "chosun", "joongang", "donga", "hani",
    "yna", "edaily", "fnnews", "newsis", "news1", "etoday", "sedaily", "asiae", "mt",
    "bizwatch", "thebell", "inews24", "dailian", "insnews", "kbiz",
}
PUBLIC = {
    "생명보험협회", "손해보험협회", "보험개발원", "금융감독원", "금융위원회", "통계청",
    "국가데이터처", "국민건강보험공단", "건강보험심사평가원", "국립암센터", "보건복지부",
    "국가법령정보센터", "법제처", "대법원", "금융분쟁조정위원회", "한국은행", "기획재정부",
    "국세청", "예금보험공사", "보험연구원", "한국보험계리사회", "국회",
}
GENERIC_WORDS = [
    "무배당", "유배당", "(무)", "무)", "상품요약서", "보험약관", "약관", "가이드북",
    "예상 갱신보험료 예시", "갱신보험료", "예시", "상품설명서", "사업방법서", "보험가격지수",
    "해약환급금", "공시", "상품비교공시", "비교공시", "상품상세", "페이지", "보험료",
    "정기보험", "종신보험", "암보험", "연금저축보험", "연금보험", "변액연금보험", "즉시연금",
    "간병보험", "어린이보험", "실손의료보험", "의료보험", "건강보험", "보험", "특약",
    "특별약관", "주계약", "[해약환급금이 적은 유형]", "해약환급금 미지급형",
    "경험생명", "경험생명표", "생명표", "표준생명표", "연금생명", "장기손해보험", "손해보험",
    "생명보험", "생명보험(주)", "IV", "CI", "MAX", "MIN", "life", "온라인", "다이렉트",
    "완전생명", "완전생명표", "IFRS17", "IFRS", "Tax", "Part",
]
STOP_LATIN = {
    "The", "And", "Act", "Not", "For", "With", "From", "This", "That", "Annual", "Report",
    "Life", "Insurance", "Table", "Tables", "Statistics", "Korea", "Korean", "Cancer",
    "National", "Health", "Service", "Guide", "Data", "Rate", "Rates", "Mortality",
    "Annuity", "Pension", "Medical", "Care", "Term", "Whole", "Variable", "Immediate",
    "Child", "Critical", "Illness", "Long", "Savings", "Fund", "Funds", "Policy", "Act's",
    "Ministry", "Financial", "Supervisory", "Services", "Commission", "Bank", "Office",
    "Development", "Institute", "Research", "Association", "General", "Product", "Summary",
    "Conditions", "PDF", "HTML", "URL", "Retrieved", "Accessed", "Document", "Publisher",
    "Statutory", "Disclosure", "Page", "Pages", "Volume", "Edition", "Article", "Articles",
}
COMPANY = re.compile(
    r"[0-9A-Za-z가-힣·&]+?(?:생명보험|생명|화재해상|화재|해상|손해보험|손보|라이프)(?:\(주\)|㈜)?"
    r"|[0-9A-Za-z가-힣·&]+(?:보험\(주\)|\(주\)|㈜)")
QUOTED = re.compile(r"「([^」]+)」|『([^』]+)』|“([^”]+)”")
URL = re.compile(r"https?://([^/\s`)>]+)")
FILE = re.compile(r"file `([^`]+)`")
LATIN = re.compile(r"\b[A-Z][A-Za-z0-9+]{2,}\b|\b[A-Z]{2,}\b")
TAG = re.compile(r"^(?:REG-)?[SR]\d+$")
MIXED = re.compile(r"(?=.*[A-Za-z])(?=.*[가-힣])|[ⅠⅡⅢⅣⅤ]")


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def entries(text):
    """Each source entry: its heading line and the lines under it."""
    blocks, current = [], None
    for line in text.splitlines():
        if re.match(r"^###\s+(S|R)\d+", line):
            current = [line]
            blocks.append(current)
        elif line.startswith("## ") or line.startswith("# "):
            current = None
        elif current is not None:
            current.append(line)
    return blocks


def core(title, companies):
    """A title less its company tokens and its generic words."""
    text = title
    for c in sorted(companies, key=len, reverse=True):
        text = text.replace(c, " ")
    for w in sorted(GENERIC_WORDS, key=len, reverse=True):
        text = text.replace(w, " ")
    return re.sub(r"\s+", " ", text).strip(" -—,.:")


def terms_of(sources):
    terms = set()
    for block in entries(sources):
        head, body = block[0], "\n".join(block[1:])
        companies = {m.group(0) for m in COMPANY.finditer(head + "\n" + body)}
        companies |= {re.sub(r"(?:\(주\)|㈜)$", "", c) for c in companies}
        terms |= companies
        for groups in QUOTED.findall(head):
            title = next(g for g in groups if g).strip()
            terms.add(title)
            c = core(title, companies)
            if c:
                terms.add(c)
            terms.update(tok for tok in re.split(r"[\s,()/·]+", title)
                         if len(tok) >= 2 and MIXED.search(tok))
        for tok in LATIN.findall(head):
            if tok not in STOP_LATIN:
                terms.add(tok)
        for host in URL.findall(head + "\n" + body):
            for label in host.split("."):
                if label.lower() not in GENERIC_LABELS and len(label) >= 3:
                    terms.add(label)
        for stem in FILE.findall(body):
            terms.add(pathlib.PurePosixPath(stem).stem)
    out = set()
    for t in terms:
        t = t.strip(" .,:;*`")
        if len(t) < 2 or TAG.match(t) or re.fullmatch(r"[\d.\-%]+", t):
            continue
        if t.isascii() and len(t) < 2:
            continue
        if any(norm(p) == norm(t) for p in PUBLIC) or norm(t) in {norm(w) for w in GENERIC_WORDS}:
            continue
        out.add(t)
    return sorted(out, key=norm)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    folder = pathlib.Path(argv[0])
    sources = (folder / "sources.md").read_text(encoding="utf-8")
    terms = terms_of(sources)
    if "--extra" in argv:
        terms += argv[argv.index("--extra") + 1:]
    if "--terms-only" in argv:
        print("\n".join(terms))
        return 0
    keys = [(t, re.compile(r"(?<![0-9a-z])" + re.escape(norm(t)) + r"(?![0-9a-z])")
             if t.isascii() else norm(t)) for t in terms]
    hits = []
    files = sorted(folder.glob("*.csv"))
    for path in files:
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        header = rows[0] if rows else []
        for line_no, row in enumerate(rows, start=1):
            for col, cell in enumerate(row):
                n = norm(cell)
                for term, key in keys:
                    if (key.search(n) if hasattr(key, "search") else key in n):
                        name = header[col] if col < len(header) else f"#{col}"
                        hits.append((path.name, line_no, name, term, cell))
    print(f"{len(terms)} terms from {folder / 'sources.md'}; {len(files)} CSV files: "
          + ", ".join(p.name for p in files))
    print("no hits" if not hits else f"{len(hits)} hits:")
    for h in hits:
        cell = h[4] if len(h[4]) <= 160 else h[4][:157] + "..."
        print(f"HIT {h[0]}:{h[1]} column {h[2]!r}: term {h[3]!r} in {cell!r}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:
        sys.exit(0)
