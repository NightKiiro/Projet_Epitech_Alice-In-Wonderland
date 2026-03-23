+-----------------------------+  
| User runs: --lexdiv <query> |  
+-------------+---------------+  
                            |  
              v  
+-----------------------------+  
| Find matching book file     |  
| by ID or title              |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Read raw text from file     |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Clean text                  |  
| - remove Gutenberg header   |  
| - remove Gutenberg footer   |  
| - lowercase                 |  
| - normalize spaces          |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Tokenize into words         |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Compute lexical diversity   |  
| - tok                       |  
| - typ                       |  
| - hap                       |  
| - ttr                       |  
| - mwl                       |  
| - mwf                       |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Save / load JSON cache      |  
+-------------+---------------+  
              |  
              v  
+-----------------------------+  
| Return and print result     |  
+-----------------------------+  