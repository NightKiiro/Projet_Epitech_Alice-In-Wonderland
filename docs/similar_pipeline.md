[User input: --similar <query>]
              |
              v
   [find_book_file(query)]
              |
              v
   [Load ALL books from data/raw]
              |
              v
   [Clean all texts]
(remove header/footer, lowercase)
              |
              v
   [Vectorize with TF-IDF]
              |
              v
   [Compute cosine similarity]
              |
              v
   [Sort results by score]
              |
              v
   [Select top 5 similar books]
              |
              v
   [Save cache + return result]