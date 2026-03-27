```txt
+--------------------------+
│     Load book (ID)       │
│ - search file in data/   │
│ - read content           │
+--------------------------+
            │
            ▼
+--------------------------+
│   Clean Gutenberg text   │
│ - remove header/footer   │
│ - remove CHAPTER tags    │
│ - normalize spaces       │
+--------------------------+
            │
            ▼
+--------------------------+
│   Split into sentences   │
│ - regex split (.!? )     │
│ - filter short sentences │
│ - remove dialogues       │
│ - remove questions       │
+--------------------------+
            │
            ▼
+--------------------------+
│   TF-IDF vectorization   │
│ - sklearn TfidfVectorizer│
│ - compute sentence score │
│ - normalize by length    │
+--------------------------+
            │
            ▼
+--------------------------+
│   Select best sentences  │
│ - top 8 scores           │
│ - sort by position       │
│ - extra filtering (! —)  │
+--------------------------+
            │
            ▼
+--------------------------+
│   Find main subject      │
│ - extract Capitalized    │
│ - remove stop words      │
│ - most frequent entity   │
+--------------------------+
            │
            ▼
+---------------------------+
│   Build summary           │
│ - beginning / middle / end│
│ - simplify sentences      │
│ - format story            │
+---------------------------+
            │
            ▼
+--------------------------+
│       Cache JSON         │
│ - check existing cache   │
│ - save summary           │
+--------------------------+
            │
            ▼
+--------------------------+
│        Return summary    │
+--------------------------+
```