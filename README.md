# autoanki
Tools for automatically generating and editing Anki flashcards.

Use `managed_collection` to close a collection when a block finishes, including
when it raises an exception. Nested blocks reuse an open collection and leave
it open for its original caller.

```python
from autoanki import backend

with backend.managed_collection("Main") as coll:
    print(backend.all_decks(coll))
```

Keep any deck operations that need the collection inside the block.
