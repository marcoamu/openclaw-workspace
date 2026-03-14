# LEARNINGS.md - Corrections & Best Practices

## Categories
- correction: User corrected my response
- knowledge_gap: I didn't know something
- best_practice: Found a better approach

## Entries

### 2026-03-11
- **Pattern-Key:** finance-dashboard-query
  - **Situation:** Fixed dashboard queries to exclude inversiones category from expenses
  - **Learning:** Use LEFT JOIN with COALESCE for category filters to avoid null issues
  - **Source:** simplify-and-harden

### 2026-03-11 (continued)
- **Pattern-Key:** api-param-fix
  - **Situation:** API queries failed with "there is no parameter $1" error
  - **Learning:** When removing filters from queries, also remove the array parameters from pool.query()
  - **Source:** debugging

- **Pattern-Key:** javascript-cleanup
  - **Situation:** Multiple broken fetch/JSON.stringify fragments left in finanzas.html
  - **Learning:** Always clean up code properly after commenting out or removing features
  - **Source:** debugging
