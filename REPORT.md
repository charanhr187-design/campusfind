# CampusFind: technical report

## Problem
Lost and found information is scattered. CampusFind keeps records in one place, searches and matches them, and requires a reviewer to approve a claim before an item is marked returned.

## Design
Browser > Flask routes > in-memory structures (dsa.py) > SQLite for persistence. Structures are rebuilt from SQLite at startup. One server process keeps them consistent. Report and add are open to all; edit, delete, undo and review need the reviewer key.

## Data structures and algorithms
| Feature | Choice | Time | Space |
|---|---|---|---|
| Active records | Singly linked list with tail | append O(1), find/delete O(n) | O(n) |
| ID, name, category index | Hash table, polynomial hash, chaining, resize at 0.75 | average O(1), worst O(n) | O(n) |
| Name/category search | Linear search | O(n) | O(matches) |
| Sorting | Bubble (early exit), insertion | best O(n), average and worst O(n²) | O(n) for the copy |
| Claims | Queue (FIFO) | O(1) | O(n) |
| Undo | Stack (LIFO) | O(1) structure; index update extra | O(n) |

Removing an ID from a name or category list is O(k), where k is the list length.

**Matching:** fetch found items of the same category, keep open ones sharing a name word (+3), location (+2) or a date within 3 days (+1), rank by score and show the top 5 with reasons.

## Tests
| Input | Expected | Actual |
|---|---|---|
| Pop empty stack, dequeue empty queue | None | Pass |
| 50 keys in a 1-bucket table (collisions, resize); missing key | value / None | Pass |
| Both sorts on 100 records with duplicate names | alphabetical order | Pass |
| Search "nothing" | no results | Pass |
| POST without token; undo without login | 400; 403 | Pass |
| Delete then undo | record restored | Pass |
| Two claims on one item | first approved first; second cannot be approved, is rejected | Pass |

## Measured performance (mean of 5 runs, my laptop)
| Operation | n=50 | n=100 | n=500 |
|---|---|---|---|
| Linear search (miss) | 50 comparisons, 0.014 ms | 100 comparisons, 0.023 ms | 500 comparisons, 0.081 ms |
| Hash lookup by ID | 1 comparison, 0.013 ms | 1 comparison, 0.002 ms | 1 comparison, 0.002 ms |
| Bubble sort by name | 1120 comparisons, 0.235 ms | 4905 comparisons, 1.013 ms | 123210 comparisons, 23.573 ms |
| Insertion sort by name | 520 comparisons, 0.097 ms | 2324 comparisons, 0.477 ms | 54636 comparisons, 9.687 ms |

From n=100 to 500 (5x), linear search comparisons grow 5x and sort comparisons about 25x, matching O(n) and O(n²). Hash lookup stays near constant. Insertion sort does fewer comparisons than bubble sort on the same input. Times vary by machine.

## Screenshots
![Report form](form.png)
![Search and sort](search.png)
![Possible matches](matches.png)
![Claim queue](claim.png)
![Returned item](returned%20-%20Copy.png)
![Performance](performance.png)

## Limitations
Single shared reviewer key, no user accounts, one server process, word-overlap matching only, temporary storage on free hosting.

## Methodology
The code and first draft of this report were generated with an AI assistant (Claude) from the problem statement. I set up the environment, ran and tested the features, recorded performance on my laptop, took screenshots and deployed the app.
