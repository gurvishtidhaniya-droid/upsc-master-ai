import os
import uuid

class VectorStore:
    """
    Manages connections and transactions with the ChromaDB vector database.
    Handles indexing, updating, and querying text vectors and metadata.
    """
    
    def __init__(self, db_path="d:/upsc master project/VECTOR_DATABASE", collection_name="upsc_kbase"):
        self.db_path = db_path
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        self._init_db()

    def _init_db(self):
        try:
            import chromadb
            from chromadb.config import Settings
            
            # Ensure the directory exists
            os.makedirs(self.db_path, exist_ok=True)
            
            print(f"[VectorStore] Initializing ChromaDB at: {self.db_path}...")
            self.client = chromadb.PersistentClient(path=self.db_path)
            
            # Get or create the collection (pass dummy embedding function to handle manual embeddings)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except ImportError:
            print("[VectorStore Warning] chromadb not installed. Operations will run in mock memory mode.")
            self.client = None
            self.mock_store = []

    def add_chunks(self, texts, embeddings, metadatas, ids=None):
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in range(len(texts))]
            
        if self.collection:
            # Clean metadatas: ChromaDB metadata values must be str, int, float, or bool
            cleaned_metadatas = []
            for meta in metadatas:
                clean_meta = {}
                for k, v in meta.items():
                    if isinstance(v, (str, int, float, bool)):
                        clean_meta[k] = v
                    elif isinstance(v, list):
                        clean_meta[k] = ",".join(str(item) for item in v)
                    else:
                        clean_meta[k] = str(v)
                cleaned_metadatas.append(clean_meta)

            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=cleaned_metadatas,
                ids=ids
            )
            print(f"[VectorStore] Successfully added {len(texts)} chunks to ChromaDB.")
            return ids
        else:
            # Mock memory store add
            for text, emb, meta, cid in zip(texts, embeddings, metadatas, ids):
                self.mock_store.append({
                    "id": cid,
                    "text": text,
                    "embedding": emb,
                    "metadata": meta
                })
            print(f"[VectorStore Mock] Stored {len(texts)} chunks in mock memory.")
            return ids

    def query(self, query_embedding, n_results=20, filter_dict=None):
        if self.collection:
            # Execute ChromaDB vector search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filter_dict
            )
            
            # Reformat to standardized dict output
            formatted_results = []
            if results and results["documents"]:
                docs = results["documents"][0]
                metas = results["metadatas"][0]
                distances = results["distances"][0]
                ids = results["ids"][0]
                
                for doc, meta, dist, cid in zip(docs, metas, distances, ids):
                    # Cosine distance to similarity conversion
                    similarity = 1.0 - dist
                    formatted_results.append({
                        "id": cid,
                        "text": doc,
                        "metadata": meta,
                        "similarity": similarity
                    })
            return formatted_results
        else:
            # Mock similarity search using NumPy
            import numpy as np
            formatted_results = []
            q_vec = np.array(query_embedding)
            
            for item in self.mock_store:
                item_vec = np.array(item["embedding"])
                # Compute cosine similarity
                dot = np.dot(q_vec, item_vec)
                norm_q = np.linalg.norm(q_vec)
                norm_item = np.linalg.norm(item_vec)
                similarity = dot / (norm_q * norm_item) if (norm_q * norm_item) > 0 else 0.0
                
                formatted_results.append({
                    "id": item["id"],
                    "text": item["text"],
                    "metadata": item["metadata"],
                    "similarity": similarity
                })
                
            # Sort and return top n
            formatted_results.sort(key=lambda x: x["similarity"], reverse=True)
            return formatted_results[:n_results]
            
    def get_all_document_sources(self):
        if self.collection:
            data = self.collection.get(include=["metadatas"])
            if data and data["metadatas"]:
                sources = set(m.get("source_file") for m in data["metadatas"] if m.get("source_file"))
                return list(sources)
            return []
        else:
            return list(set(item["metadata"].get("source_file") for item in self.mock_store if item["metadata"].get("source_file")))
