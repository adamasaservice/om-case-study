# Add steps/actions here:

1. step 1 : Take a backup of terraform.tfstate.backup for safety purpose.

2. step 2: Replace count into for_each block to resolve redeployment or destroy issue. this will resolve the index related issue.

3. Step 3: Excecute configuration file and Verify that no other modifiation required.

4. Now we can delete a single resource and that wont affect any other due to for_each block.



