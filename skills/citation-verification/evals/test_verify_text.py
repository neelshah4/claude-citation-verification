"""Offline tests: what verify_citations.py reads from running text. Run: python3 test_verify_text.py [path/to/verify_citations.py]"""
import importlib.util, os, sys
here = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1] if len(sys.argv) > 1 else next(x for x in (os.path.join(here, "../scripts/verify_citations.py"), os.path.join(here, "verify_citations.py")) if os.path.exists(x))
spec = importlib.util.spec_from_file_location("vc", p); vc = importlib.util.module_from_spec(spec); sys.modules["vc"] = vc; spec.loader.exec_module(vc)
bad = n = 0
def t(name, got, want):
    global bad, n
    n += 1
    if got != want: bad += 1; print("FAIL", name, "\n   got ", got, "\n   want", want)
def ids(s): return [h["key"] for h in vc.extract_identifiers(s)]
def title(s):
    h = vc.extract_identifiers(s)[0]; return (h.get("cited") or {}).get("title")
t("encoded brackets in a link", ids("[Lee 2026](https://doi.org/10.1016/S0140-6736%2826%2901234-5) was neutral."), ["DOI:10.1016/s0140-6736(26)01234-5"])
t("plain brackets", ids("Lee 2026, doi:10.1016/S0140-6736(26)01234-5."), ["DOI:10.1016/s0140-6736(26)01234-5"])
t("both forms are one key", len(set(ids("https://doi.org/10.1016/S0140-6736%2826%2901234-5 and 10.1016/S0140-6736(26)01234-5"))), 1)
t("title in quotes is read", title('Lee J, "Prone positioning in infants with severe bronchiolitis," PMID 12345678.'), "Prone positioning in infants with severe bronchiolitis,")
t("quoted wording that holds the identifier", title('"No published trial of this question in children was identified; one is registered (NCT01234567)."'), None)
t("words between two quoted terms", title('**"Causes" is stronger than what these papers show**. To keep "causes", cite Lee 1999 (PMID 12345678).'), None)
rec = vc.new_resolved()
rec.update(title="An invented title about an invented topic in children", first_author="Lee J", year=1999, pmid="12345678")
rec["match_basis"].update(title_variants=[rec["title"]], author_families=["Lee", "Kim"], years=[1999], lead_collective=0, collective_names=[])
quote = {"title": "words quoted from somewhere else in the text entirely", "source": "parsed"}
def verdict(cited, ctx): r = vc.evaluate(rec, cited, ctx); return r["status"]
t("a quotation beside the right author and year", verdict(dict(quote, first_author="Lee", year=1999), 'It is "words quoted from somewhere else in the text entirely" (Lee 1999).'), "NEEDS-REVIEW")
t("two citations in the sentence", verdict(dict(quote), 'It is "words quoted from somewhere else in the text entirely" (Park 2001), but Lee 1999 came first.'), "NEEDS-REVIEW")
t("wrong paper, nothing in common", verdict(dict(quote), 'It is "words quoted from somewhere else in the text entirely" (Park 2001).'), "WRONG-ID")
t("wrong title in a reference line", verdict(dict(quote, first_author="Lee", year=1999, entry_line=True), "Lee J. 1999"), "WRONG-ID")
print(f"{n-bad}/{n} passed"); sys.exit(bool(bad))
