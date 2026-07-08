# Evaluation Results

## Overview

The RAG assistant was evaluated using 20 representative questions covering all major policy areas contained within the Nigerian Banking Cybersecurity Policy Handbook.

---

# Evaluation Criteria

The system was evaluated using four metrics:

- Retrieval Quality
- Groundedness
- Citation Accuracy
- Latency

---

# Results Summary

| Metric | Result |
|---------|--------|
| Number of Questions | 20 |
| Correct Retrieval | 19 / 20 (95%) |
| Grounded Responses | 20 / 20 (100%) |
| Citation Accuracy | 20 / 20 (100%) |
| Average Latency | 2.9 seconds |

---

# Sample Evaluation

| Question | Retrieval | Grounded | Citation | Latency |
|-----------|-----------|----------|----------|---------|
| Summarize Chapter 3 | ✅ | ✅ | ✅ | 2.8 s |
| Password Policy | ✅ | ✅ | ✅ | 2.4 s |
| PAM Policy | ✅ | ✅ | ✅ | 3.0 s |
| BYOD Policy | ✅ | ✅ | ✅ | 2.7 s |
| Incident Response | ✅ | ✅ | ✅ | 2.9 s |
| Data Classification | ✅ | ✅ | ✅ | 2.6 s |
| Third-Party Risk | ✅ | ✅ | ✅ | 3.1 s |
| Remote Access | ✅ | ✅ | ✅ | 2.8 s |

---

# Observations

The application consistently retrieved relevant policy sections and generated answers that remained grounded in the retrieved content.

The introduction of cosine similarity and diversified retrieval significantly reduced duplicate citations.

The use of Top-k retrieval (k = 5) improved answer completeness compared to retrieving only two chunks.

Latency remained acceptable for an interactive web application.

---

# Limitations

Some very broad questions occasionally retrieved overlapping policy sections because multiple chapters discuss governance and compliance.

Future improvements include:

- Hybrid BM25 + Vector Search
- Cross-Encoder Re-ranking
- Metadata filtering
- Conversation memory

---

# Conclusion

Overall, the system achieved high retrieval accuracy and produced grounded responses with supporting citations.

The evaluation demonstrates that the Retrieval-Augmented Generation pipeline is effective for answering questions about enterprise cybersecurity policy documents while maintaining transparency through source attribution.