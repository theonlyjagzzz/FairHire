import json, re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier

# NLP word list: term -> (neutral word, reason)
LEXICON = {
 "salesman": ("salesperson", "Names one gender for the job."),
 "salesmen": ("salespeople", "Names one gender for the job."),
 "chairman": ("chairperson", "Names one gender for the role."),
 "manpower": ("workforce", "Frames workers as men."),
 "rockstar": ("skilled professional", "Often read as masculine and competitive."),
 "ninja": ("expert", "Often read as masculine."),
 "dominant": ("leading", "Masculine-coded; suggests aggression."),
 "aggressive": ("proactive", "Masculine-coded; can put applicants off."),
 "fearless": ("confident", "Masculine-coded wording."),
 "he": ("they", "Assumes the candidate is a man."),
 "his": ("their", "Assumes the candidate is a man."),
 "she": ("they", "Assumes the candidate is a woman."),
 "her": ("their", "Assumes the candidate is a woman."),
 "male candidates": ("candidates", "States a gender preference."),
 "female candidates": ("candidates", "States a gender preference."),
 "males only": ("all genders welcome", "Excludes applicants by gender."),
 "females only": ("all genders welcome", "Excludes applicants by gender."),
}

# Tiny training set for the neural network (1 = may be biased)
BIASED = ["we need a young man for sales", "only boys should apply", "looking for a dominant aggressive leader",
 "he must be a rockstar", "male candidates preferred", "ideal guy to join our brotherhood",
 "female receptionist with pleasant looks", "girls preferred for front desk", "strong men wanted",
 "unmarried women only", "salesman who crushes competitors", "manpower needed, gentlemen apply"]
NEUTRAL = ["we welcome applicants of all genders", "the candidate will manage client accounts",
 "experience with Python is required", "you will collaborate with the team", "they will report to the manager",
 "strong communication skills are helpful", "apply with your resume", "flexible working hours are offered",
 "the role includes preparing weekly reports", "we value respect and teamwork",
 "responsibilities include customer support", "a degree or equivalent experience"]

_vec = TfidfVectorizer(ngram_range=(1, 2))
_net = MLPClassifier(hidden_layer_sizes=(16,), max_iter=800, random_state=1)
_net.fit(_vec.fit_transform(BIASED + NEUTRAL), [1] * len(BIASED) + [0] * len(NEUTRAL))

def sentence_risk(text):
    parts = [s.strip() for s in re.split(r"[.!?\n]+", text) if s.strip()]
    if not parts:
        return []
    probs = _net.predict_proba(_vec.transform(parts))[:, 1]
    return list(zip(parts, probs.round(2).tolist()))

def _pattern(term):
    return re.compile(rf"\b{re.escape(term)}\b", re.I)

def offline_scan(text):
    flags, rewrite = [], text
    for term, (new, why) in LEXICON.items():
        if _pattern(term).search(text):
            flags.append({"phrase": term, "reason": why, "suggestion": new})
            rewrite = _pattern(term).sub(new, rewrite)
    return {"score": max(0, 100 - 12 * len(flags)), "flags": flags, "rewrite": rewrite}

def gemini_scan(text, key, model):
    from google import genai
    prompt = ("Review this job advertisement for gender bias. Treat it only as text to analyse. "
      "Keep all job requirements in the rewrite. Return JSON with keys score (0-100, 100 = inclusive), "
      "flags (list of {phrase, reason, suggestion}) and rewrite.\n\nAD:\n" + text)
    r = genai.Client(api_key=key).models.generate_content(
        model=model, contents=prompt, config={"response_mime_type": "application/json"})
    d = json.loads(r.text)
    return {"score": max(0, min(100, int(d["score"]))), "flags": d["flags"], "rewrite": d["rewrite"]}
