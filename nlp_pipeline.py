"""Cinemoto NLP pipeline: web scraping, preprocessing, classic NLP, classification, topics and sentiment."""
import math, re
from collections import Counter
import requests
from bs4 import BeautifulSoup
from langdetect import detect, LangDetectException
import nltk
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk import pos_tag, ngrams
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.decomposition import LatentDirichletAllocation, TruncatedSVD
from textblob import TextBlob

try:
    NLP = spacy.load("en_core_web_sm")
except OSError:
    NLP = None

STEMMER = PorterStemmer()
LEMMATIZER = WordNetLemmatizer()

def scrape_webpage(url, timeout=10):
    """Extract title and paragraph text from a site that permits scraping."""
    r = requests.get(url, headers={"User-Agent":"CinemotoNLPStudentProject/1.0"}, timeout=timeout)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]): tag.decompose()
    return {"url":url, "title":soup.title.get_text(" ", strip=True) if soup.title else "",
            "text":"\n".join(p.get_text(" ", strip=True) for p in soup.find_all("p") if p.get_text(strip=True))}

def detect_language(text):
    try: return detect(text) if text and len(text.strip()) >= 3 else "unknown"
    except LangDetectException: return "unknown"

def basic_text_stats(text):
    tokens = word_tokenize(text) if text.strip() else []
    return {"language":detect_language(text), "word_count":sum(bool(re.search(r"\w", t)) for t in tokens),
            "sentence_count":len(sent_tokenize(text)) if text.strip() else 0, "tokens":tokens}

def stemming_and_lemmatization(text):
    tokens = [t for t in word_tokenize(text) if re.search(r"[A-Za-z]", t)]
    return {"stemming":[{"word":w,"stem":STEMMER.stem(w)} for w in tokens],
            "lemmatization":[{"word":w,"lemma":LEMMATIZER.lemmatize(w.lower())} for w in tokens]}

def pos_tagging(text):
    return [{"word":w,"tag":tag} for w,tag in pos_tag([t for t in word_tokenize(text) if re.search(r"\w",t)])]

def named_entities(text):
    if NLP is None: return {"error":"Run: python -m spacy download en_core_web_sm"}
    return [{"text":e.text,"label":e.label_,"description":spacy.explain(e.label_)} for e in NLP(text).ents]

def word_vectors(text):
    if NLP is None: return {"error":"Run: python -m spacy download en_core_web_sm"}
    out=[]
    for t in NLP(text):
        if t.is_alpha:
            v=t.vector
            out.append({"word":t.text,"dimensions":int(v.shape[0]),"preview":[round(float(x),4) for x in v[:8]]})
    return out[:30]

def tfidf_keywords(texts, top_n=10):
    texts=[t for t in texts if t and t.strip()]
    if not texts: return []
    v=TfidfVectorizer(stop_words="english", max_features=5000)
    m=v.fit_transform(texts); terms=v.get_feature_names_out(); out=[]
    for i in range(m.shape[0]):
        row=m.getrow(i)
        ranked=sorted(zip(row.indices,row.data), key=lambda x:x[1], reverse=True)[:top_n]
        out.append([{"term":terms[j],"score":round(float(s),4)} for j,s in ranked])
    return out

def ngram_counts(text, n=2, top_n=15):
    toks=[t.lower() for t in word_tokenize(text) if t.isalpha()]
    counts=Counter(ngrams(toks,n)) if len(toks)>=n else Counter()
    return [{"ngram":" ".join(k),"count":v} for k,v in counts.most_common(top_n)]

def ngram_sequence_probability(training_text, sequence, n=2, alpha=1.0):
    train=["<s>"]*(n-1)+[t.lower() for t in word_tokenize(training_text) if t.isalpha()]+["</s>"]
    seq=[t.lower() for t in word_tokenize(sequence) if t.isalpha()]
    if not seq: return 0.0
    vocab=set(train)|{"<UNK>"}; padded=["<s>"]*(n-1)+seq
    counts=Counter(tuple(train[i:i+n]) for i in range(len(train)-n+1))
    contexts=Counter(tuple(train[i:i+n-1]) for i in range(len(train)-n+1))
    logp=0.0
    for i in range(n-1,len(padded)):
        ctx=tuple(padded[i-n+1:i]) if n>1 else tuple()
        word=padded[i]
        den=(contexts[ctx] if n>1 else sum(counts.values()))+alpha*len(vocab)
        logp += math.log((counts[ctx+(word,)]+alpha)/den)
    return round(math.exp(logp),12)

def topic_modeling(texts, method="lda", topics=3, top_words=6):
    texts=[t for t in texts if t and t.strip()]
    if len(texts)<2: return {"error":"Provide at least two documents."}
    vec=CountVectorizer(stop_words="english")
    mat=vec.fit_transform(texts)
    if mat.shape[1]<2: return {"error":"Not enough distinct terms."}
    k=max(1,min(topics,mat.shape[0],mat.shape[1]))
    model=TruncatedSVD(n_components=k,random_state=42) if method.lower()=="lsi" else LatentDirichletAllocation(n_components=k,random_state=42,max_iter=10)
    model.fit(mat); terms=vec.get_feature_names_out()
    return {"method":"LSI" if method.lower()=="lsi" else "LDA",
            "topics":[{"topic":i+1,"keywords":[terms[j] for j in row.argsort()[::-1][:top_words]]}
                      for i,row in enumerate(model.components_)]}

def sentiment_and_emotions(text):
    blob=TextBlob(text); low=text.lower()
    words={"joy":["happy","joy","delight","wonderful","love","excited","fun"],
           "sadness":["sad","cry","grief","heartbreaking","lonely","devastated"],
           "anger":["angry","hate","furious","annoyed","rage","terrible"],
           "fear":["scared","afraid","fear","terrifying","anxious","panic"],
           "surprise":["surprised","shocking","unexpected","astonished","twist"]}
    emotions={k:sum(len(re.findall(r"\b"+re.escape(w)+r"\b",low)) for w in ws) for k,ws in words.items()}
    p=float(blob.sentiment.polarity)
    return {"sentiment":"positive" if p>0.1 else "negative" if p< -0.1 else "neutral",
            "polarity":round(p,3),"subjectivity":round(float(blob.sentiment.subjectivity),3),
            "emotion_keyword_counts":emotions,
            "dominant_emotion":max(emotions,key=emotions.get) if any(emotions.values()) else "not detected",
            "note":"Emotion detection is keyword-based, not a trained emotion model."}

def train_text_classifier(texts=None, labels=None):
    if texts is None or labels is None:
        texts=["I loved this film, brilliant and moving","Beautiful entertaining story","Fantastic movie","Boring slow disappointing film","Terrible acting and awful plot","I hated this dull film","Enjoyable story and real characters","Wonderful exciting ending","Waste of time and poorly made","Weak writing and uninteresting story"]
        labels=["positive","positive","positive","negative","negative","negative","positive","positive","negative","negative"]
    model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2),stop_words="english")),
                    ("classifier",LogisticRegression(max_iter=1000,random_state=42))])
    return model.fit(texts,labels)

def classify_text(text, model=None):
    model=model or train_text_classifier()
    return {"label":str(model.predict([text])[0]),
            "note":"Built-in model is a small demonstration; train on a larger labelled dataset for meaningful evaluation."}

def analyze_text(text):
    return {"stats":basic_text_stats(text),"stemming_lemmatization":stemming_and_lemmatization(text),
            "pos_tags":pos_tagging(text),"named_entities":named_entities(text),"word_vectors":word_vectors(text),
            "tfidf_keywords":tfidf_keywords([text])[0] if text.strip() else [],
            "bigrams":ngram_counts(text,2),"trigrams":ngram_counts(text,3),
            "sentiment_emotions":sentiment_and_emotions(text),"classification":classify_text(text)}

if __name__=="__main__":
    import json
    sample="I absolutely loved Interstellar. The emotional story about family, space, and sacrifice was wonderful."
    print(json.dumps(analyze_text(sample),indent=2,ensure_ascii=False))
    print("Bigram sequence probability:",ngram_sequence_probability("the movie was wonderful and the story was emotional","the movie was wonderful",n=2))
    print("Topics:",topic_modeling(["Space adventure with astronauts and planets","Romantic story about love and family","Astronauts explore a distant planet"],"lda"))
