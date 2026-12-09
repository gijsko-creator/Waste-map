# Putting the project on GitHub (step by step)

Goal: your code is stored on GitHub, and the map is online at
`https://YOUR-USERNAME.github.io/waste-map/`.

We use **GitHub Desktop**, a free app with buttons instead of typed commands. Later you can learn the
command-line version; the ideas are the same.

## Three words you need

- **Repository (repo):** a project folder that Git tracks. It remembers every version of every file.
- **Commit:** a saved snapshot of your changes, with a short message saying what you changed.
- **Push:** uploading your commits from your computer to GitHub.

## Step 1: create a GitHub account (5 minutes)

1. Go to https://github.com/signup and follow the steps. Choose the **Free** plan.
2. Pick a professional username: it appears in the link to your map.

## Step 2: install GitHub Desktop (5 minutes)

1. Download it from https://desktop.github.com and install it.
2. Open it and choose **Sign in to GitHub.com**. Your browser opens; approve the sign-in.

## Step 3: put the project folder on your computer

Put the `waste-map` folder somewhere easy, for example `Documents\waste-map`.
It should contain `docs`, `data`, `scripts`, `README.md` and this guide.

## Step 4: turn the folder into a repository

1. In GitHub Desktop: **File > Add local repository...**
2. Choose the `waste-map` folder.
3. It says this folder is not a Git repository yet. Click **create a repository**.
4. Leave the name as `waste-map` and click **Create repository**.
   GitHub Desktop now makes your first commit, the starting snapshot.

## Step 5: publish it to GitHub

1. Click **Publish repository** (top right).
2. **Untick "Keep this code private".** GitHub Pages is free only for public repositories,
   and a public repo is what makes it a portfolio piece.
3. Click **Publish repository**. Your code is now on github.com.

## Step 6: switch on GitHub Pages (the website)

1. On github.com, open your `waste-map` repository.
2. Go to **Settings > Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Set **Branch** to `main` and the folder to `/docs`. Click **Save**.
5. Wait 1 to 2 minutes and refresh. The page shows your link:
   `https://YOUR-USERNAME.github.io/waste-map/`

## Every change after this (the daily routine)

1. Change a file (or get an updated file from Claude) in your `waste-map` folder.
2. GitHub Desktop shows what changed, line by line, in green and red.
3. Type a short summary bottom left, for example `Add chapter colours`, and click **Commit to main**.
4. Click **Push origin**. A minute later the website shows the change.

## Trying the map on your own computer (optional)

Opening `docs/index.html` by double-clicking does not work: browsers block a page from reading
data files directly from your disk. Either use the GitHub Pages link, or, once Python is installed, run
this in the `docs` folder and open http://localhost:8000:

    python -m http.server 8000
