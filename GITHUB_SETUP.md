# Author setup: publish the eCommerce repository

The reviewer requires a GitHub repository and clone-first installation steps.
This repository has not been created or uploaded by the assistant.

1. Sign in to GitHub and create an empty repository named `wwe-superstore`.
   Do not initialise it with files when uploading this existing project.
2. Extract this ZIP and open PowerShell in the `wwe_store` folder containing
   `manage.py`. Keep virtual environments and private database files outside
   the submission; .gitignore excludes them from Git.
3. Run the following commands. When prompted, paste the actual HTTPS URL shown
   on your new repository page.

```powershell
git init -b main
git add .
git status --short
git commit -m "Add corrected eCommerce Part 2 with catalogue navigation"
$repoUrl = Read-Host "Paste the HTTPS URL of your new GitHub repository"
git remote add origin $repoUrl
git push -u origin main
```

If this folder is already a repository, inspect `git status` and `git remote -v`
before initialising or adding a remote. Keep the correct existing remote.

4. Create `repo.txt` containing your actual repository URL, and replace the
   README's note that the author must supply a URL with the real repository link.
   Commit and push those documentation changes. The README clone command prompts
   for this URL, clones into `wwe-superstore`, changes into that directory and
   then creates the virtual environment inside it.
5. Submit the repository link using the course dashboard's required format.
   Confirm the reviewer can access it. A private repository requires access.
