#!/usr/bin/env python3
"""Apply the RRE-owned realloc pointer-rebasing fix to pinned March_cu.

The upstream microsat database stores solver arrays inside S->DB. When realloc
moves that database, every interior pointer must be rebased. This patch is
deliberately exact-match and fails closed if the pinned upstream source differs.
"""

from __future__ import annotations

import argparse
from pathlib import Path

OLD = """int* getMemory (struct solver* S, int mem_size) {                  // Allocate memory of size mem_size
  if (S->mem_used + mem_size > S->mem_max) {                       // In case the code is used within a code base
    S->mem_max = 3 * (S->mem_used + mem_size) / 2;                 // Increase the maximum allowed memory by ~50%
    printf (\"c reallocating memory to %i\\n\", S->mem_max);
    S->DB = realloc (S->DB, sizeof(int) * S->mem_max); }           // And allocated the database appropriately
  int *store = (S->DB + S->mem_used);                              // Compute a pointer to the new memory location
  S->mem_used += mem_size;                                         // Update the size of the used memory
  return store; }                                                  // Return the pointer
"""

NEW = """int* getMemory (struct solver* S, int mem_size) {                  // Allocate memory of size mem_size
  if (S->mem_used + mem_size > S->mem_max) {                       // In case the code is used within a code base
    int *oldDB = S->DB;
    ptrdiff_t assumptionsOff = S->assumptions ? S->assumptions - oldDB : -1;
    ptrdiff_t assumeHeadOff = S->assumeHead ? S->assumeHead - oldDB : -1;
    ptrdiff_t modelOff = S->model ? S->model - oldDB : -1;
    ptrdiff_t nextOff = S->next ? S->next - oldDB : -1;
    ptrdiff_t prevOff = S->prev ? S->prev - oldDB : -1;
    ptrdiff_t bufferOff = S->buffer ? S->buffer - oldDB : -1;
    ptrdiff_t reasonOff = S->reason ? S->reason - oldDB : -1;
    ptrdiff_t falseStackOff = S->falseStack ? S->falseStack - oldDB : -1;
    ptrdiff_t falseOff = S->false ? S->false - oldDB : -1;
    ptrdiff_t firstOff = S->first ? S->first - oldDB : -1;
    ptrdiff_t forcedOff = S->forced ? S->forced - oldDB : -1;
    ptrdiff_t processedOff = S->processed ? S->processed - oldDB : -1;
    ptrdiff_t assignedOff = S->assigned ? S->assigned - oldDB : -1;
    int newMax = 3 * (S->mem_used + mem_size) / 2;
    int *newDB;
    printf (\"c reallocating memory to %i\\n\", newMax);
    newDB = realloc (oldDB, sizeof(int) * newMax);
    if (!newDB) { fprintf (stderr, \"c ERROR: unable to grow clause database\\n\"); exit (1); }
    S->DB = newDB;
    S->mem_max = newMax;
#define REBASE(field, offset) do { if ((offset) >= 0) S->field = newDB + (offset); } while (0)
    REBASE(assumptions, assumptionsOff);
    REBASE(assumeHead, assumeHeadOff);
    REBASE(model, modelOff);
    REBASE(next, nextOff);
    REBASE(prev, prevOff);
    REBASE(buffer, bufferOff);
    REBASE(reason, reasonOff);
    REBASE(falseStack, falseStackOff);
    REBASE(false, falseOff);
    REBASE(first, firstOff);
    REBASE(forced, forcedOff);
    REBASE(processed, processedOff);
    REBASE(assigned, assignedOff);
#undef REBASE
  }
  int *store = (S->DB + S->mem_used);                              // Compute a pointer to the new memory location
  S->mem_used += mem_size;                                         // Update the size of the used memory
  return store; }                                                  // Return the pointer
"""

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = args.source
    text = source.read_text(encoding="utf-8")
    if "#include <stddef.h>" not in text:
        text = text.replace("#include <stdlib.h>", "#include <stdlib.h>\\n#include <stddef.h>", 1)
    if NEW in text:
        print("March_cu realloc pointer fix already applied")
        return
    if text.count(OLD) != 1:
        raise SystemExit("Pinned March_cu getMemory() did not match expected upstream source; refusing patch")
    source.write_text(text.replace(OLD, NEW), encoding="utf-8")
    print("Applied RRE realloc pointer-rebasing fix to March_cu microsat.c")


if __name__ == "__main__":
    main()
