# Adding a Did You Know? Short

You need five things: the YouTube Shorts link, the vertical thumbnail,
the title, the description and the movie it belongs to.

1. Save the thumbnail as a vertical JPG, 1080 x 1920, in
   `assets/images/shorts/` with a short lowercase name using hyphens,
   for example `white-zombie-lugosi-secret.jpg`.
2. Copy `_templates/short-template.md` into `_shorts/` and give it the
   same name, for example `_shorts/white-zombie-lugosi-secret.md`.
3. Fill in the fields:
   - `title`: the Short's title.
   - `movie`: the movie's file name in `_movies`, without `.md`
     (for example `white-zombie-1932`). This adds the Short to that
     movie's page and powers the Watch the Full Movie Free button.
   - `youtube_id`: from `https://youtube.com/shorts/R1SGKUeTcII`
     the ID is `R1SGKUeTcII`.
   - `description`, `thumbnail`, `image_alt` and `date`.
4. Push to dev, check the build, then merge to main.

That one file automatically:
- adds the Short's own page at `/did-you-know/<file-name>/`
- adds it to the Did You Know? page and to the homepage (newest three)
- adds it below About the Film on the matching movie page
- adds one new entry to the Pinterest feed, which Pinterest and dlvr.it (X)
  pick up on their own schedules
- adds it to the sitemap

Do not rename a Short's file or change its `date` after it is published.
The page address is its permanent feed ID, so a new name would post it again.
