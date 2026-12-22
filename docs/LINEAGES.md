# Lineage table format

Status: format fixed before the first run (FIRST_RUN.md step 4).
One row per node in every candidate family's lineage tree; the
prioritised list (PRIORITISATION.md) summarises families, this
table carries the tree shape behind the summary.

## Columns

| Column | Content |
| --- | --- |
| `candidate` | Clonal family identifier, as in the candidate list |
| `node_id` | Node identifier, unique within the candidate |
| `parent_id` | Parent node within the same candidate; empty only for roots (depth 0) |
| `depth` | Generations from the root (root = 0) |
| `germline_distance` | Somatic hypermutation distance from germline for this node, against the recorded reference set version |

## Rules

- Every non-root node's parent exists in the same candidate;
  a parent pointing at another family's node is an error.
- Depth must agree with the parent chain position implied by
  the table as written (root 0, its children 1, and so on).
- Distances are recomputed against the frozen germline
  reference (REFERENCES_AND_TOOLS.md); a table built against a
  different reference version is a different table.
