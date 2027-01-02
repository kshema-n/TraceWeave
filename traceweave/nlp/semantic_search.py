from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embeddings(texts):
  """Convert text or multiple texts into numerical embeddings."""
  return model.encode(texts)

def semantic_search(query, documents, embeddings, top_k = 3):
  """Find the most relevant documents for a search query."""
  query_embedding = model.encode(query)
  similarities = util.cos_sim(query_embedding, embeddings)[0]
  top_results = similarities.topk(min(top_k, len(documents)))
  results = []

  for score, index in zip(top_results.values, top_results.indices):
    results.append({
        "text": documents[index.item()],
        "similarity": score.item()
    })
  return results
