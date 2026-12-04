# Adding a movie to The Evening Reel

1. Copy `_templates/movie-template.md` into the `_movies` folder.
2. Rename it with the film title and year, lowercase with hyphens, for example `detour-1945.md`.
3. Fill in every field. Use the exact genre names from `_data/genres.yml`.
4. Create the folder `assets/images/movies/detour-1945/` and add:
   - `thumbnail.jpg` at 1280 x 720 (cards, the player screen and Now Showing)
   - `pin.jpg` at 1000 x 1500 (Pinterest and the About section)
   Optional: to use a different wide image for Now Showing, add `featured_image:` with its path to the movie file.
5. Commit both. The Movie Library, genre sections, Recently Added, search, related films, sitemap and Pinterest feed update by themselves.

A film without `pin.jpg` still appears on the site but stays out of the Pinterest feed until the pin image is added.

## Common changes

- **Feature a different film in Now Showing:** in `_config.yml`, change `now_showing` to the film's file name without `.md`.
- **Add a Dailymotion video:** paste the ID into `dailymotion_id`. The Dailymotion button switches on by itself.
- **Hide a film:** set `published: false`.
- **Add a genre:** add it to `_data/genres.yml`, then list it in a film's `genres`. A genre only appears once a film uses it.
- **Vintage TV:** add files to `_vintage_tv/` using the same template.
- **Documentaries:** add a regular movie file to `_movies/` with `"Documentaries"` in its `genres`. It appears on the Documentaries page, in the library, search, the homepage genre row and the Pinterest feed.
- **Film History:** copy `_templates/article-template.md` into `_film_history/`. List the films it discusses under `related_movies` by their file names. Those films appear at the end of the article, and the article appears on each film's page under "From Film History".
- **Footer links:** fill in `dailymotion_url` and `pinterest_url` in `_config.yml`.
