```txt
+-----------------------------+
| User runs: --entities <ID>  |
+-------------+---------------+
              |
              v
+-----------------------------+
| Raw Text (Gutenberg Book)   |
+-------------+---------------+
              |
              v
+---------------------------------+
| Preprocessing (preprocess_text) |
| - Normalize spaces              |
| - Remove newlines               |
+-------------+-------------------+
              |
              v
+------------------------------+
| NLP Processing (spaCy)       |
| - Tokenization               |
| - POS tagging                |
| - NER                        |
+-------------+----------------+
              |
              v
+-------------------------------+
| Initial Entity Extraction     |
| - doc.ents                    |
| - is_valid_entity filter      |
+-------------+-----------------+
              |
              v
+-------------------------------+
| Entity Type Split             |
| - PERSON → candidates chars   |
| - GPE/LOC → candidates locs   |
+-------------+-----------------+
              |
              v
+-------------------------------+
| Cleaning & Normalization      |
| - normalize(name)             |
| - Remove suffixes ('s)        |
| - Strip spaces                |
| - Remove noise (CHAPTER etc.) |
+-------------+-----------------+
              |
              v
+-------------------------------+
| Character Filtering           |
| - looks_like_character        |
| - remove BLACKLIST            |
| - Add FORCED_CHARACTERS       |
+-------------+-----------------+
              |
              v
+-------------------------------------+
| Location Filtering                  |
| - is_valid_location                 |
| - Remove duplicates with char names |
+-------------+-----------------------+
              |
              v
+-----------------------------------------+
| Merge Variants (merge_similar_entities) |
| - Consolidate spelling variants         |
+-------------+---------------------------+
              |
              v
+-------------------------------+
| Thresholding                  |
| - characters count >=2        |
| - locations count >=1         |
+-------------+-----------------+
              |
              v
+-------------------------------+
| Output Formatting             |
| {                             |
|   "characters": [...],        |
|   "locations": [...]          |
| }                             |
+-------------+-----------------+
              |
              v
+---------------------------------------+
| Caching (extract_entities_with_cache) |
+---------------------------------------+
```