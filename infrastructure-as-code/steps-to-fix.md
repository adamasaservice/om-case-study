# Deleting the 2nd resource without affecting the others

## Problem
`local_file.foo` uses `count`, and both `content` and `filename` are derived from
`count.index`. With count, instance indices must be contiguous so removing index 1
would reindex the survivors (file2 → file1, file3 → file2, file4 → file3)  changing
the other resources, which the task forbids.

## Solution: migrate count → for_each with stable keys, then drop the key
1. Refactor the resource to use `for_each` keyed by the index values
   (`for_each = toset(var.files)`, `content = "... ${each.key}"`,
   `filename = "file${each.key}.txt"`).
2. Migrate live state so nothing is recreated:
   `terraform state mv 'local_file.foo[0]' 'local_file.foo["0"]'` … and so on for
   keys 1–4.
3. `terraform plan` → "No changes" (migration preserves every resource exactly).
4. Remove the 2nd key from `var.files`: `[0, 2, 3, 4]`.
5. `terraform plan` → only `local_file.foo["1"]` (file1.txt) is destroyed.
6. `terraform apply` → deletes only the 2nd resource; file0, file2, file3, file4
   are untouched.
7. Remove the orphaned physical file (`rm file1.txt`) `local_file` removes the
   resource from state but does not delete the file on destroy.
8. `terraform plan` → "No changes".

## Why for_each + state mv
- for_each keys are stable identifiers, not positional indices removing one key
  never shifts the others.
- `terraform state mv' migrates the existing state to the new addresses with zero
  resource churn. 
