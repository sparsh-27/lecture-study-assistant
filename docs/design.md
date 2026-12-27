# Lecture Study Assistant: Design

Date: 22 December 2026
Status: waiting for review

## 1. Goal

Upgrade the existing YouTube RAG chatbot into a deployed study assistant. A user pastes a YouTube video or playlist link, asks questions in English, Hindi or Hinglish, and gets answers with timestamp citations that play the cited moment.

**Constraints:** no paid services, and no payment card on any account.

**Success criteria**

- A public link that works end to end
- Measured retrieval results, with a before/after comparison for each upgrade
- Refuses to answer when the lectures do not cover the question
- Used by real students, with their feedback recorded

## 2. Architecture

```
paste link -> already indexed? --yes--> chat
                    |
                    no
                    v
      fetch transcript -> chunk -> embed -> store -> chat

question -> rewrite -> hybrid search -> rerank -> evidence enough? --yes--> answer + timestamps
                            ^                           |
                            +------ search again -------no (once only, then "not covered")
```

| Part | Choice |
|---|---|
| Frontend | React on Vercel, with an embedded YouTube player |
| Backend | FastAPI in Docker on Render (free) |
| Agent | LangGraph |
| Vector database | Qdrant Cloud free cluster |
| Embeddings | Gemini embedding API, 768 dimensions |
| Answer model | Gemini Flash-Lite, Groq as backup |
| Reranker | FlashRank in the backend: English model by default, multilingual for Hindi-captioned courses |
| Transcripts | Supadata free tier, manual paste or upload as fallback |

## 3. Components

Each component has one job and can be tested on its own.

| Component | Input -> output |
|---|---|
| `transcripts` | link or pasted text -> timestamped segments |
| `chunking` | segments -> overlapping chunks that keep start and end times |
| `indexing` | chunks -> vectors (dense and BM25) in Qdrant |
| `retrieval` | question and video IDs -> ranked chunks |
| `agent` | question and chat history -> answer with citations, or "not covered" |
| `llm` | prompt -> response, switching to the backup on quota errors |
| `api` | HTTP endpoints, indexing progress, usage limits |
| `eval` | test set -> scores |

## 4. Behaviour

**Rewriting.** Before search, follow-ups are turned into standalone questions using the last 3 questions and answers. The agent also translates them into the transcript's language, because keyword search cannot match Hindi words to English text.

**Comparison questions.** For "compare lecture 2 and lecture 5", the agent searches each lecture separately and combines the evidence.

**Timestamps.** Each citation opens at the line in its passage that best matches the citing sentence. If the match is weak, it opens at the start of the passage.

**Storage.** Render's disk is not permanent, so transcripts, chunks, logs and feedback are stored in Qdrant. A video is fetched and embedded only once.

**Usage limits** (starting values, to adjust after testing)

| Limit | Value |
|---|---|
| Videos per playlist | 10 |
| Video length | 2 hours |
| Questions per visitor per day | 20 |
| Extra searches per question | 1 |

## 5. Error handling

| Case | Response |
|---|---|
| Transcript fetch fails or quota is used up | Offer manual paste or upload |
| Video has no captions | Say it is not supported |
| Pasted text has no timestamps | Answer with quoted passages instead of timestamp links |
| Model quota reached | Try the backup, then ask the user to return later |
| Backend waking from sleep | Show a "starting up" message |
| Lectures do not cover the question | Say so, without answering from general knowledge |

## 6. Evaluation and testing

- **Test set:** 50 questions at first, growing to 100, over one course. Each records the correct timestamp range. Include Hindi, Hinglish and unanswerable questions. A person checks every label.
- **Metrics:** hit@5 and MRR for retrieval, faithfulness for answers, correct refusal rate, latency.
- **Comparisons:** vector search only (baseline), then hybrid, then reranking, then the agent.
- **Code tests:** unit tests for chunking, citations and limits; API tests with the model and transcript services faked, so tests use no quota.
- **Logs:** latency, token count, model used and errors for each request.

## 7. Privacy and terms

- Tell users that free-tier model providers may use their text to improve products.
- Collect no personal details. Keep API keys in environment variables.
- Third-party transcript fetching is not approved by YouTube. Check YouTube's terms before promoting the app widely.

## 8. Build order

1. Baseline: one course, vector search, test set
2. Hybrid search and reranking, each measured
3. Agent
4. API, frontend and deployment
5. Share with students and collect feedback

The first day's aim is steps 1 and 2 plus a simple online version.

## 9. Out of scope for version one

Quizzes, revision notes, user accounts, a browser extension and transcribing audio for videos without captions.

## 10. To confirm at sign-up

These figures come mostly from third-party pages.

| Item | Assumed | Fallback if wrong |
|---|---|---|
| Flash-Lite daily requests | about 500 | Lower the visitor limit |
| Embedding daily requests | about 1,000 | Index fewer videos per day |
| Supadata monthly transcripts | about 100 | Rely more on manual paste |
| Render memory | about 512 MB | Use a smaller reranker, or rerank with the model API |
| Qdrant idle suspension | after 1 week | Schedule a weekly request |
| Render and Qdrant need no card | yes | Choose another host |

## Whole-lecture questions

Search cannot answer "what is this video about", because nothing specific matches. When the answering model flags such a question, a second check that sees only the question confirms it, and the app then summarises passages taken at even intervals through the lecture. Normal questions still cost one model call; these cost three.
