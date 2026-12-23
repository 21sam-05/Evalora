import json
from pathlib import Path

questions = [
    (
        "PY_001",
        "Python",
        "What is the difference between mutable and immutable objects?",
        "Mutable objects can change in place, such as lists and dictionaries. "
        "Immutable objects cannot change their value after creation, such as "
        "integers and strings. Operations that change immutable values create "
        "or return other objects. Mutability matters when sharing references.",
        [
            ("Immutable objects can be modified freely.", [0, 0, 2, 0]),
            ("Python has mutable and immutable data types.", [1, 0, 2, 0]),
            ("Lists are mutable and strings are immutable.", [4, 1, 2, 0]),
            ("Mutable objects can change in place; immutable objects cannot. Lists and strings are examples.", [4, 2, 2, 1]),
            ("Lists can change in place, while strings cannot. Mutating a shared list affects other references to it.", [4, 3, 2, 1]),
        ],
    ),
    (
        "PY_002",
        "Python",
        "What is a generator in Python?",
        "A generator is an iterator that produces values lazily. "
        "A generator function uses yield to suspend execution and preserve "
        "its state. Generators are useful for processing large datasets "
        "without storing all results in memory.",
        [
            ("A generator compiles Python into Java.", [0, 0, 2, 0]),
            ("A generator produces values.", [2, 0, 2, 0]),
            ("Generators use yield to return values lazily.", [4, 1, 2, 0]),
            ("A generator produces values on demand using yield, reducing memory usage.", [4, 2, 2, 1]),
            ("Generators are lazy iterators. Yield suspends execution and preserves state, allowing large files to be processed incrementally.", [4, 3, 2, 1]),
        ],
    ),
    (
        "DBMS_001",
        "DBMS",
        "What is database indexing?",
        "Indexes use auxiliary data structures such as B-trees to improve "
        "query performance and reduce full table scans. They require "
        "additional storage and introduce write overhead.",
        [
            ("Indexing encrypts database records to improve security.", [0, 0, 2, 0]),
            ("Indexing organizes information in a database.", [1, 0, 2, 0]),
            ("Indexing makes database searches faster.", [4, 1, 2, 0]),
            ("Indexes help avoid full table scans using structures such as B-trees.", [4, 2, 2, 0]),
            ("Indexes use structures such as B-trees to accelerate queries and reduce full scans, trading storage and write performance for faster reads.", [4, 3, 2, 1]),
        ],
    ),
    (
        "DBMS_002",
        "DBMS",
        "What are ACID properties?",
        "Atomicity ensures all-or-nothing transactions. Consistency preserves "
        "database invariants. Isolation controls interference between concurrent "
        "transactions. Durability preserves committed changes after failures.",
        [
            ("ACID is a database encryption algorithm.", [0, 0, 2, 0]),
            ("ACID helps databases handle transactions.", [2, 0, 2, 0]),
            ("Atomicity means a transaction either succeeds completely or fails completely.", [4, 1, 2, 0]),
            ("ACID stands for atomicity, consistency, isolation and durability. It ensures reliable transactions.", [4, 1, 2, 0]),
            ("Atomicity is all-or-nothing, consistency preserves invariants, isolation controls concurrent interference, and durability preserves commits. These protect operations such as bank transfers.", [4, 3, 2, 1]),
        ],
    ),
    (
        "BE_001",
        "Backend",
        "How does JWT authentication work?",
        "After authentication, a server issues a signed token containing claims. "
        "The client sends it with requests, typically in the Authorization "
        "header. The server verifies its signature and relevant claims such "
        "as expiration. Signed JWT payloads are not inherently encrypted.",
        [
            ("JWT stores the user's password in an encrypted database.", [0, 0, 2, 0]),
            ("JWT is a token used for login.", [2, 0, 2, 0]),
            ("The server issues a token after login and the client sends it with requests.", [4, 1, 2, 0]),
            ("JWT contains signed claims. The client sends a bearer token and the server verifies its signature and expiration.", [4, 3, 2, 0]),
            ("After login, the server issues a signed JWT. The client sends it as a bearer token. The server verifies signature and claims, including expiration. Sensitive data should not be placed in an unencrypted payload.", [4, 3, 2, 1]),
        ],
    ),
    (
        "BE_002",
        "Backend",
        "What is API idempotency?",
        "An idempotent operation has the same intended effect on server state "
        "whether performed once or multiple times. Idempotency does not "
        "require identical responses. Idempotency keys can prevent duplicate "
        "side effects when retrying operations such as payments.",
        [
            ("Idempotency means an API always returns HTTP 200.", [0, 0, 2, 0]),
            ("Idempotency is related to repeated requests.", [2, 0, 2, 0]),
            ("Repeating an idempotent request has the same intended effect.", [4, 2, 2, 0]),
            ("An idempotent operation has the same intended server-state effect after repeated requests, even if responses differ.", [4, 3, 2, 0]),
            ("Repeated idempotent requests have the same intended server-state effect. Responses may differ. Payment APIs can use idempotency keys to avoid duplicate charges during retries.", [4, 3, 2, 1]),
        ],
    ),
    (
        "ML_001",
        "Machine Learning",
        "What is overfitting?",
        "Overfitting occurs when a model learns training-specific patterns "
        "or noise that do not generalize to unseen data. It can produce "
        "strong training performance but weak validation performance. "
        "Regularization, cross-validation and early stopping can help.",
        [
            ("Overfitting means a model performs perfectly on unseen data.", [0, 0, 2, 0]),
            ("Overfitting is a problem during model training.", [1, 0, 2, 0]),
            ("An overfit model performs well on training data but poorly on unseen data.", [4, 2, 2, 0]),
            ("Overfitting happens when a model learns training noise instead of generalizable patterns. Regularization can help.", [4, 3, 2, 1]),
            ("Overfitting occurs when a model learns training-specific noise and fails to generalize. A train-validation performance gap can reveal it. Regularization and early stopping can reduce it.", [4, 3, 2, 1]),
        ],
    ),
    (
        "ML_002",
        "Machine Learning",
        "What is the difference between precision and recall?",
        "Precision is TP/(TP+FP), the fraction of predicted positives that "
        "are correct. Recall is TP/(TP+FN), the fraction of actual positives "
        "that are detected. Their importance depends on the costs of false "
        "positives and false negatives.",
        [
            ("Precision and recall are always identical to accuracy.", [0, 0, 2, 0]),
            ("Precision and recall measure classification performance.", [2, 0, 2, 0]),
            ("Precision measures how many predicted positives are correct.", [4, 1, 2, 0]),
            ("Precision is TP divided by TP plus FP. Recall is TP divided by TP plus FN.", [4, 2, 2, 0]),
            ("Precision measures correctness among predicted positives, TP/(TP+FP). Recall measures coverage of actual positives, TP/(TP+FN). High recall matters when missing a disease is costly.", [4, 3, 2, 1]),
        ],
    ),
    (
        "AI_001",
        "Generative AI",
        "What is retrieval-augmented generation?",
        "RAG retrieves relevant external information and supplies it as "
        "context to a generative model at inference time. It can improve "
        "grounding without updating model weights. Its effectiveness depends "
        "on retrieval quality and the reliability of the retrieved information.",
        [
            ("RAG retrains all model weights for every user query.", [0, 0, 2, 0]),
            ("RAG helps language models answer questions.", [1, 0, 2, 0]),
            ("RAG retrieves external documents to help an LLM answer.", [4, 2, 2, 0]),
            ("RAG retrieves relevant information and adds it to the LLM prompt without retraining the model.", [4, 3, 2, 0]),
            ("RAG retrieves external information at inference time and supplies it as context without changing model weights. It improves grounding, but poor retrieval can still produce incorrect answers.", [4, 3, 2, 1]),
        ],
    ),
    (
        "AI_002",
        "Generative AI",
        "What are embeddings?",
        "Embeddings are numerical vector representations of inputs such as "
        "text. Learned embeddings can encode semantic relationships. "
        "Similarity measures such as cosine similarity support retrieval, "
        "clustering and semantic search.",
        [
            ("Embeddings encrypt documents so nobody can read them.", [0, 0, 2, 0]),
            ("Embeddings convert information into numbers.", [2, 0, 2, 0]),
            ("Embeddings represent text as numerical vectors.", [4, 1, 2, 0]),
            ("Embeddings are learned vectors that represent semantic relationships between inputs.", [4, 2, 2, 0]),
            ("Embeddings represent inputs as learned numerical vectors. Semantically related texts can have similar vectors, enabling cosine-similarity search and document retrieval.", [4, 3, 2, 1]),
        ],
    ),
]

answer_types = [
    "incorrect",
    "weak",
    "partial",
    "good",
    "excellent",
]

criteria = [
    "correctness",
    "depth",
    "clarity",
    "practical",
]

dataset = []

for question_id, topic, question, reference, answers in questions:

    for index, (answer, scores) in enumerate(answers):

        sample = {
            "id": f"{question_id}_{index + 1}",
            "topic": topic,
            "question": question,
            "reference_answer": reference,
            "candidate_answer": answer,
            "answer_type": answer_types[index],
            "proposed_scores": dict(zip(criteria, scores)),
            "human_scores": None,
            "reviewed": False,
        }

        dataset.append(sample)


output_path = (
    Path(__file__).resolve().parents[1]
    / "datasets"
    / "interview_answers_draft.json"
)

output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(dataset, file, indent=4)

print(f"Generated {len(dataset)} samples.")
print(f"Dataset saved to: {output_path}")